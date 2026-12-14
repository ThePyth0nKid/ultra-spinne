"""Ultra-Fuß: Fußkontakt-Sensor für die H-0996-Tibia (PETG, ohne Stützen).

Aufbau (von oben nach unten, im Koordinatensystem der Tibia, Bein zeigt nach -Y):
  Hülse über der Tibia-Spitze  -> Filament-Stift 1,75 mm durch das Querloch (y=-82)
  Boden A                       -> Tibia drückt hier, Last geht in die Schale
  Kabelraum                     -> Platz für Beinchen + Lötstellen, Kabel nach oben raus
  Schalter (D2F-L, Hebel unten) -> mit 2 Filament-Stiften durch seine Löcher
  Hebelraum + Stößel-Kragen     -> Kragen drückt den Hebel
  Boden B mit Keilsitz          -> Stößel liegt in Ruhe im Keil
  Spalt g                       -> HARTER ANSCHLAG: Sohle stößt an Boden B, nicht am Schalter
  Sohle (Stößel)                -> Bodenkontakt

Zwei Halbschalen (Schnitt bei x=0), jede liegt beim Druck mit der flachen
Außenseite auf dem Bett.  Aufruf:  python cad/ultra_fuss.py  [g1 g2 ...]
"""
import sys
from pathlib import Path
from build123d import (Box, Cylinder, Pos, Rot, import_step, export_stl,
                       Location, fillet, chamfer, Axis, Solid, loft, Rectangle, Plane, Sketch)

HIER = Path(__file__).resolve().parent.parent
TIBIA = HIER / "vorlage/H-0996-Hardware/CAD/step/parts/tibia.step"
AUS = HIER / "druck/fuss"

# ---- gemessen (Messschieber 25.11.) bzw. Datenblatt D2F-L ----
S_L = 12.86      # Schalterlänge, gemessen
S_H = 6.44       # Schalterhöhe (Beinchenkante bis Hebelkante), gemessen
S_D = 5.80       # Dicke, Datenblatt (noch nicht gemessen)
S_LOCH_ABST = 6.5    # Lochabstand, Datenblatt
S_LOCH_KANTE = 1.35  # Lochmitte ab Beinchenkante, Datenblatt
SPIEL = 0.20

# ---- Tibia ----
T_SPITZE = -91.75
ZC = -27.1           # Mitte des Querschnitts / Querloch
STIFT = 2.0          # Bohrung für 1,75-mm-Filament

# ---- Fuß ----
AX = 7.6             # halbe Außenbreite x
AZ = 8.0             # halbe Außenbreite z
Y_OBEN = -76.0
BODEN_A = 1.4
KABEL = 4.2
HEBEL = 2.0
KRAGEN = 1.6
BODEN_B = 4.5
STANGE = 5.0
SOHLE_D = 14.0
SOHLE_H = 3.5


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def zyl_x(y, z, d, laenge=40):
    return Pos(0, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, laenge)


def zyl_y(y0, y1, d, z=ZC):
    return Pos(0, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0))


def keil(y_oben, breite_x, breite_z_oben, breite_z_unten, hoehe):
    """Keil unter dem Kragen (45°), damit der Stößel ohne Stützen druckt."""
    oben = Plane.XZ.offset(-y_oben) * Rectangle(breite_x, breite_z_oben)
    unten = Plane.XZ.offset(-(y_oben - hoehe)) * Rectangle(breite_x, breite_z_unten)
    k = loft([oben, unten])
    return Pos(0, 0, ZC) * k


def bauen(g):
    y = T_SPITZE - SPIEL
    y_bodenA = y - BODEN_A
    y_kabel = y_bodenA - KABEL
    y_schalter = y_kabel - (S_H + SPIEL)
    y_hebel = y_schalter - HEBEL
    y_kragen = y_hebel - KRAGEN
    y_bodenB = y_kragen - BODEN_B
    keil_h = (S_L - 2 * 0.3 - STANGE) / 2       # 45°: Höhe = Überstand

    schale = box(-AX, AX, y_bodenB, Y_OBEN, ZC - AZ, ZC + AZ)

    # Tibia mit Spiel abziehen (verschoben in x/z, Spitze 0,2 tiefer)
    tib = import_step(str(TIBIA))
    for dx, dz in [(0, 0), (SPIEL, 0), (-SPIEL, 0), (0, SPIEL), (0, -SPIEL)]:
        schale -= Pos(dx, -SPIEL, dz) * tib
        schale -= Pos(dx, 0, dz) * tib

    hx = (S_D + SPIEL) / 2
    hz = (S_L + SPIEL) / 2
    schale -= box(-hx, hx, y_kabel, y_bodenA, ZC - hz, ZC + hz)          # Kabelraum
    schale -= box(-hx, hx, y_schalter, y_kabel, ZC - hz, ZC + hz)        # Schalter
    schale -= box(-hx, hx, y_kragen, y_schalter, ZC - hz + 0.3, ZC + hz - 0.3)  # Hebel+Kragen
    # Kabelausgang nach oben (+z-Seite) durch die Hülsenwand
    schale -= box(-2.0, 2.0, y_kabel, y_bodenA + 0.01, ZC + hz - 0.5, ZC + AZ + 1)
    # Keilsitz + Bohrung für die Stange in Boden B
    schale -= keil(y_kragen, S_D + SPIEL, S_L - 0.6 + SPIEL, STANGE + 0.4 + SPIEL, keil_h)
    schale -= zyl_y(y_bodenB - 1, y_kragen, STANGE + 0.4)

    # Stiftlöcher (alle quer, Achse x)
    y_loch = y_kabel - SPIEL / 2 - S_LOCH_KANTE
    for z in (ZC - S_LOCH_ABST / 2, ZC + S_LOCH_ABST / 2):
        schale -= zyl_x(y_loch, z, STIFT)
    schale -= zyl_x(-82.0, ZC, STIFT)                       # Tibia-Querloch
    for z in (ZC - 5.6, ZC + 5.6):                           # Schließstifte unten
        schale -= zyl_x(y_bodenB + BODEN_B / 2 - 0.5, z, STIFT)

    links = schale & box(-AX - 1, 0, -200, 0, -60, 10)
    rechts = schale & box(0, AX + 1, -200, 0, -60, 10)

    # ---- Stößel ----
    kr = box(-(S_D - 0.2) / 2, (S_D - 0.2) / 2, y_kragen, y_hebel - 0.0,
             ZC - (S_L - 0.6) / 2, ZC + (S_L - 0.6) / 2)
    k = keil(y_kragen, S_D - 0.2, S_L - 0.6, STANGE + 0.4, keil_h)
    stange = zyl_y(y_bodenB - g, y_kragen, STANGE)
    sohle = zyl_y(y_bodenB - g - SOHLE_H, y_bodenB - g, SOHLE_D)
    sohle = chamfer(sohle.edges().sort_by(Axis.Y)[0], 2.0)
    stoessel = kr + k + stange + sohle

    return links, rechts, stoessel, dict(
        laenge_unter_spitze=round(T_SPITZE - (y_bodenB - g - SOHLE_H), 2),
        anschlag_g=g)


def fuer_druck(teil, art):
    """Flache Seite aufs Bett legen."""
    if art == "rechts":
        teil = Rot(0, 90, 0) * teil
    elif art == "links":
        teil = Rot(0, -90, 0) * teil
    elif art == "stoessel":
        teil = Rot(90, 0, 0) * teil     # Sohle nach unten
    bb = teil.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * teil


if __name__ == "__main__":
    gs = [float(a) for a in sys.argv[1:]] or [1.6]
    AUS.mkdir(parents=True, exist_ok=True)
    for g in gs:
        links, rechts, st, info = bauen(g)
        tag = f"g{g:.1f}".replace(".", "_")
        for name, teil in (("links", links), ("rechts", rechts), ("stoessel", st)):
            t = fuer_druck(teil, name)
            p = AUS / f"fuss_{tag}_{name}.stl"
            export_stl(t, str(p))
            bb = t.bounding_box()
            print(f"{p.name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, Vol {t.volume:.0f} mm³")
        print("  ", info)
