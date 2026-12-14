"""Von Hand gespielte Bewegungen der Ultra-Spinne (Charakter für die Shorts), im selben Format wie gang_aufnehmen.py.

Grundlage ist der echte Stand aus bewegungen/aufstehen.json (Firmware), darauf liegen Kopf, Augen, Riss und einzelne
Gelenke. Vorzeichen werden nicht geraten, sondern per Vorwärtskinematik geprüft (Fuß hebt sich wirklich).
Aufruf: .cad/bin/python werkzeug/hand_bewegungen.py [name|alle]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "werkzeug/blender"))
import kinematik  # noqa: E402

FPS = 30
KIN = kinematik.laden(REPO / "modell/kinematik.json")
with open(REPO / "modell/teile.json") as _f:
    TEILE = json.load(_f)
with open(REPO / "bewegungen/aufstehen.json") as _f:
    AUF = json.load(_f)
STAND = min(AUF["bilder"], key=lambda b: abs(b["t"] - 4.5))
KNOCHEN = AUF["knochen"] + ["kopf_schwenk", "kopf_neigen"]
GRENZE = [(-35, 35), (-90, 60), (-120, 0)]   # Servo-Grad: Coxa, Femur, Tibia


def glatt(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def kurve(t, punkte):
    """punkte: [(t, wert)], glatt dazwischen, außen gehalten."""
    if t <= punkte[0][0]:
        return punkte[0][1]
    for (t0, v0), (t1, v1) in zip(punkte, punkte[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * glatt((t - t0) / (t1 - t0))
    return punkte[-1][1]


def fuss_z(w, bein):
    T = np.eye(4)
    lagen = kinematik.link_lagen(KIN, w, T)
    T_vis = np.asarray(next(T for d, T in KIN["visuals"][f"leg_{bein}_tibia"] if d.endswith("tibia.stl")))
    p = T_vis @ np.r_[np.asarray(TEILE["fuss_spitze_im_tibia_stl_mm"]) * 0.001, 1]
    return (lagen[f"leg_{bein}_tibia"] @ p)[2]


def hebe_richtung(bein, gelenk):
    """+1 oder −1: in welche Richtung dreht das Gelenk den Fuß nach oben?"""
    w = list(STAND["w"])
    i = (bein - 1) * 3 + gelenk
    z0 = fuss_z(w, bein)
    w[i] += 0.2
    return 1.0 if fuss_z(w, bein) > z0 else -1.0


def bauen(name, dauer, f):
    bilder = []
    for n in range(int(round(dauer * FPS)) + 1):
        t = n / FPS
        w = list(STAND["w"]) + [0.0, 0.0]
        k = list(STAND["k"])
        p = {"augen_licht": 0.0, "riss_licht": 8.0}
        f(t, w, k, p)
        for i in range(18):                               # Grenzen wie Firmware + Rumpf-Freiraum (docs/stand.md)
            lo, hi = GRENZE[i % 3]
            w[i] = min(max(w[i], math.radians(lo)), math.radians(hi))
        bilder.append({"t": round(t, 4), "w": [round(v, 6) for v in w], "k": [round(v, 6) for v in k],
                       "p": {a: round(b, 3) for a, b in p.items()}})
    return {"name": name, "fps": FPS, "quelle": "hand_bewegungen.py auf dem Firmware-Stand", "knochen": KNOCHEN,
            "bilder": bilder, "marken": []}


def kopf_umsehen(t, w, k, p):
    # Augen gehen mit kurzem Flackern an, Kopf schaut rechts, links, zurück zur Mitte
    an = kurve(t, [(0.4, 0), (0.55, 30), (0.62, 4), (0.75, 30), (0.9, 22)])
    p["augen_licht"] = an
    w[18] = math.radians(kurve(t, [(1.0, 0), (1.7, -38), (2.4, -38), (3.2, 38), (3.9, 38), (4.6, 0)]))
    w[19] = math.radians(kurve(t, [(1.0, 0), (1.7, -8), (3.9, -8), (4.6, 0)]))


def bein_winken(t, w, k, p):
    # Bein 1 (vorne rechts) hebt sich, winkt dreimal, setzt wieder ab (Körper bleibt, sonst rutschen die Standfüße)
    hf, ht = hebe_richtung(1, 1), hebe_richtung(1, 2)
    hoch = kurve(t, [(0.3, 0), (1.0, 1), (3.6, 1), (4.3, 0)])
    w[1] += hf * math.radians(60 - math.degrees(STAND["w"][1])) * hoch   # Femur bis an die Rumpf-Grenze +60°
    w[2] += ht * math.radians(65) * hoch                 # Unterschenkel anziehen: Fuß geht hoch
    if 1.0 < t < 3.6:
        w[0] += math.radians(18) * math.sin((t - 1.0) / 2.6 * 3 * 2 * math.pi)
    p["augen_licht"] = 22.0


def riss_atmen(t, w, k, p):
    phase = math.sin(t / 4.0 * 2 * math.pi - math.pi / 2) * 0.5 + 0.5
    p["riss_licht"] = 3 + 22 * phase
    p["augen_licht"] = 6 + 14 * phase


def kalibrier_zucken(t, w, k, p):
    # jedes Gelenk zuckt einmal kurz (wie beim Einmessen der Servos), Augen flackern mit
    for i in range(18):
        t0 = 0.3 + i * 0.13
        if t0 <= t <= t0 + 0.12:
            # nur vom Boden weg zucken (Femur/Tibia in Heberichtung), Coxa seitlich
            r = 1.0 if i % 3 == 0 else hebe_richtung(i // 3 + 1, i % 3)
            w[i] += r * math.radians(6) * math.sin((t - t0) / 0.12 * math.pi)
    p["augen_licht"] = 25.0 if int(t * 12) % 3 else 4.0


ALLE = {"kopf_umsehen": (5.0, kopf_umsehen), "bein_winken": (4.8, bein_winken),
        "riss_atmen": (4.0, riss_atmen), "kalibrier_zucken": (3.0, kalibrier_zucken)}

if __name__ == "__main__":
    wahl = sys.argv[1] if len(sys.argv) > 1 else "alle"
    for n, (d, f) in ALLE.items():
        if wahl in ("alle", n):
            b = bauen(n, d, f)
            with open(REPO / "bewegungen" / f"{n}.json", "w") as f_:
                json.dump(b, f_, separators=(",", ":"))
            print(f"{n}: {len(b['bilder'])} Bilder")
