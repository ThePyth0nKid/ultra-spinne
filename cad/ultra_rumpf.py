"""Ultra-Spinne Rumpf: Jetson-Deck, Kinn (GoPro), Kopfhaube, Vorderkörper, Hinterleib (Boden + Oberschale).
Richtung „B Jäger mit dem Riss von A“ (Nelson, 25.11.2026). Kantig, facettiert, symmetrisch.

Körperrahmen wie Simulation: Grundplatte base.stl z 0..14, Oberkante obere Versteifung z 14,6, vorne = +y, rechts = +x.
Alle Schalen sind „ruled“ gelofted aus gleichförmig skalierten Querschnitten -> jede Facette ist eben.

Aufruf:  python cad/ultra_rumpf.py <ausgabeordner>
Schreibt druck-orientierte STLs (druck/rumpf/*.stl) und rumpf_teile.json (Volumen, Maße) in den Ausgabeordner;
die Teile im Körperrahmen holt werkzeug/rumpf_pruefen.py direkt über teile_im_koerper().
"""
import sys, json, math
from pathlib import Path
from build123d import (Box, Cylinder, Pos, Rot, Polygon, Plane, loft, extrude, export_stl, Solid, Compound)

HIER = Path(__file__).resolve().parent.parent

# ---------------- Feste Maße ----------------
Z_STEIF = 14.6                     # Oberkante obere Versteifung
DECK_U, DECK_O = 34.0, 38.0        # Deckplatte (Hüftbügel bauen bis z 31)
# Befestigung Deck: lange M3 von oben → Deck → Hülse → obere Versteifung (Senkung Ø 5,66 + Ø 3,25 durch, sonst für ihre
# eigenen M3×10) → ruthex-Einsatz der Grundplatte. Lage am 14.12.2026 im Zwilling aus dem Versteifungs-STL gemessen
# (Kreisausgleich durch den Taschenrand, alle 4 Ecken gleich): x = ±32,62 (Welt-y ±58,0 = Rumpf-y 56,6 / −59,4).
# Vorher ±34,3 „aus URDF“: 1,7 mm daneben, Hülse berührte den Hüftservo (0,0 mm), jetzt 0,85 mm frei.
BEIN_P = [(32.62, 56.6), (-32.62, 56.6), (32.62, -59.4), (-32.62, -59.4)]
HUELSE_D, HUELSE_BOHR = 6.4, 3.4      # neben den Servo-Ecken nur ~3,9 mm Platz -> schlanke Hülse

JETSON_MITTE = (0.0, 5.0)          # Lochbild-Mitte; Platine auf 8-mm-Bolzen
JETSON_PLATINE = (90.8, 103.0)     # x, y: gemessen 90,79 (28.11.), 103 laut NVIDIA; Lage zum Lochbild noch prüfen (Lehre)
JETSON_LOCH = (58.0, 86.0)         # Lochabstand x, y: gemessen 28.11. per Punktabdruck 58,05 / 86,43 (Dev-Kit-Standard 58 x 86)
JETSON_BOLZEN_H, JETSON_H = 8.0, 22.0
SERVO2040_MITTE = (0.0, -32.0)     # 42 (x) x 62 (y) unter dem Deck
SERVO2040_LOCH = (36.0, 56.0)      # nominell, Langlöcher in y
IMU_MITTE = (0.0, 14.0)            # GY-521 unter dem Deck (Klebepad)

# GoPro-Gelenk (3 Finger) und Osmo
GP_ACHSE = (92.0, 30.0)            # (y, z) Gelenkachse entlang x
GP_FINGER, GP_SPALT, GP_R, GP_LOCH = 3.0, 3.2, 7.5, 5.3
OSMO_UEBER_ACHSE = 24.0            # Kamera-Unterkante über der Achse (Schnellwechsel-Adapter, NACHMESSEN)
OSMO_GR = (70.5, 32.8, 44.2)       # x, y, z
NEIGUNG = (0.0, 12.0, 15.0)        # Grad nach unten (eingestellt 12), Freiraum für 0..15

WAND = 2.4                         # horizontaler Versatz -> ~1,9 mm Normalenwand an den Schrägen
MAGNET_D, MAGNET_T = 6.3, 3.2      # Magnet 6 x 3

# Riss: Schlitz 5 mm durch die Wand, innen Tasche 11 mm x 1 mm für COB-Streifen / weißen Diffusor
RISS_SCHLITZ, RISS_TASCHE, RISS_TASCHE_T = 5.0, 11.0, 1.0


# ---------------- Helfer ----------------
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def zyl(x, y, z0, z1, d):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def achteck(cx, cy, hx, hy, fase):
    return [(cx - hx + fase, cy - hy), (cx + hx - fase, cy - hy), (cx + hx, cy - hy + fase), (cx + hx, cy + hy - fase),
            (cx + hx - fase, cy + hy), (cx - hx + fase, cy + hy), (cx - hx, cy + hy - fase), (cx - hx, cy - hy + fase)]


def versatz(pts, d):
    """Konvexes Polygon (gegen den Uhrzeigersinn) um d nach außen (d<0: innen) versetzen, Kanten bleiben parallel."""
    n = len(pts); linien = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        l = math.hypot(x1 - x0, y1 - y0); nx, ny = (y1 - y0) / l, -(x1 - x0) / l   # Außennormale (CCW)
        linien.append(((x0 + nx * d, y0 + ny * d), (x1 - x0, y1 - y0)))
    aus = []
    for i in range(n):
        (p, r), (q, s) = linien[i - 1], linien[i]
        det = r[0] * s[1] - r[1] * s[0]
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / det
        aus.append((p[0] + t * r[0], p[1] + t * r[1]))
    return aus


def zwischen(a, b, t):
    return [(pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t) for pa, pb in zip(a, b)]


def poly_z(z, pts):
    return Plane.XY.offset(z) * Polygon(*pts, align=None)


def poly_y(y, pts_xz):
    return Plane.XZ.offset(-y) * Polygon(*pts_xz, align=None)


def prisma(pts, z0, z1):
    return extrude(poly_z(z0, pts), amount=z1 - z0)


def band(punkte, breite):
    """Gezackter Riss: Rechteck je Strecke + Quadrat an jedem Knick."""
    teil = None
    for (x0, y0), (x1, y1) in zip(punkte[:-1], punkte[1:]):
        l = math.hypot(x1 - x0, y1 - y0); w = math.degrees(math.atan2(y1 - y0, x1 - x0))
        r = Pos((x0 + x1) / 2, (y0 + y1) / 2, 80) * Rot(0, 0, w) * Box(l, breite, 200)
        teil = r if teil is None else teil + r
    for x, y in punkte[1:-1]:
        teil += Pos(x, y, 80) * Rot(0, 0, 45) * Box(breite, breite, 200)
    return teil


def schale_z(unten, oben, z0, z1, wand=WAND, deckel=WAND):
    """Unten offene Schale aus zwei z-Querschnitten (gleiche Eckenzahl)."""
    aussen = loft([poly_z(z0, unten), poly_z(z1, oben)], ruled=True)
    t_u = -1.0 / (z1 - z0); t_o = (z1 - deckel - z0) / (z1 - z0)
    innen = loft([poly_z(z0 - 1, versatz(zwischen(unten, oben, t_u), -wand)),
                  poly_z(z1 - deckel, versatz(zwischen(unten, oben, t_o), -wand))], ruled=True)
    innen1 = loft([poly_z(z0 - 1, versatz(zwischen(unten, oben, t_u), -wand + RISS_TASCHE_T)),
                   poly_z(z1 - deckel + RISS_TASCHE_T, versatz(zwischen(unten, oben, t_o), -wand + RISS_TASCHE_T))],
                  ruled=True)
    return aussen, innen, innen1


# ---------------- Vorderkörper ----------------
VK_Z0, VK_Z1 = DECK_O, 80.0
VK_UNTEN = achteck(0, -0.5, 72, 66.5, 22)
VK_OBEN = achteck(0, 5.5, 48, 53.5, 12)
RISS_VK = [[(-40, 50), (-34, -10), (20, -46)], [(-34, -10), (-58, -30)]]
GITTER = dict(cx=4, cy=8, halb=22, schlitz=3.0, teilung=7.0)


def vorderkoerper():
    aussen, innen, innen1 = schale_z(VK_UNTEN, VK_OBEN, VK_Z0, VK_Z1)
    s = aussen - innen
    # Magnet-Böcke innen an den Seitenwänden
    for x in (-66, 66):
        for y in (-30, 30):
            bock = box(x - 4.5 if x > 0 else x - 3.5, x + 3.5 if x > 0 else x + 4.5, y - 6, y + 6, VK_Z0, VK_Z0 + 7) & aussen
            s += bock
            s -= zyl(x, y, VK_Z0 - 1, VK_Z0 + MAGNET_T, MAGNET_D)
    # Riss
    for linie in RISS_VK:
        s -= band(linie, RISS_SCHLITZ) & aussen
        s -= band(linie, RISS_TASCHE) & innen1
    # Lüftungsgitter über dem Jetson-Lüfter: diagonale Schlitze im Deckel
    g = GITTER; sch = None
    for k in range(-6, 7):
        d = k * g["teilung"]
        r = Pos(g["cx"] + d / math.sqrt(2), g["cy"] + d / math.sqrt(2), VK_Z1) * Rot(0, 0, 45) * Box(g["schlitz"], 90, 12)
        sch = r if sch is None else sch + r
    sch &= box(g["cx"] - g["halb"], g["cx"] + g["halb"], g["cy"] - g["halb"], g["cy"] + g["halb"], VK_Z1 - 8, VK_Z1 + 2)
    s -= sch
    # Abluft: drei Schlitze je Seite unten
    for sx in (-1, 1):
        for i in range(3):
            z = VK_Z0 + 6 + i * 6
            s -= Pos(sx * 70, -2, z + 1.5) * Box(30, 48, 3)
    # Kabeldurchlass hinten auf Deckhöhe
    s -= box(-9, 9, -75, -55, VK_Z0 - 1, VK_Z0 + 8)
    return s


# ---------------- Kopfhaube ----------------
KH_Z0, KH_Z1 = DECK_O, 112.0
KH_UNTEN = achteck(0, 95, 47, 27, 12)
KH_OBEN = achteck(0, 93, 43, 23, 10)
KH_MAGNETE = [(-40, 80), (40, 80), (-40, 108), (40, 108)]


def osmo_huelle(neigung):
    y_a, z_a = GP_ACHSE
    k = box(-OSMO_GR[0] / 2, OSMO_GR[0] / 2, y_a - OSMO_GR[1] / 2, y_a + OSMO_GR[1] / 2,
            z_a + OSMO_UEBER_ACHSE, z_a + OSMO_UEBER_ACHSE + OSMO_GR[2])
    adapter = box(-22, 22, y_a - 15, y_a + 15, z_a + GP_R + 1.0, z_a + OSMO_UEBER_ACHSE)   # Schnellwechsel-Adapter (Annahme)
    return Pos(0, y_a, z_a) * Rot(-neigung, 0, 0) * Pos(0, -y_a, -z_a) * (k + adapter)


def kopfhaube():
    aussen, innen, _ = schale_z(KH_UNTEN, KH_OBEN, KH_Z0, KH_Z1)
    s = aussen - innen
    # Visier: Front offen für Linse + Frontdisplay
    s -= box(-37.5, 37.5, 100, 130, 47, 104)
    # Nebenaugen (Spinnenaugen) im Deckel vorne: 2 x 5-mm-LED, 2 x 3-mm-LED
    for x, d in ((-11, 5.2), (11, 5.2), (-24, 3.2), (24, 3.2)):
        s -= zyl(x, 108, KH_Z1 - 10, KH_Z1 + 2, d)
    # Magnet-Böcke hinten/vorne unten an den Seiten
    for x, y in KH_MAGNETE:
        s += box(x - 4.5, x + 4.5, y - 5, y + 5, KH_Z0, KH_Z0 + 7) & aussen
        s -= zyl(x, y, KH_Z0 - 1, KH_Z0 + MAGNET_T, MAGNET_D)
    # USB-C-Seitenöffnung links (Osmo-Kabel)
    s -= box(-60, -30, 78, 96, 60, 82)
    return s


# ---------------- Kinn (GoPro 3 Finger) ----------------
def kinn():
    y_a, z_a = GP_ACHSE
    rechteck = lambda x, y0, y1: [(-x, y0), (x, y0), (x, y1), (-x, y1)]
    k = box(-27, 27, 72, 112, 19.5, DECK_U - 11)                                  # Wanne unten
    k += loft([poly_z(DECK_U - 11, rechteck(27, 72, 112)), poly_z(DECK_U, rechteck(38, 68, 116))], ruled=True)  # 45°-Flansch, stützfrei
    k -= box(-25, 25, 74, 110, 22.5, DECK_U + 1)
    k -= box(-25, -9.5, 82, 102, 19, 23)                                          # Platz für den Rändelknopf der M5
    for x in (-31, 31):
        for y in (71, 113):
            k -= zyl(x, y, DECK_U - 6, DECK_U + 1, 4.2)               # Gewindeeinsätze M3
    xs = [-GP_FINGER * 1.5 - GP_SPALT, -GP_FINGER / 2, GP_FINGER / 2 + GP_SPALT]
    for x0 in xs:
        f = Pos(x0 + GP_FINGER / 2, y_a, z_a) * Rot(0, 90, 0) * Cylinder(GP_R, GP_FINGER)
        f += box(x0, x0 + GP_FINGER, y_a - GP_R, y_a + GP_R, 22.0, z_a)
        k += f
    # Mutternest M5 außen am rechten Finger
    x_r = xs[-1] + GP_FINGER
    k += Pos(x_r + 2.0, y_a, z_a) * Rot(0, 90, 0) * Cylinder(GP_R, 4.0) + box(x_r, x_r + 4, y_a - GP_R, y_a + GP_R, 22.0, z_a)
    sechs = Polygon(*[(4.75 * math.cos(math.radians(60 * i)), 4.75 * math.sin(math.radians(60 * i))) for i in range(6)],
                    align=None)                                               # M5-Mutter SW 8 (+0,2)
    k -= Pos(x_r + 2.6, y_a, z_a) * Rot(0, 90, 0) * extrude(sechs, amount=3.0, both=True)
    k -= Pos(0, y_a, z_a) * Rot(0, 90, 0) * Cylinder(GP_LOCH / 2, 40)
    return k


# ---------------- Hinterleib ----------------
HL_BAUCH = DECK_O                  # flacher Bauch liegt auf dem Stiel des Decks
HL_K = 0.5
HL_SCHNITTE = [(-74, 26), (-100, 56), (-122, 60), (-158, 36), (-192, 8)]   # (y, halbe Breite w)
RISS_HL = [[(-4, -82), (-12, -112), (14, -148), (4, -180)], [(-12, -112), (-40, -126)]]


def hl_quer(w, d=0.0):
    k = HL_K
    pts = [(-0.5 * w, 0), (0.5 * w, 0), (w, 0.9 * k * w), (0.42 * w, 1.65 * k * w), (0, 2 * k * w),
           (-0.42 * w, 1.65 * k * w), (-w, 0.9 * k * w)]
    pts = [(x, z + HL_BAUCH) for x, z in pts]
    return versatz(pts, d) if d else pts


def hl_oben_quer(w):
    k = HL_K
    return [(-w, 0.9 * k * w + HL_BAUCH), (w, 0.9 * k * w + HL_BAUCH), (0.42 * w, 1.65 * k * w + HL_BAUCH),
            (0, 2 * k * w + HL_BAUCH), (-0.42 * w, 1.65 * k * w + HL_BAUCH)][::1]


def hl_bauch_grundriss(d=0.0):
    pts = [(0.5 * w, y) for y, w in HL_SCHNITTE] + [(-0.5 * w, y) for y, w in HL_SCHNITTE[::-1]]
    pts = pts[::-1] if _flaeche(pts) < 0 else pts
    return versatz(pts, d) if d else pts


def _flaeche(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2


def _ccw(p):
    return p if _flaeche(p) > 0 else p[::-1]


def hinterleib():
    aussen = loft([poly_y(y, _ccw(hl_quer(w))) for y, w in HL_SCHNITTE], ruled=True)
    innen_s = [(y + (WAND if i == 0 else 0) - (WAND if i == len(HL_SCHNITTE) - 1 else 0), w) for i, (y, w) in
               enumerate(HL_SCHNITTE)]
    innen = loft([poly_y(y, versatz(_ccw(hl_quer(w)), -WAND)) for y, w in innen_s[:-1]]
                 + [poly_y(innen_s[-1][0] - 0.0, versatz(_ccw(hl_quer(max(innen_s[-1][1], 7.0))), -WAND * 0.6))],
                 ruled=True)
    innen1 = loft([poly_y(y, versatz(_ccw(hl_quer(w)), -WAND + RISS_TASCHE_T)) for y, w in innen_s[:-1]]
                  + [poly_y(innen_s[-1][0], versatz(_ccw(hl_quer(max(innen_s[-1][1], 7.0))), -WAND * 0.6 + 0.5))],
                  ruled=True)
    oben = loft([poly_y(y, _ccw(hl_oben_quer(w))) for y, w in HL_SCHNITTE], ruled=True)
    s = aussen - innen
    s -= prisma(hl_bauch_grundriss(-WAND), HL_BAUCH - 1, HL_BAUCH + WAND + 0.05)       # unten offen
    for linie in RISS_HL:
        s -= band(linie, RISS_SCHLITZ) & oben
        s -= band(linie, RISS_TASCHE) & innen1 & oben
    s -= box(-6, 6, -80, -70, HL_BAUCH - 1, HL_BAUCH + 9)                             # Kabel vom Stiel
    # Magnet-Böcke unten innen
    boden = hl_bauch_grundriss(-(WAND + 0.3))
    for y, x in ((-100, 22), (-150, 18)):
        for sx in (-1, 1):
            b = box(sx * x - 4.5, sx * x + 4.5, y - 5, y + 5, HL_BAUCH + 3.0, HL_BAUCH + 10) & aussen
            s += b
            s -= zyl(sx * x, y, HL_BAUCH + 3.0 - 0.1, HL_BAUCH + 3.0 + MAGNET_T, MAGNET_D)
    # Bauchplatte (trägt Elektronik, verschraubt mit dem Stiel)
    p = prisma(boden, HL_BAUCH, HL_BAUCH + 3.0)
    for y, x in ((-100, 22), (-150, 18)):
        for sx in (-1, 1):
            p -= zyl(sx * x, y, HL_BAUCH + 3.0 - MAGNET_T, HL_BAUCH + 3.1, MAGNET_D)
    for y in (-84, -96):
        p += zyl(0, y, HL_BAUCH + 3.0, HL_BAUCH + 8.0, 9.0)
        p -= zyl(0, y, HL_BAUCH - 1, HL_BAUCH + 7.5, 4.2)                                # M3-Einsatz von unten
    for y in range(-110, -175, -12):                                                  # Kabelbinder-Schlitze
        for sx in (-1, 1):
            p -= box(sx * 10 - 1.5, sx * 10 + 1.5, y - 3, y + 3, HL_BAUCH - 1, HL_BAUCH + 4)
    return s, p


# ---------------- Deck ----------------
def deck():
    umriss = prisma(VK_UNTEN, DECK_U, DECK_O)
    d = umriss + box(-48, 48, 55, 123, DECK_U, DECK_O) + box(-12, 12, -102, -60, DECK_U, DECK_O)
    d -= box(-25, 25, 72, 112, DECK_U - 1, DECK_O + 1)                              # Fenster für Kinn/Adapter
    # Auflage auf losen Hülsen (eigenes Teil) über den Gewindelöchern der oberen Versteifung, M3 von oben.
    # Bohrung 5,0 + Scheibe: ±0,8 mm Ausgleich, weil die Lage aus der URDF stammt.
    for x, y in BEIN_P:
        d -= zyl(x, y, DECK_U - 1, DECK_O + 1, 5.0)
        d -= zyl(x, y, DECK_O - 1.2, DECK_O + 1, 9.5)
    # Jetson-Bolzen
    jx, jy = JETSON_MITTE; lx, ly = JETSON_LOCH
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = jx + sx * lx / 2, jy + sy * ly / 2
            d += zyl(x, y, DECK_O - 0.1, DECK_O + JETSON_BOLZEN_H, 8.0)
            d -= zyl(x, y, DECK_U - 1, DECK_O + JETSON_BOLZEN_H + 1, 3.6)
            d -= Pos(x, y, DECK_U) * extrude(Polygon(*[(3.1 * math.cos(math.radians(60 * i + 30)),
                                                       3.1 * math.sin(math.radians(60 * i + 30))) for i in range(6)],
                                                     align=None), amount=2.4)
    # Servo2040 unten: Langlöcher in y
    sx0, sy0 = SERVO2040_MITTE; ax, ay = SERVO2040_LOCH
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx0 + sx * ax / 2, sy0 + sy * ay / 2
            d -= box(x - 1.4, x + 1.4, y - 2.5, y + 2.5, DECK_U - 1, DECK_O + 1) + zyl(x, y - 2.5, DECK_U - 1, DECK_O + 1, 2.8) \
                + zyl(x, y + 2.5, DECK_U - 1, DECK_O + 1, 2.8)
    # IMU-Klebefeld (Mulde 0,6 mm, Ausrichtung)
    d -= box(IMU_MITTE[0] - 10.8, IMU_MITTE[0] + 10.8, IMU_MITTE[1] - 8.4, IMU_MITTE[1] + 8.4, DECK_U - 1, DECK_U + 0.6)
    # Kabel: USB Jetson<->Servo2040 hinten, Strom links/rechts
    d -= box(-12, 12, -68, -60, DECK_U - 1, DECK_O + 1)
    for sx in (-1, 1):
        d -= box(sx * 52 - 4, sx * 52 + 4, -15, 15, DECK_U - 1, DECK_O + 1)
    # Magnettaschen: Vorderkörper (4), Kopfhaube (4)
    for x in (-66, 66):
        for y in (-30, 30):
            d -= zyl(x, y, DECK_O - MAGNET_T, DECK_O + 1, MAGNET_D)
    for x, y in KH_MAGNETE:
        d -= zyl(x, y, DECK_O - MAGNET_T, DECK_O + 1, MAGNET_D)
    # Kinn-Schrauben M3 + Senkung oben; Hinterleib-Schrauben M3 von unten mit Senkung
    for x in (-31, 31):
        for y in (71, 113):
            d -= zyl(x, y, DECK_U - 1, DECK_O + 1, 3.4) + zyl(x, y, DECK_O - 2.0, DECK_O + 1, 6.2)
    for y in (-84, -96):
        d -= zyl(0, y, DECK_U - 1, DECK_O + 1, 3.4) + zyl(0, y, DECK_U - 1, DECK_U + 2.0, 6.2)
    return d


def huelsen():
    h = None
    for x, y in BEIN_P:
        t = zyl(x, y, Z_STEIF, DECK_U, HUELSE_D) - zyl(x, y, Z_STEIF - 1, DECK_U + 1, HUELSE_BOHR)
        h = t if h is None else h + t
    return h


def riss_licht():
    """Leuchtende Rissflächen für die Ansicht: Schlitzvolumen in der Außenwand."""
    aussen, innen, _ = schale_z(VK_UNTEN, VK_OBEN, VK_Z0, VK_Z1)
    vk = None
    for linie in RISS_VK:
        t = band(linie, RISS_SCHLITZ) & (aussen - innen)
        vk = t if vk is None else vk + t
    h_aussen = loft([poly_y(y, _ccw(hl_quer(w))) for y, w in HL_SCHNITTE], ruled=True)
    oben = loft([poly_y(y, _ccw(hl_oben_quer(w))) for y, w in HL_SCHNITTE], ruled=True)
    h_innen = loft([poly_y(y, versatz(_ccw(hl_quer(w)), -WAND)) for y, w in HL_SCHNITTE[:-1]], ruled=True)
    hl = None
    for linie in RISS_HL:
        t = band(linie, RISS_SCHLITZ) & oben & (h_aussen - h_innen)
        hl = t if hl is None else hl + t
    return {"riss_vk": vk, "riss_hl": hl}


def teile_im_koerper():
    hl, platte = hinterleib()
    return {"deck": deck(), "kinn": kinn(), "kopfhaube": kopfhaube(), "vorderkoerper": vorderkoerper(),
            "hinterleib": hl, "bauchplatte": platte, "huelsen": huelsen()}


# Druck-Lage: (Drehung, Begründung)
DRUCK = {"deck": ((0, 0, 0), "Unterseite auf die Platte, Jetson-Bolzen oben"),
         "kinn": ((0, 0, 0), "Wannenboden auf die Platte, Finger stehen nach oben"),
         "kopfhaube": ((180, 0, 0), "Deckel auf die Platte"),
         "vorderkoerper": ((180, 0, 0), "Deckel auf die Platte"),
         "hinterleib": ((0, 0, 0), "offener Bauch auf die Platte, Baumstützen innen"),
         "bauchplatte": ((0, 0, 0), "flach"),
         "huelsen": ((0, 0, 0), "stehend")}


def fuer_druck(teil, drehung):
    t = Rot(*drehung) * teil
    bb = t.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * t


if __name__ == "__main__":
    aus = Path(sys.argv[1]); aus.mkdir(parents=True, exist_ok=True)
    druck = HIER / "druck/rumpf"; druck.mkdir(parents=True, exist_ok=True)
    info = {}
    for n, t in teile_im_koerper().items():
        export_stl(t, str(aus / f"koerper_{n}.stl"))
        dt = fuer_druck(t, DRUCK[n][0]); export_stl(dt, str(druck / f"{n}.stl"))
        bb = dt.bounding_box()
        info[n] = dict(volumen_cm3=round(t.volume / 1000, 1), gramm_petg=round(t.volume / 1000 * 1.27, 0),
                       druck_mm=[round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)], gueltig=t.is_valid)
        print(f"{n:14s} {info[n]}")
    json.dump(info, open(aus / "rumpf_teile.json", "w"), indent=1)
