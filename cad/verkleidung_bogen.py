"""Auswahlbogen Verkleidung: drei Grobformen (A Panzer, B Jäger, C Kern) im Körperrahmen der Grundplatte.
Körperrahmen: Grundplatte z 0..14 mm, vorne = +y, rechts = +x (wie Simulation).
Aufruf: python cad/verkleidung_bogen.py <ausgabeordner> <pose.json> <koerper_ueber_boden_mm>
Schreibt je Richtung ein GLB mit Knoten 'schale_*' (schwarz) und 'riss_*' (leuchtend) in Weltlage der Gesamtansicht.
"""
import sys, json, math
from pathlib import Path
import numpy as np, trimesh
from build123d import (Box, Cylinder, Pos, Rot, Polygon, Plane, loft, export_stl, Solid, extrude, Axis)

aus = Path(sys.argv[1]); aus.mkdir(parents=True, exist_ok=True)
pose = json.load(open(sys.argv[2])); ueber_boden = float(sys.argv[3])

# Platzhalter-Hüllen (müssen frei bleiben)
JETSON = dict(x=(-39.5, 39.5), y=(-55, 45), z=(37, 67))
OSMO = dict(x=(-35.3, 35.3), y=(75.6, 108.4), z=(47, 91.2))
COXA = [(57, 82), (-57, 82), (71, 0), (-71, 0), (57, -82), (-57, -82)]
COXA_FREI = 48.0


def poly_z(z, pts):
    return Plane.XY.offset(z) * Polygon(*pts, align=None)


def achteck(hx, hy, fase):
    return [(-hx + fase, -hy), (hx - fase, -hy), (hx, -hy + fase), (hx, hy - fase),
            (hx - fase, hy), (-hx + fase, hy), (-hx, hy - fase), (-hx, -hy + fase)]


def verschoben(pts, dy):
    return [(x, y + dy) for x, y in pts]


Z_FREI = 36.0      # Hüftbügel bauen bis z=31 -> Schale erst ab 36 mm
R_AUSSEN = 110.0   # Femurs beginnen ab r=118 -> Schale bleibt innerhalb (Zwölfeck, kantig)
R_KERN = 52.0      # unter Z_FREI nur ein schmaler Kern (Hüft-Servos ab r=33, Bügel ab r=63)


def zwoelfeck(r, z0, h):
    pts = [(r * math.cos(math.radians(15 + 30 * i)), r * math.sin(math.radians(15 + 30 * i))) for i in range(12)]
    return extrude(Plane.XY.offset(z0) * Polygon(*pts, align=None), amount=h)


def beine_frei(teil):
    teil &= zwoelfeck(R_AUSSEN, -50, 400)
    teil -= (zwoelfeck(400, -50, 50 + Z_FREI) - zwoelfeck(R_KERN, -60, 70 + Z_FREI))
    return teil


def kopf_kapsel(breite=86, tiefe=46, z0=40, hoehe=58, schraeg=10):
    """Facettierte Kapsel um die Osmo, vorne offen für Linse + Display."""
    y0 = OSMO["y"][0] - 6
    unten = poly_z(z0, verschoben(achteck(breite / 2, tiefe / 2, 9), y0 + tiefe / 2))
    oben = poly_z(z0 + hoehe, verschoben(achteck(breite / 2 - schraeg, tiefe / 2 - 6, 8), y0 + tiefe / 2 - 3))
    k = loft([unten, oben])
    k -= Box(OSMO["x"][1] * 2 + 2, 40, OSMO["z"][1] - OSMO["z"][0] + 2).moved(
        Pos(0, OSMO["y"][1] + 14, (OSMO["z"][0] + OSMO["z"][1]) / 2))           # Fenster vorn
    k -= Box(OSMO["x"][1] * 2 + 1, OSMO["y"][1] - OSMO["y"][0] + 1, OSMO["z"][1] - OSMO["z"][0] + 1).moved(
        Pos(0, (OSMO["y"][0] + OSMO["y"][1]) / 2, (OSMO["z"][0] + OSMO["z"][1]) / 2))
    return k


def richtung_a():
    """Panzer: breite, flache Facettenplatten, Riss diagonal über den Rücken."""
    unten = poly_z(36, achteck(98, 104, 40))
    mitte = poly_z(62, achteck(84, 96, 34))
    oben = poly_z(86, achteck(44, 62, 18))
    s = loft([unten, mitte, oben])
    s -= loft([poly_z(35, achteck(94, 100, 38)), poly_z(60, achteck(80, 92, 32)), poly_z(82, achteck(40, 58, 16))])
    s = beine_frei(s) + kopf_kapsel()
    riss = Rot(0, 0, 32) * Box(6, 150, 3)
    riss = Pos(0, -10, 86.5) * riss
    zacke = Pos(14, 30, 86.5) * Rot(0, 0, -20) * Box(5, 40, 3)
    return {"schale_a": s}, {"riss_a": riss + zacke}


def richtung_b():
    """Jäger: schmaler Vorderkörper, langer Facetten-Hinterleib nach hinten, tiefer Kopf."""
    vk = loft([poly_z(36, verschoben(achteck(72, 78, 28), 12)),
               poly_z(76, verschoben(achteck(42, 50, 16), 16))])
    vk -= loft([poly_z(35, verschoben(achteck(68, 74, 26), 12)), poly_z(72, verschoben(achteck(38, 46, 14), 16))])
    # Hinterleib: Schnitte entlang y
    def sechseck(r, z, y, streck=1.0):
        pts = [(r * math.cos(math.radians(a)) * streck, r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
        return Plane.XZ.offset(-y) * Polygon(*[(x, zz + z) for x, zz in pts], align=None)
    hl = loft([sechseck(34, 66, -50, 1.6), sechseck(58, 76, -95, 1.25), sechseck(40, 80, -150, 1.1),
               sechseck(6, 74, -185, 1.0)])
    s = beine_frei(vk) + hl + kopf_kapsel(breite=84, hoehe=50)
    riss = Pos(0, -112, 129) * Box(5, 90, 3)
    riss = Rot(0, 0, 0) * riss
    seiten = [Pos(s_ * 44, -95, 76) * Rot(0, s_ * 70, 0) * Box(4, 70, 3) for s_ in (-1, 1)]
    r = riss
    for t in seiten:
        r += t
    return {"schale_b": s}, {"riss_b": r}


def richtung_c():
    """Kern: offenes Gerippe aus Facettenrippen, leuchtende Wirbelsäule, Technik bleibt sichtbar."""
    rippen = None
    for y in range(-92, 72, 18):
        breit = 96 - abs(y + 10) * 0.25
        aussen = Plane.XZ.offset(-y) * Polygon((-breit, 36), (breit, 36), (breit - 8, 70), (breit * 0.45, 90),
                                              (-breit * 0.45, 90), (-breit + 8, 70), align=None)
        innen = Plane.XZ.offset(-y) * Polygon((-breit + 7, 35), (breit - 7, 35), (breit - 14, 66), (breit * 0.45 - 5, 83),
                                             (-breit * 0.45 + 5, 83), (-breit + 14, 66), align=None)
        rp = extrude(aussen, amount=5) - extrude(innen, amount=5)
        rippen = rp if rippen is None else rippen + rp
    laengs = [Pos(sx * 62, -10, 76) * Rot(0, sx * 40, 0) * Box(6, 176, 5) for sx in (-1, 1)]
    for l in laengs:
        rippen += l
    s = beine_frei(rippen) + kopf_kapsel(breite=84, hoehe=52)
    wirbel = Pos(0, -10, 92) * Box(10, 176, 5)
    return {"schale_c": s}, {"riss_c": wirbel}


def richtung_d():
    """Jäger (B) mit dem Diagonal-Riss von A: der Riss liegt als Leiste auf der Oberfläche,
    läuft von vorn links über den Vorderkörper und den ganzen Hinterleib nach hinten rechts, mit Abzweig."""
    schalen, _ = richtung_b()
    s = schalen["schale_b"]
    def sechseck(r, z, y, streck=1.0):
        pts = [(r * math.cos(math.radians(a)) * streck, r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
        return Plane.XZ.offset(-y) * Polygon(*[(x, zz + z) for x, zz in pts], align=None)
    d = 1.6   # Leistenhöhe über der Oberfläche
    hl_aussen = loft([sechseck(34 + d, 66, -50, 1.6), sechseck(58 + d, 76, -95, 1.25), sechseck(40 + d, 80, -150, 1.1),
                      sechseck(6 + d, 74, -185, 1.0)])
    vk_aussen = loft([poly_z(36, verschoben(achteck(72 + d, 78 + d, 28), 12)),
                      poly_z(76 + d, verschoben(achteck(42 + d, 50 + d, 16), 16))])
    huelle = hl_aussen + vk_aussen
    def band(x0, y0, x1, y1, breite):
        laenge = math.hypot(x1 - x0, y1 - y0); w = math.degrees(math.atan2(y1 - y0, x1 - x0))
        return Pos((x0 + x1) / 2, (y0 + y1) / 2, 80) * Rot(0, 0, w) * Box(laenge, breite, 200)
    haupt = band(-30, 75, 6, -40, 6) + band(6, -40, -10, -95, 6) + band(-10, -95, 22, -178, 6)   # gezackt wie A
    abzweig = band(-10, -95, -52, -120, 4) + band(6, -40, 40, -20, 4)
    riss = (huelle & (haupt + abzweig)) - s - Pos(0, 0, -100) * Box(400, 400, 200 + 2 * 36)
    return {"schale_d": s}, {"riss_d": riss}


# Weltlage = Lage der Grundplatte in der Gesamtansicht (Boden auf z=0)
basis = next(t for t in pose["teile"] if t["datei"].endswith("base.stl"))
T = np.array(basis["T"], float); T[:3, 3] *= 1000.0; T[2, 3] = ueber_boden

FARBE_SCHALE, FARBE_RISS = (22, 22, 26, 255), (255, 176, 32, 255)
for name, fn in (("a", richtung_a), ("b", richtung_b), ("c", richtung_c), ("d", richtung_d)):
    schalen, risse = fn()
    szene = trimesh.Scene()
    masse = 0.0
    for gruppe, farbe in ((schalen, FARBE_SCHALE), (risse, FARBE_RISS)):
        for n, teil in gruppe.items():
            p = aus / f"_{n}.stl"; export_stl(teil, str(p)); m = trimesh.load(p)
            m.visual = trimesh.visual.ColorVisuals(m, face_colors=np.tile(farbe, (len(m.faces), 1)))
            szene.add_geometry(m, node_name=n, geom_name=n, transform=T)
            if gruppe is schalen:
                masse += teil.volume
                bb = teil.bounding_box()
                print(f"  {n}: {bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.0f} mm")
    szene.export(aus / f"verkleidung_{name}.glb")
    print(f"Richtung {name.upper()}: Volumen {masse/1000:.0f} cm³ (voll, noch nicht ausgehöhlt)")
