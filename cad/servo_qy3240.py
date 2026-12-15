"""Kaufteil-Modell GXservo QY3240MG im Koordinatensystem des Vorlage-Platzhalters MG996R.stl.

Bezug: Laschen-Unterseite z = 0 (dort wird der Servo angeschraubt, wie im Platzhalter), Gehäuse x 0…40, Welle bei x = WELLE_X.
Maße vom 13.12.2026 (Werkstatt-Fotos 166–195). Mit ANNAHME markierte Werte sind aus Fotos gedeutet, aber noch nicht
bestätigt (Messliste ML1–ML4 in docs/pruefung/README.md). Nach jeder Messung hier eintragen und Prüfstand neu laufen lassen.

Aufruf: python cad/servo_qy3240.py <ziel.stl>
"""
import sys
from build123d import Box, Cylinder, Pos, export_stl

BODEN_BIS_LASCHE_U = 26.62     # gemessen (29,19 − 2,57)
LASCHE_D = 2.57                # gemessen
DECKEL_OBEN = 37.75            # ANNAHME: Boden → Gehäusedeckel (Foto 177, Deutung offen, ML2)
SOCKEL_OBEN = 39.15            # ANNAHME: Boden → Sockel-Oberkante (Foto 175, Deutung offen, ML1)
WELLE_OBEN = 41.16             # gemessen (Nelson bestätigt: Boden → Wellenspitze)
SOCKEL_D = 15.9                # gemessen
WELLE_D = 5.99                 # gemessen
BREITE = 20.2                  # gemessen
LAENGE = 40.0                  # Datenblatt
LASCHEN_LAENGE = 49.67 + 0.0   # gemessen über die Schlitze (außen)
WELLE_X = 30.27                # ANNAHME: wie Platzhalter (9,73 von der Stirnseite), ML3
Y_MITTE = 9.75                 # wie Platzhalter


def servo():
    zb = -BODEN_BIS_LASCHE_U
    y0 = Y_MITTE - BREITE / 2
    s = Pos(LAENGE / 2, Y_MITTE, zb + DECKEL_OBEN / 2) * Box(LAENGE, BREITE, DECKEL_OBEN)
    s += Pos(LAENGE / 2, Y_MITTE, LASCHE_D / 2) * Box(LASCHEN_LAENGE, BREITE, LASCHE_D)
    hs = SOCKEL_OBEN - DECKEL_OBEN
    s += Pos(WELLE_X, Y_MITTE, zb + DECKEL_OBEN + hs / 2) * Cylinder(SOCKEL_D / 2, hs)
    hw = WELLE_OBEN - SOCKEL_OBEN
    s += Pos(WELLE_X, Y_MITTE, zb + SOCKEL_OBEN + hw / 2) * Cylinder(WELLE_D / 2, hw)
    return s


if __name__ == "__main__":
    export_stl(servo(), sys.argv[1])
    print("ok", sys.argv[1])
