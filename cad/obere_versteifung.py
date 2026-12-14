"""Obere Versteifung der Vorlage (H-0996 top_stiffeners.stl) druckbar machen – Welle 5c, 13.12.2026.

Quelle ist das STL der Vorlage (so referenziert es die URDF; die untere Versteifung wurde in Welle 4a ebenso aus dem STL
gedruckt). Die STEP-Fassung weicht ab (7 % mehr Volumen, 146,8 statt 132 mm lang) → nicht verwendet.

Kopfüber gedruckt bleibt je Schiene eine Aussparung 14 × 12,2 mm, zum Bett offen, Dach auf 4,0 mm: 12,2 mm freie Brücke
→ Druck-Prüfung ROT. Die Form bleibt unverändert; in jede Aussparung kommen zwei Opferrippen 0,6 mm vom Bett bis unters
Dach (freie Spannweite ≈ 4 mm). Nach dem Druck mit dem Seitenschneider herausknipsen. Löcher wie in der Vorlage.
"""
import sys
from pathlib import Path

from build123d import Box, Mesher, Pos, export_stl

HIER = Path(__file__).resolve().parent.parent
KOPF_STL = HIER / "druck/welle4a/lage/top_stiffeners_kopf.stl"     # Vorlage-STL, um x gedreht, auf z = 0
RIPPE = 0.6
# Aussparungen mit Dach auf z 4,0 (gemessen aus den abwärts zeigenden Flächen, 13.12.): x0, x1, y0, y1
AUSSPARUNGEN = [(12.3, 26.3, 13.9, 26.1), (84.1, 98.2, 13.9, 26.1)]


def mit_opferrippen():
    t = Mesher().read(str(KOPF_STL))[0]
    for x0, x1, y0, y1 in AUSSPARUNGEN:
        # Rippen QUER (in y) und 0,5 mm in die Wände hinein: trennt das Dach in Felder 4,7 × 12,2 (Seitenverhältnis 2,6),
        # sonst hängen die Dachstreifen um die Rippenenden zusammen bzw. zählen als lange Streifen (Druck-Prüfung)
        for k in (1, 2):
            x = x0 + (x1 - x0) * k / 3
            t = t + Pos(x, (y0 + y1) / 2, 2.0) * Box(RIPPE, y1 - y0 + 1.0, 4.0)
    return t


if __name__ == "__main__":
    ziel = Path(sys.argv[1])
    t = mit_opferrippen()
    bb = t.bounding_box()
    export_stl(t, str(ziel))
    print(f"gültig={t.is_valid}, {bb.size.X:.2f} × {bb.size.Y:.2f} × {bb.size.Z:.2f}, {t.volume / 1000 * 1.27:.1f} g")
