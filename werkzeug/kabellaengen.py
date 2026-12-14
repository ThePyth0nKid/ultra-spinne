"""Kabellängen der Ultra-Spinne (Planungswerkzeug, ohne Physik).

Modell
- Gelenklagen in Nullstellung aus der URDF (vorlage/H-0996-Hardware/hexapod.urdf, Vorwärtskinematik, mm, vorne = +y),
  übernommen am 28.11.2026. Fuß: 35,2 mm unter der Tibia-Spitze (Fuß V3, Variante 4,4).
- Servo2040-Stiftleiste unter dem Deck bei (0, -32, 25). Je Bein eine Steckleiste am Rumpf 20 mm innerhalb des
  Coxa-Gelenks (Nelson 28.11.: Beine steckbar).
- Kabel laufen auf den Gliedern in Clips. An jedem Gelenk sitzt je ein Clip CLIP_ABSTAND vor und hinter der Achse,
  das Kabel liegt KABEL_VERSATZ neben der Achse. Die Schlaufe muss den größten Abstand der beiden Clips über den
  ganzen Bewegungsbereich überbrücken, + 10 % Reserve.
- Bewegungsbereiche (Firmware-Grenzen nach Rumpfprüfung): Coxa ±35°, Femur -90…+60°, Tibia -125…0°.
- Körperweg: 1,25 × Luftlinie (Umwege um Hülsen und Platinen).
Aufruf: python werkzeug/kabellaengen.py [--md docs/kabel_laengen.md]
"""
import argparse
import math
import numpy as np

BEINE = {  # Name: (Kanal-Basis, coxa, femur, tibia) Gelenklagen in mm
    "L1 vorne rechts":  (0,  (56.9, 82.2, 31.1),  (120.8, 114.5, 8.7),  (175.0, 168.7, 8.7)),
    "L2 Mitte rechts": (3,  (70.7, 0.0, 31.1),   (138.7, -22.4, 8.7),  (215.4, -22.4, 8.7)),
    "L3 hinten rechts": (6, (56.9, -82.2, 31.1), (89.1, -146.2, 8.7),  (143.4, -200.4, 8.7)),
    "L4 hinten links": (9,  (-56.9, -82.2, 31.1), (-120.8, -114.5, 8.7), (-175.0, -168.7, 8.7)),
    "L5 Mitte links":  (12, (-70.7, 0.0, 31.1),  (-138.7, 22.4, 8.7),  (-215.4, 22.4, 8.7)),
    "L6 vorne links":  (15, (-56.9, 82.2, 31.1), (-89.1, 146.2, 8.7),  (-143.4, 200.4, 8.7)),
}
TIBIA_LANG, FUSS_UNTER = 99.6, 35.2
SERVO2040 = np.array([0.0, -32.0, 25.0])
STECK_INNEN = 20.0
CLIP_ABSTAND, KABEL_VERSATZ = 25.0, 12.0
BEREICH = {"coxa": (-35, 35), "femur": (-90, 60), "tibia": (-125, 0)}
KOERPER_FAKTOR, RESERVE = 1.25, 1.10
SERVO_ANSCHLUSS = 30.0   # Kabelaustritt am Servogehäuse bis zum ersten Clip


def schlaufe(achse, richtung_parent, richtung_kind, bereich):
    """Größter Abstand der Clips beiderseits eines Gelenks über den Bewegungsbereich (mm)."""
    achse = achse / np.linalg.norm(achse)
    seite = np.cross(achse, richtung_parent); seite /= np.linalg.norm(seite)
    p = -richtung_parent * CLIP_ABSTAND + seite * KABEL_VERSATZ
    c0 = richtung_kind * CLIP_ABSTAND + seite * KABEL_VERSATZ
    best = 0.0
    for grad in np.linspace(*bereich, 61):
        t = math.radians(grad)
        k = (c0 * math.cos(t) + np.cross(achse, c0) * math.sin(t)
             + achse * np.dot(achse, c0) * (1 - math.cos(t)))      # Rodrigues
        best = max(best, float(np.linalg.norm(k - p)))
    return best * RESERVE


def bein(name, coxa, femur, tibia):
    coxa, femur, tibia = map(np.array, (coxa, femur, tibia))
    aus = femur - coxa; aus[2] = 0; aus /= np.linalg.norm(aus)          # Beinrichtung waagerecht
    quer = np.cross([0, 0, 1], aus)                                       # Achse von Femur und Tibia
    fuss = tibia + np.array([0, 0, -(TIBIA_LANG + FUSS_UNTER)])         # Tibia hängt in Nullstellung nach unten
    steck = coxa - aus * STECK_INNEN; steck[2] = 25.0

    s_coxa = schlaufe(np.array([0, 0, 1.0]), -aus, aus, BEREICH["coxa"])
    s_femur = schlaufe(quer, -aus, aus, BEREICH["femur"])
    s_tibia = schlaufe(quer, -aus, np.array([0, 0, -1.0]), BEREICH["tibia"])

    d = lambda a, b: float(np.linalg.norm(np.array(a) - np.array(b)))
    koerper = d(SERVO2040, steck) * KOERPER_FAKTOR
    bein_seite = {
        "C (Hüfte)":  d(steck, coxa) + SERVO_ANSCHLUSS,
        "F (Femur)":  d(steck, coxa) + s_coxa + d(coxa, femur) + SERVO_ANSCHLUSS,
        "T (Tibia)":  d(steck, coxa) + s_coxa + d(coxa, femur) + s_femur + d(femur, tibia) + SERVO_ANSCHLUSS,
        "S (Fuß)":    d(steck, coxa) + s_coxa + d(coxa, femur) + s_femur + d(femur, tibia) + s_tibia + d(tibia, fuss),
    }
    return {"koerper": koerper, "bein": bein_seite, "schlaufen": (s_coxa, s_femur, s_tibia)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--md")
    a = ap.parse_args()
    zeilen = ["| Bein | Kanal | Körper: Steckleiste → Servo2040 | C Hüfte | F Femur | T Tibia | S Fuß | Schlaufen C / F / T |",
              "|---|---|---|---|---|---|---|---|"]
    gesamt = []
    for name, (k0, c, f, t) in BEINE.items():
        r = bein(name, c, f, t)
        b = r["bein"]
        zeilen.append(f"| {name} | {k0}–{k0 + 2} | {r['koerper']:.0f} | {b['C (Hüfte)']:.0f} | {b['F (Femur)']:.0f} | "
                      f"{b['T (Tibia)']:.0f} | {b['S (Fuß)']:.0f} | {' / '.join(f'{s:.0f}' for s in r['schlaufen'])} |")
        gesamt += [r["koerper"] + v for v in b.values()]
    zeilen.append("")
    zeilen.append(f"Alle Maße in mm, mit Schlaufen und 10 % Reserve je Gelenk. Längstes Kabel (Servo2040 bis Fuß): "
                  f"{max(gesamt):.0f} mm. Annahmen siehe Kopf von `werkzeug/kabellaengen.py`.")
    text = "\n".join(zeilen)
    print(text)
    if a.md:
        open(a.md, "w", encoding="utf-8").write("# Kabellängen (berechnet)\n\n" + text + "\n")


if __name__ == "__main__":
    main()
