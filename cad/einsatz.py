"""Einschmelzmuttern-Norm der Ultra-Spinne: eine Quelle für alle Löcher.

ruthex RX-M3×5,7 (GE-M3X57-001, Foto 13.12.2026): Einsatz Ø 4,6 / 3,91, 5,7 lang.
Herstellerwerte: Bohrung Ø 4,0, Lochtiefe mindestens 6,7 mm, Wand mindestens 1,6 mm.
Die Vorlage H-0996 hat Ø 4,5 (Grundplatte, Femur, Tibia) bzw. 4,3 (Servohalter) für andere Einsätze;
für ruthex wird auf Ø 4,0 umgestellt. Der Probeklotz zeigt am echten Druck, welches Maß sitzt.

Aufruf: python cad/einsatz.py <ziel.stl>   → Probeklotz
"""
import sys
from pathlib import Path
from build123d import Box, Cone, Cylinder, Pos, export_stl

RUTHEX_M3 = {"d": 4.0, "tiefe": 6.7, "wand": 1.6, "aussen": 4.6, "laenge": 5.7}
FASE = 0.5          # Einführfase oben (Ø + 2·FASE → Ø)
VORLAGE_D = 4.5     # Lochmaß der Vorlage (gemessen im STEP, 13.12.)


def loch_m3(tiefe=RUTHEX_M3["tiefe"], d=RUTHEX_M3["d"], durch=False):
    """Werkzeugkörper zum Abziehen: Lochöffnung bei z=0, Loch nach −z. durch=True: 20 mm durch."""
    t = 20.0 if durch else tiefe
    k = Pos(0, 0, -t / 2) * Cylinder(d / 2, t)
    k += Pos(0, 0, -FASE / 2) * Cone(d / 2, d / 2 + FASE, FASE)
    k += Pos(0, 0, 0.5) * Cylinder(d / 2 + FASE, 1.0)        # über die Oberfläche hinaus
    return k


def wand_ok(abstand_zur_kante, d=RUTHEX_M3["d"]):
    """Wand zwischen Lochrand und Kante (Abstand Lochmitte → Kante) gegen die Herstellerregel."""
    return abstand_zur_kante - d / 2 >= RUTHEX_M3["wand"]


def probeklotz():
    """4 Löcher: 3,9 · 4,0 · 4,1 (ruthex) · 4,5 (Vorlage-Maß, für die schon gedruckten Femur/Tibia).
    Je Loch so viele Kerben an der Vorderkante wie seine Nummer (1–4). 12 mm Raster, 10 mm hoch."""
    maße = [3.9, 4.0, 4.1, VORLAGE_D]
    L, B, H = 12 * len(maße) + 4, 14.0, 10.0
    k = Pos(0, 0, H / 2) * Box(L, B, H)
    for i, d in enumerate(maße):
        x = -L / 2 + 8 + 12 * i
        k -= Pos(x, 0, H) * loch_m3(d=d, tiefe=8.0)
        for n in range(i + 1):                                   # Kerben zum Zählen
            k -= Pos(x - (i * 1.2) / 2 + n * 1.2, -B / 2, H - 1) * Box(0.6, 1.2, 2.2)
        assert wand_ok(B / 2, d) and wand_ok(6.0, d), f"Wand zu dünn bei Ø {d}"
    return k


if __name__ == "__main__":
    ziel = Path(sys.argv[1]); ziel.parent.mkdir(parents=True, exist_ok=True)
    teil = probeklotz()
    export_stl(teil, str(ziel))
    bb = teil.bounding_box()
    print(f"{ziel.name}: {bb.size.X:.1f} × {bb.size.Y:.1f} × {bb.size.Z:.1f} mm, {teil.volume / 1000 * 1.27:.1f} g PETG")
