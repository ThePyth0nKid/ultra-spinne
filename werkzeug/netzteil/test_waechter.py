"""Sicherheitsprüfung der Labor-Anwendung ohne echtes Gerät.
Aufruf: werkzeug/netzteil/.venv/bin/python werkzeug/netzteil/test_waechter.py"""
import sys, tempfile, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import labor as L


class FakeNT:
    aus_sicher = L.Netzteil.aus_sicher

    def __init__(s):
        s.lock = threading.RLock(); s.on = False; s.v = 6.0; s.a = 1.5; s.fail_outp = False

    def befehl(s, c):
        if c == "OUTP OFF": s.on = False
        elif c == "OUTP ON": s.on = True
        elif c.startswith("VOLT "): s.v = float(c.split()[1])
        elif c.startswith("CURR "): s.a = float(c.split()[1])

    def frage(s, c):
        return {"*IDN?": "FAKE", "MEAS:ALL?": f"{s.v if s.on else 0},0.01"}.get(c, "0")

    def zahl(s, c):
        return {"VOLT?": s.v, "CURR?": s.a, "MEAS:POW?": 0.0}[c]

    def ausgang_an(s):
        if s.fail_outp: raise L.GeraetFehler("keine Antwort")
        return s.on


def main():
    L.MESSUNGEN = Path(tempfile.mkdtemp())
    nt = FakeNT(); lab = L.Labor(nt); fehler = 0

    def check(name, ok):
        nonlocal fehler
        print(("OK     " if ok else "FEHLER ") + name); fehler += not ok

    lab.ausgang(True); lab.herzschlag = time.time() - 20; lab.waechter()
    check("Wächter schaltet nach 15 s ohne Seite aus", not nt.on)
    nt.on = True; nt.fail_outp = True; lab.waechter(); nt.fail_outp = False
    check("Wächter schaltet auch bei gestörter Abfrage aus", not nt.on)
    lab.herzschlag = time.time(); lab.bedienung = time.time() - 601; nt.on = True; lab.waechter()
    check("10 min ohne Bedienung schaltet aus", not nt.on)
    lab.bedienung = time.time(); nt.on = True; lab.waechter()
    check("frischer Herzschlag lässt an", nt.on)
    nt.v = 12.0; lab.messen()
    check("Drehknopf 12 V → zurück auf Grenze und AUS", not nt.on and nt.v <= L.HART_V)
    nt.v = 9.0; lab.ausgang(True)
    check("Einschalten bei 9 V am Gerät verweigert", not nt.on and nt.v <= L.HART_V)
    check("Grenze über HART_V abgelehnt", lab.grenzen(30, 10) != "ok")
    check("Sollwert über Grenze abgelehnt", lab.setzen(volt=9) != "ok" and nt.v <= L.HART_V)
    nt.on = True; lab.herzschlag = time.time() - 20
    lab.messen = lambda: (_ for _ in ()).throw(OSError("Platte voll"))
    threading.Thread(target=lab.schleife, daemon=True).start(); time.sleep(1.2)
    check("Wächter greift trotz Messfehler", not nt.on)
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
