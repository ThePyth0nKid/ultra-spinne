"""Jetson-Lehre (Welle 1): prüft Lochbild und Lage der Platine, bevor Deck V2 gedruckt wird.

- 4 Stifte Ø 2,4 × 4 mm im gemessenen Lochbild (JETSON_LOCH aus ultra_rumpf, 58 × 86).
  Das Board wird mit den Löchern auf die Stifte gelegt: Rutscht es leicht drauf, stimmt das Lochbild.
- Umrissrahmen 1,2 mm hoch, 2 mm breit, mittig um das Lochbild, Innenmaß = Platine (JETSON_PLATINE).
  Zeigt, wie weit die Platine je Seite übersteht oder zurückbleibt (Versatz zum Lochbild).
- Rahmen innen mit 1-mm-Kerben alle 5 mm zum Ablesen; „V“ markiert die Seite mit den Anschlüssen (y+).
Aufruf: python cad/jetson_lehre.py <ziel.stl>
"""
import sys
from pathlib import Path
from build123d import Box, Cylinder, Cone, Pos, export_stl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ultra_rumpf as r

LX, LY = r.JETSON_LOCH
PX, PY = r.JETSON_PLATINE
H = 1.2            # Rahmen- und Stegdicke
RAND = 2.0         # Rahmenbreite
STIFT_D, STIFT_H = 2.4, 4.0


def kasten(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def lehre():
    # Rahmen: Innenkante = Platinenkante
    aussen = kasten(-PX / 2 - RAND, PX / 2 + RAND, -PY / 2 - RAND, PY / 2 + RAND, 0, H)
    innen = kasten(-PX / 2, PX / 2, -PY / 2, PY / 2, -1, H + 1)
    t = aussen - innen
    # Stege: Rahmen -> Lochaugen (Kreuz durch die Mitte + Diagonalen zu den Augen)
    t += kasten(-1.5, 1.5, -PY / 2, PY / 2, 0, H)
    t += kasten(-PX / 2, PX / 2, -1.5, 1.5, 0, H)
    for sx in (-1, 1):
        t += kasten(sx * LX / 2 - 1.5, sx * LX / 2 + 1.5, -PY / 2, PY / 2, 0, H)
    for sy in (-1, 1):
        t += kasten(-PX / 2, PX / 2, sy * LY / 2 - 1.5, sy * LY / 2 + 1.5, 0, H)
    # Lochaugen + Stifte mit Fase oben
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * LX / 2, sy * LY / 2
            t += Pos(x, y, H / 2) * Cylinder(4.0, H)
            t += Pos(x, y, H + (STIFT_H - 0.6) / 2) * Cylinder(STIFT_D / 2, STIFT_H - 0.6)
            t += Pos(x, y, H + STIFT_H - 0.3) * Cone(STIFT_D / 2, STIFT_D / 2 - 0.4, 0.6)
    # Ablesekerben innen am Rahmen alle 5 mm (0,6 tief)
    for y in range(-50, 51, 5):
        if abs(y) < PY / 2 - 1:
            for sx in (-1, 1):
                a, b = sorted((sx * PX / 2, sx * (PX / 2 + 0.6)))     # 0,6 mm in den Rahmen hinein
                t -= kasten(a, b, y - 0.3, y + 0.3, H - 0.5, H + 1)
    # Markierung vorne (Anschlussseite = +y): Dreieck aus zwei Stegen
    t += kasten(-6, 6, PY / 2 + RAND, PY / 2 + RAND + 3, 0, H)
    return t


if __name__ == "__main__":
    ziel = Path(sys.argv[1]); ziel.parent.mkdir(parents=True, exist_ok=True)
    teil = lehre()
    export_stl(teil, str(ziel))
    bb = teil.bounding_box()
    print(f"{ziel.name}: {bb.size.X:.1f} × {bb.size.Y:.1f} × {bb.size.Z:.1f} mm, {teil.volume / 1000 * 1.27:.1f} g PETG")
