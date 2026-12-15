"""Servos kalibrieren (Bauanleitung A6) mit Servotester + Rigol-Oszilloskop.

Aufbau: Servo in der Lehre, Winkelscheibe + Zeiger drauf, Servotester am Netzteil (6,0 V, 1,0 A Grenze).
Tastkopf CH1 an die Signalleitung (gelb/orange) zwischen Tester und Servo, Masse an Minus (braun/schwarz).
Du drehst am Tester, bis der Zeiger auf −60°, 0° bzw. +60° steht, und drückst Enter: das Oszilloskop misst die
Pulsbreite (Median aus 5 Messungen). Ergebnis: docs/kalibrierung/servos.csv (eine Zeile je Servo).

Aufruf (im Terminal, mit dem Python der Werkstatt, weil dort pyvisa liegt):
  ~/projects/igoultra-werkstatt/.venv/bin/python werkzeug/kalibrieren.py            # alle 18 der Reihe nach
  ~/projects/igoultra-werkstatt/.venv/bin/python werkzeug/kalibrieren.py B1-coxa    # nur einen
Ohne Oszilloskop: --ohne-oszi (du tippst den µs-Wert selbst ein, z. B. vom Servo2040 später).
"""
import csv
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

HIER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path.home() / "projects/igoultra-werkstatt/werkzeug/oszi"))
DATEI = HIER / "docs/kalibrierung/servos.csv"
SERVOS = [f"B{b}-{g}" for b in range(1, 7) for g in ("coxa", "femur", "tibia")]
STELLUNGEN = ("-60", "0", "+60")   # Tester liefert nur 800–2200 µs, ±90° bräuchte 500/2500


def einrichten(o):
    for c in (":CHAN1:DISP ON", ":CHAN1:COUP DC", ":CHAN1:SCAL 2", ":CHAN1:OFFS -4", ":TIM:SCAL 0.0005",
              ":TRIG:MODE EDGE", ":TRIG:EDGE:SOUR CHAN1", ":TRIG:EDGE:SLOP POS", ":TRIG:EDGE:LEV 1.5", ":MEAS:ITEM PWID,CHAN1", ":RUN"):
        o.write(c)
    time.sleep(0.5)


def puls_us(o):
    werte = []
    for _ in range(5):
        try:
            v = float(o.query(":MEAS:ITEM? PWID,CHAN1"))
            if 1e-4 < v < 5e-3:
                werte.append(v * 1e6)
        except ValueError:
            pass
        time.sleep(0.15)
    return round(statistics.median(werte), 1) if werte else None


def laden():
    if not DATEI.exists():
        return {}
    with open(DATEI, newline="") as f:
        return {r["servo"]: r for r in csv.DictReader(f)}


def speichern(daten):
    DATEI.parent.mkdir(parents=True, exist_ok=True)
    felder = ["servo", "us_-60", "us_0", "us_+60", "mitte_us", "us_pro_grad", "us_-90_rechn", "us_+90_rechn", "zeit"]
    with open(DATEI, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder)
        w.writeheader()
        for s in SERVOS:
            if s in daten:
                w.writerow({k: daten[s].get(k, "") for k in felder})


def messen(servo, o, daten):
    print(f"\n=== {servo} ===  (Servo mit Klebeband „{servo}“ beschriften)")
    r = {"servo": servo}
    for st in STELLUNGEN:
        while True:
            e = input(f"  Zeiger auf {st}° drehen, dann Enter (w = wiederholen, s = Servo überspringen): ").strip().lower()
            if e == "s":
                return
            wert = puls_us(o) if o else None
            if wert is None and not o:
                try:
                    wert = float(input("    µs-Wert eintippen: ").replace(",", "."))
                except ValueError:
                    continue
            if wert is None:
                print("    Keine Messung – Tastkopf an der Signalleitung? Trigger? Nochmal.")
                continue
            print(f"    {wert:.1f} µs")
            if e != "w":
                r[f"us_{st}"] = wert
                break
    a, m, b = r["us_-60"], r["us_0"], r["us_+60"]
    r["mitte_us"] = round((a + b) / 2, 1)
    r["us_pro_grad"] = round((b - a) / 120, 3)
    r["us_-90_rechn"] = round(r["mitte_us"] - 90 * r["us_pro_grad"], 1)
    r["us_+90_rechn"] = round(r["mitte_us"] + 90 * r["us_pro_grad"], 1)
    r["zeit"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"  → Mitte aus ±60°: {r['mitte_us']} µs (gemessen bei 0°: {m}), {r['us_pro_grad']} µs/°")
    if abs(r["mitte_us"] - m) > 15:
        print("  ! Mitte und 0°-Messung weichen > 15 µs ab: Zeiger schief aufgesetzt? Unkritisch, die Mitte zählt.")
    daten[servo] = r
    speichern(daten)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    liste = args or SERVOS
    daten = laden()
    if "--ohne-oszi" in sys.argv:
        for s in liste:
            messen(s, None, daten)
    else:
        from verbinden import oszi
        with oszi() as o:
            print("Oszilloskop:", o.query("*IDN?").strip())
            einrichten(o)
            for s in liste:
                if s in daten and not args:
                    print(f"{s}: schon kalibriert ({daten[s]['mitte_us']} µs) – überspringe")
                    continue
                messen(s, o, daten)
    print(f"\nGespeichert: {DATEI}")


if __name__ == "__main__":
    main()
