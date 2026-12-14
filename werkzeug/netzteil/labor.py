"""Ultra-Labor: Lern-Anwendung für das Kiprim DC310S.

Start:  werkzeug/netzteil/.venv/bin/python werkzeug/netzteil/labor.py
Seite:  http://127.0.0.1:8140

Sicherheit (überarbeitet nach Review 28.11.2026):
- Harte Obergrenze HART_V / HART_A im Code. Über die Seite lässt sich die Grenze nur darunter setzen,
  und nur bei ausgeschaltetem Ausgang.
- Vor jedem Einschalten werden Spannung und Strombegrenzung frisch am Gerät gelesen (eine geschlossene
  Abfolge unter der Schnittstellen-Sperre). Liegt etwas über der Grenze, bleibt der Ausgang aus.
- Die Messschleife zieht Sollwerte über der Grenze sofort zurück (auch Drehknopf am Gerät) und schaltet
  dabei den Ausgang aus.
- Wächter vor allem anderen und unabhängig vom Messen: Meldet sich die Seite 15 s nicht (Herzschlag =
  /api/status-Abfrage der offenen Seite), oder gab es 10 min keine Bedienung, wird AUS gesendet und
  zurückgelesen, bis das Gerät AUS bestätigt.
- AUS beim Start, beim Beenden (auch bei SIGTERM/SIGHUP) mit Rücklesen.
- Seriell exklusiv geöffnet, HTTP zuerst gebunden: Ein zweiter Start stört den ersten nicht.
"""
import atexit, csv, json, math, signal, sys, threading, time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import serial

PORT_SERIELL = "/dev/cu.usbserial-1120"
HTTP_PORT = 8140
HART_V, HART_A = 8.4, 3.0          # nur im Code änderbar
WAECHTER_S = 15.0                  # Seite weg -> AUS
LEERLAUF_S = 600.0                 # 10 min keine Bedienung -> AUS
HIER = Path(__file__).resolve().parent
MESSUNGEN = HIER.parent.parent / "messungen" / "netzteil"
ERLAUBTE_HOSTS = {f"127.0.0.1:{HTTP_PORT}", f"localhost:{HTTP_PORT}"}
ERLAUBTE_ORIGINS = {f"http://{h}" for h in ERLAUBTE_HOSTS}
EPS = 0.005


class GeraetFehler(Exception):
    pass


class Netzteil:
    """Eine Schnittstelle, eine Sperre. Mehrteilige Abläufe halten `lock` (RLock) selbst."""

    def __init__(self, port):
        self.s = serial.Serial(port, 115200, timeout=0.4, exclusive=True)
        self.lock = threading.RLock()

    def _leeren(self):
        time.sleep(0.05)
        self.s.reset_input_buffer()

    def befehl(self, cmd):
        with self.lock:
            self.s.reset_input_buffer()
            self.s.write((cmd + "\n").encode())
            time.sleep(0.08)

    def frage(self, cmd):
        with self.lock:
            self.s.reset_input_buffer()
            self.s.write((cmd + "\n").encode())
            antwort = self.s.readline().decode(errors="replace").strip()
            if not antwort:
                self._leeren()          # verspätete Antwort darf nicht der nächsten Frage zugeordnet werden
                raise GeraetFehler(f"keine Antwort auf {cmd}")
            return antwort

    def zahl(self, cmd):
        a = self.frage(cmd)
        try:
            x = float(a)
        except ValueError:
            self._leeren()
            raise GeraetFehler(f"unerwartete Antwort auf {cmd}: {a!r}")
        if not math.isfinite(x):
            raise GeraetFehler(f"ungültiger Wert auf {cmd}: {a!r}")
        return x

    def ausgang_an(self):
        a = self.frage("OUTP?")
        if a not in ("ON", "OFF"):
            self._leeren()
            raise GeraetFehler(f"unerwartete Antwort auf OUTP?: {a!r}")
        return a == "ON"

    def aus_sicher(self, versuche=5):
        """AUS senden und zurücklesen. True, wenn das Gerät AUS bestätigt."""
        for _ in range(versuche):
            try:
                with self.lock:
                    self.befehl("OUTP OFF")
                    if not self.ausgang_an():
                        return True
            except (GeraetFehler, serial.SerialException, OSError):
                time.sleep(0.2)
        return False


class Labor:
    def __init__(self, nt):
        self.nt = nt
        self.zlock = threading.Lock()      # Zustand, Verlauf, Marken, Ereignisse
        self.csvlock = threading.Lock()
        self.grenze = {"volt": HART_V, "curr": HART_A}
        self.zustand = {}
        self.verlauf, self.marken, self.ereignisse = [], [], []
        self.herzschlag = time.time()      # letzte Status-Abfrage der Seite
        self.bedienung = time.time()       # letzter gültiger Befehl
        self.datei = self.schreiber = None
        self.t0 = time.time()
        self.geraet = nt.frage("*IDN?")
        if not nt.aus_sicher():
            raise SystemExit("Gerät bestätigt AUS nicht – Abbruch.")
        with nt.lock:
            nt.befehl(f"VOLT:LIM {HART_V}")
            nt.befehl(f"CURR:LIM {HART_A}")
            self._sollwerte_begrenzen()
        self.melde("Anwendung gestartet, Ausgang AUS bestätigt.")

    # ---------- Hilfen ----------
    def melde(self, text):
        with self.zlock:
            self.ereignisse.append({"t": round(time.time() - self.t0, 2),
                                    "uhr": datetime.now().strftime("%H:%M:%S"), "text": text})
            self.ereignisse = self.ereignisse[-200:]

    def _sollwerte_begrenzen(self):
        """Frisch lesen, über der Grenze zurückziehen. Gibt (V, A, korrigiert) zurück. Hält die Geräte-Sperre."""
        with self.nt.lock:
            v, a = self.nt.zahl("VOLT?"), self.nt.zahl("CURR?")
            korr = False
            if v > self.grenze["volt"] + EPS:
                self.nt.befehl(f"VOLT {self.grenze['volt']:.3f}"); korr = True
            if a > self.grenze["curr"] + EPS:
                self.nt.befehl(f"CURR {self.grenze['curr']:.3f}"); korr = True
            if korr:
                v, a = self.nt.zahl("VOLT?"), self.nt.zahl("CURR?")
            return v, a, korr

    @staticmethod
    def _csv_zelle(x):
        s = str(x)
        return "'" + s if s[:1] in ("=", "+", "-", "@") else s

    # ---------- Protokoll ----------
    def _csv_schreiben(self, zeile, an):
        try:
            with self.csvlock:
                if an and not self.datei:
                    MESSUNGEN.mkdir(parents=True, exist_ok=True)
                    name = MESSUNGEN / f"{datetime.now():%Y-%m-%d_%H%M%S}.csv"
                    self.datei = open(name, "w", newline="", encoding="utf-8")
                    self.schreiber = csv.writer(self.datei, delimiter=";")
                    self.schreiber.writerow(["uhrzeit", "sekunde", "soll_V", "grenze_A", "V", "A", "W", "modus", "marke"])
                    self.melde(f"Messprotokoll: {name.name}")
                if self.datei and zeile:
                    self.schreiber.writerow([self._csv_zelle(z) for z in zeile])
                    self.datei.flush()
                if not an and self.datei:
                    self.datei.close(); self.datei = self.schreiber = None
        except OSError as e:
            self.melde(f"Protokoll kann nicht schreiben: {e}")

    def protokoll_schliessen(self):
        with self.csvlock:
            if self.datei:
                self.datei.close(); self.datei = None

    # ---------- Schleife ----------
    def waechter(self):
        jetzt = time.time()
        grund = None
        if jetzt - self.herzschlag > WAECHTER_S:
            grund = "Seite meldet sich nicht (15 s)"
        elif jetzt - self.bedienung > LEERLAUF_S:
            grund = "10 min keine Bedienung"
        if not grund:
            return
        # unabhängig vom zuletzt gemessenen Zustand: Gerät fragen, notfalls AUS bis bestätigt
        try:
            an = self.nt.ausgang_an()
        except (GeraetFehler, serial.SerialException, OSError):
            an = True     # unklar -> wie AN behandeln
        if an:
            ok = self.nt.aus_sicher()
            self.melde(f"Wächter: {grund}, Ausgang AUS{'' if ok else ' NICHT bestätigt!'}")

    def messen(self):
        nt = self.nt
        with nt.lock:
            sv, sa, korr = self._sollwerte_begrenzen()
            an = nt.ausgang_an()
            alle = nt.frage("MEAS:ALL?").split(",")
            w = nt.zahl("MEAS:POW?")
        if korr:
            if an:
                nt.aus_sicher()
                an = False
            self.melde("Sollwert über der Grenze (z. B. Drehknopf) → zurückgesetzt, Ausgang AUS.")
        try:
            v, a = float(alle[0]), float(alle[1])
        except (ValueError, IndexError):
            raise GeraetFehler(f"unerwartete Messwerte: {alle}")
        modus = ("CC" if sa > 0 and a >= sa * 0.97 else "CV") if an else "AUS"
        t = round(time.time() - self.t0, 2)
        with self.zlock:
            vorher = self.zustand.get("modus")
            self.zustand = {"geraet": self.geraet, "an": an, "soll_V": sv, "grenze_A": sa, "V": v, "A": a, "W": w,
                            "modus": modus, "t": t, "sicherheit": dict(self.grenze), "hart": {"volt": HART_V, "curr": HART_A},
                            "verbunden": True}
            self.verlauf.append((t, v, a, w, an))
            self.verlauf = self.verlauf[-2400:]
        if vorher and vorher != modus and modus == "CC":
            self.melde(f"Strombegrenzung greift (CC): {a:.3f} A bei {v:.2f} V")
        self._csv_schreiben([datetime.now().strftime("%H:%M:%S.%f")[:-3], t, sv, sa, v, a, w, modus, ""] if an else None, an)

    def schleife(self):
        while True:
            try:
                self.waechter()                       # immer zuerst, eigener Block
            except Exception as e:
                self.melde(f"Wächter-Fehler: {e}")
            try:
                self.messen()
            except Exception as e:
                with self.zlock:
                    self.zustand = {**self.zustand, "verbunden": False}
                self.melde(f"Messfehler: {e}")
                time.sleep(0.5)
            time.sleep(0.2)

    # ---------- Befehle ----------
    @staticmethod
    def _wert(x, name):
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise ValueError(f"{name}: bitte eine Zahl")
        x = float(x)
        if not math.isfinite(x) or x < 0:
            raise ValueError(f"{name}: ungültig")
        return x

    def setzen(self, volt=None, curr=None):
        v = None if volt is None else self._wert(volt, "Spannung")
        c = None if curr is None else self._wert(curr, "Strom")
        if v is not None and v > self.grenze["volt"]:
            return f"Abgelehnt: {v} V liegt über der Sicherheitsgrenze {self.grenze['volt']} V."
        if c is not None and c > self.grenze["curr"]:
            return f"Abgelehnt: {c} A liegt über der Sicherheitsgrenze {self.grenze['curr']} A."
        with self.nt.lock:
            if v is not None:
                self.nt.befehl(f"VOLT {v:.3f}")
            if c is not None:
                self.nt.befehl(f"CURR {c:.3f}")
            sv, sa = self.nt.zahl("VOLT?"), self.nt.zahl("CURR?")
        if (v is not None and abs(sv - v) > 0.01) or (c is not None and abs(sa - c) > 0.002):
            return f"Gerät meldet {sv:.3f} V / {sa:.3f} A, nicht wie gewünscht. Bitte prüfen."
        self.melde(f"Eingestellt: {sv:.2f} V / {sa:.3f} A")
        return "ok"

    def grenzen(self, volt, curr):
        v, c = self._wert(volt, "Grenze V"), self._wert(curr, "Grenze A")
        if not (0 < v <= HART_V and 0 < c <= HART_A):
            return f"Abgelehnt: Grenze muss zwischen 0 und {HART_V} V / {HART_A} A liegen (fest im Programm)."
        with self.nt.lock:
            if self.nt.ausgang_an():
                return "Grenze nur bei ausgeschaltetem Ausgang ändern."
            self.grenze = {"volt": v, "curr": c}
            self._sollwerte_begrenzen()
        self.melde(f"Sicherheitsgrenze: {v} V / {c} A")
        return "ok"

    def ausgang(self, an):
        if not an:
            ok = self.nt.aus_sicher()
            self.melde("Ausgang AUS" if ok else "AUS NICHT bestätigt – am Gerät On/Off drücken!")
            return "ok" if ok else "AUS nicht bestätigt – bitte am Gerät On/Off drücken!"
        with self.nt.lock:
            v, a, korr = self._sollwerte_begrenzen()
            if korr:
                return "Sollwert lag über der Grenze und wurde zurückgesetzt. Bitte prüfen und neu einschalten."
            self.nt.befehl("OUTP ON")
            bestaetigt = self.nt.ausgang_an()
        self.melde(f"Ausgang AN bei {v:.2f} V / {a:.3f} A" if bestaetigt else "Ausgang AN nicht bestätigt")
        return "ok" if bestaetigt else "Gerät meldet nicht AN."

    def marke(self, text):
        z = self.zustand
        with self.zlock:
            self.marken.append({"t": z.get("t", 0), "text": text, "V": z.get("V"), "A": z.get("A")})
            self.marken = self.marken[-200:]
        self._csv_schreiben([datetime.now().strftime("%H:%M:%S.%f")[:-3], z.get("t"), z.get("soll_V"), z.get("grenze_A"),
                             z.get("V"), z.get("A"), z.get("W"), z.get("modus"), text], bool(z.get("an")))
        self.melde(f"Marke „{text}“: {z.get('A', 0):.3f} A")
        return "ok"


def baue_handler(labor):
    seite = (HIER / "labor.html").read_bytes

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def antwort(self, obj, code=200):
            b = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)

        def host_ok(self):
            return self.headers.get("Host") in ERLAUBTE_HOSTS

        def do_GET(self):
            if not self.host_ok():
                return self.send_error(403)
            if self.path in ("/", "/index.html"):
                b = seite()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(b)
            elif self.path == "/api/status":
                jetzt = time.time()
                alter, labor.herzschlag = jetzt - labor.herzschlag, jetzt
                with labor.zlock:
                    daten = {"herzschlag_vorher_s": round(alter, 2),
                             "leerlauf_s": round(jetzt - labor.bedienung, 1), "zustand": labor.zustand, "verlauf": labor.verlauf[-300:],
                             "marken": labor.marken[-50:], "ereignisse": labor.ereignisse[-30:]}
                self.antwort(daten)
            else:
                self.send_error(404)

        def do_POST(self):
            origin = self.headers.get("Origin")
            if not self.host_ok() or origin not in ERLAUBTE_ORIGINS:
                return self.antwort({"ergebnis": "fremde Seite abgelehnt"}, 403)
            if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                return self.antwort({"ergebnis": "nur JSON"}, 415)
            try:
                n = int(self.headers.get("Content-Length", 0))
                if not 0 <= n <= 4096:
                    raise ValueError("Anfrage zu groß")
                d = json.loads(self.rfile.read(n) or b"{}")
                if not isinstance(d, dict):
                    raise ValueError("Format")
                if self.path == "/api/setzen":
                    r = labor.setzen(d.get("volt"), d.get("curr"))
                elif self.path == "/api/ausgang":
                    r = labor.ausgang(d.get("an") is True)
                elif self.path == "/api/grenzen":
                    r = labor.grenzen(d.get("volt"), d.get("curr"))
                elif self.path == "/api/marke":
                    r = labor.marke(str(d.get("text", "Marke"))[:60])
                else:
                    return self.send_error(404)
                labor.bedienung = time.time()
            except ValueError as e:
                r = f"Fehler: {e}"
            except Exception as e:     # Gerät/Schnittstelle: Nutzer muss es erfahren
                r = f"Gerätefehler: {e}"
                if self.path == "/api/ausgang":
                    labor.nt.aus_sicher()
            if r != "ok":
                labor.melde(r)
            self.antwort({"ergebnis": r})

    return H


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else PORT_SERIELL
    # zuerst den HTTP-Port belegen: Läuft schon eine Instanz, bricht diese hier ab, ohne das Gerät anzufassen
    srv = ThreadingHTTPServer(("127.0.0.1", HTTP_PORT), BaseHTTPRequestHandler)
    nt = Netzteil(port)
    labor = Labor(nt)
    srv.RequestHandlerClass = baue_handler(labor)

    def ende(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, ende)
    signal.signal(signal.SIGHUP, ende)
    atexit.register(nt.aus_sicher)

    threading.Thread(target=labor.schleife, daemon=True).start()
    print(f"Ultra-Labor läuft: http://127.0.0.1:{HTTP_PORT}  ({labor.geraet})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        ok = nt.aus_sicher()
        labor.protokoll_schliessen()
        print("Ausgang AUS bestätigt, beendet." if ok else "ACHTUNG: AUS nicht bestätigt – am Gerät ausschalten!", flush=True)


if __name__ == "__main__":
    main()
