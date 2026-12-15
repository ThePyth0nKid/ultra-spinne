"""Auswahlbogen Fuß-Design (Runde 2): Manschette über die Tibia-Spitze + Sohle, drei Richtungen.

A Kralle  – facettierte Manschette mit Knick am Schalter (wie ein Gelenk), Sohle als nach vorn gezogene Kralle, Zickzack-Riss
B Panzer  – drei Segmentplatten wie am Insektenbein, jede unten etwas größer, breite Stiefelsohle mit Profil
C Klinge  – schmal und hoch, scharfe Vorderkante mit Riss, Sohle als Dorn

Gleiche Technik in allen drei: Schalter D2F-L, Stange, Rahmen, Kabelraum 6 mm, verdeckter Kanal entlang der Tibia-Vorderkante.
Koordinaten wie ultra_fuss_v2: y entlang der Tibia (oben = Knie), z = Tibia-Dicke (+z vorn, Kabelseite), Halbschalen-Schnitt x = 0.
Aufruf: python cad/fuss_design.py <ausgabeordner>   → fuss_<A|B|C>.glb (Knoten: tibia, halter_links/rechts, rahmen, stange, schalter) + fuss_design.json
"""
import json
import math
import sys
from pathlib import Path

from build123d import Box, Plane, Polygon, Pos, Rot, loft, export_stl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ultra_fuss_v2 as f

RUHE, G = f.GEWAEHLT
RISS = {}               # zuletzt gebaute Riss-Füllung je Richtung (für das Bild: goldene Einlage)
ZC = f.ZC
OBEN = -56.0            # Oberkante der Manschette (36 mm über der Tibia-Spitze bei −91,75)
WAND = 1.6


def tibia_vorn(y):
    """Vorderkante (größtes z) der Tibia, gemessen 28.11. zwischen y −90 und −40 (linear, ±0,1 mm)."""
    return -20.83 + 0.195 * (y + 76)


def tibia_breit(y):
    return 5.59 + 0.037 * (y + 76)


def flaeche(y, pts_xz):
    pl = Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))   # lokales y = −Z
    return pl * Polygon(*[(x, -z) for x, z in pts_xz], align=None)


def gestapelt(ebenen):
    return loft([flaeche(y, pts) for y, pts in ebenen], ruled=True)


def achteck(hx, z0, z1, fase, fx=None):
    """fx: Fase in x (Standard = fase). fx > fase macht die Fase steiler als 45° zur Flanke (druckbar, wenn die Flanke unten liegt)."""
    fx = fase if fx is None else fx
    return [(-hx + fx, z0), (hx - fx, z0), (hx, z0 + fase), (hx, z1 - fase),
            (hx - fx, z1), (-hx + fx, z1), (-hx, z1 - fase), (-hx, z0 + fase)]


def sechseck(hx, z0, z1, spitze):
    zm = (z0 + z1) / 2
    return [(-hx + spitze, z0), (hx - spitze, z0), (hx, zm), (hx - spitze, z1), (-hx + spitze, z1), (-hx, zm)]


def klinge(hx, z0, z1, vorn_spitz=0.55):
    """Linsenförmig: hinten stumpf, vorn (z1) scharfe Kante."""
    zk = z0 + (z1 - z0) * vorn_spitz
    return [(-hx * .7, z0), (hx * .7, z0), (hx, z0 + (zk - z0) * .45), (hx * .85, zk), (0, z1), (-hx * .85, zk), (-hx, z0 + (zk - z0) * .45)]


def vorn_min(y):
    """Kleinste erlaubte Vorderkante der Außenhaut auf Höhe y (Kanal + Wand)."""
    return max(f.KANAL_Z, kanal_z(y)) + f.KANAL_T / 2 + WAND


def kanal_z(y):
    return f.KANAL_Z if y <= -80 else tibia_vorn(y) + 0.2 + 1.0 + f.KANAL_T / 2


def kanal(m):
    """Verdeckter Kanal: gerade aus dem Kabelraum bis y −80, dann parallel zur Tibia-Vorderkante bis oben."""
    b, t = f.KANAL_B / 2, f.KANAL_T / 2
    unten = f.box(-b, b, m["schalter_o"], -79.9, f.KANAL_Z - t, f.KANAL_Z + t)
    schraeg = gestapelt([(-80.0, [(-b, kanal_z(-80) - t), (b, kanal_z(-80) - t), (b, kanal_z(-80) + t), (-b, kanal_z(-80) + t)]),
                         (OBEN + 1, [(-b, kanal_z(OBEN + 1) - t), (b, kanal_z(OBEN + 1) - t), (b, kanal_z(OBEN + 1) + t), (-b, kanal_z(OBEN + 1) + t)])])
    return unten + schraeg


def riss(punkte, x_flanke, breite=1.1, tiefe=0.9):
    """Zickzack-Fuge aus Strecken (y, z) auf beiden x-Flanken. x_flanke(y) = Außenkante bei y."""
    fugen = None
    for (y0, z0), (y1, z1) in zip(punkte, punkte[1:]):
        lang = math.hypot(y1 - y0, z1 - z0) + breite
        w = math.degrees(math.atan2(z1 - z0, y1 - y0))
        xm = x_flanke((y0 + y1) / 2)
        for s in (-1, 1):
            k = Pos(s * xm, (y0 + y1) / 2, (z0 + z1) / 2) * Rot(-w, 0, 0) * Box(tiefe * 2, lang, breite)
            fugen = k if fugen is None else fugen + k
    return fugen


def lin(y, ya, va, yb, vb):
    return va + (vb - va) * (y - ya) / (yb - ya)


# ---------- A Kralle ----------
# Seit Welle 2 (29.11.): Außenflanke ist EINE ebene Keilfläche (oben breit, unten schmal). Die Halbschale liegt beim Druck
# mit dieser Flanke auf dem Bett, die Schnittfläche zeigt nach oben: Taschen, Kanal und Tibia-Sitz sind oben offen,
# es gibt keine Brücken mehr (Welle 2: 12–16 mm breite Decken in der Luft → raue, durchhängende Taschen).
FLANKE_O, FLANKE_U = 9.1, 5.2     # halbe Breite oben (y = OBEN) und unten (Brücke): Wand ≥ 2 mm um die Tibia, auch unter der Riss-Fuge ≥ 1,2
FASE_X = 1.1                      # Fasen 10 % steiler als 45°: druckbar auf der Flanke


def flanke(y, m):
    return lin(y, OBEN, FLANKE_O, m["bruecke_u"], FLANKE_U)


def aussen_a(m):
    zv = vorn_min(OBEN) + .4
    a = lambda y, z0, z1, fase: (y, achteck(flanke(y, m), z0, z1, fase, fase * FASE_X))
    eb = [
        a(OBEN, -34.0, zv, 2.4),
        a(-80, -34.4, -15.4, 2.6),
        a(m["schalter_u"], -38.4, -15.6, 2.6),     # Knick (Seitenansicht): tiefste Stelle am Schalter
        a(m["steg_o"] - .5, -37.4, -16.8, 2.4),
        a(m["bruecke_u"], ZC - 8.6, ZC + 8.6, 1.8),
    ]
    k = gestapelt(eb)
    xf = lambda y: flanke(y, m)
    r = riss([(-60, ZC + 6), (-67, ZC + 1), (-72, ZC + 5), (-79, ZC - 1), (-86, ZC + 3)], xf, tiefe=.7)
    RISS['A'] = k & r
    return k - r


def sohle_a(m):
    o, u = m["polster_o"], m["polster_u"]
    return gestapelt([
        (o, achteck(3.4, ZC - 6.9, ZC + 6.9, 1.4)),            # so breit wie die Seitenstege: Druck kopfüber ohne Überhang
        (o - 2.3, achteck(5.6, ZC - 8.0, ZC + 8.8, 2.2)),      # 45° nach außen
        (u - 1.0, achteck(4.2, ZC - 5.0, ZC + 8.2, 1.6)),
        (u - 4.5, achteck(1.6, ZC + 1.5, ZC + 6.5, .6)),         # Krallenspitze vorn
    ])


# ---------- B Panzer ----------
def aussen_b(m):
    segmente = [(OBEN, -74.0, 0.0), (-74.0, -97.0, 0.5), (-97.0, m["bruecke_u"], 1.0)]
    k = None
    for y0, y1, plus in segmente:
        zo0 = max(vorn_min(y0), -16.1) + .6 + plus
        zo1 = max(vorn_min(y1 + .01), -15.6) + .9 + plus
        x0 = (tibia_breit(y0) + 2.0 if y0 > -91 else 7.0) + plus
        x1 = max(7.6, x0 + .4) + plus
        zu0, zu1 = -34.2 - plus, -38.8 - plus
        if y1 == m["bruecke_u"]:
            x1, zu1, zo1 = 7.8 + plus, ZC - 11.8, ZC + 11.8
        seg = gestapelt([(y0, sechseck(x0, zu0, zo0, 2.0)), (y1 + .8, sechseck(x1, zu1, zo1, 2.2)),
                         (y1, sechseck(x1 - .6, zu1 + .6, zo1 - .6, 2.0))])
        k = seg if k is None else k + seg
    r = riss([(-62, ZC + 3), (-70, ZC - 2)], lambda y: tibia_breit(y) + 2.2)
    RISS['B'] = k & r
    return k - r


def sohle_b(m):
    o, u = m["polster_o"], m["polster_u"]
    s = gestapelt([
        (o, sechseck(5.8, ZC - 8.6, ZC + 8.6, 1.6)),
        (o - 2.4, sechseck(8.4, ZC - 12.4, ZC + 12.4, 1.6)),    # 45° für den Druck kopfüber
        (u - .6, sechseck(8.4, ZC - 12.4, ZC + 12.4, 1.6)),
    ])
    for dz in (-6, 0, 6):
        s -= Pos(0, u - .1, ZC + dz) * Box(20, 2.0, 1.6)
    return s


# ---------- C Klinge ----------
def aussen_c(m):
    eb = [
        (OBEN, klinge(tibia_breit(OBEN) + 1.9, -33.8, vorn_min(OBEN) + 3.5)),
        (-80, klinge(7.7, -34.2, -12.0)),
        (m["kabel_o"], klinge(7.6, -38.6, -9.5, .8)),
        (m["steg_o"], klinge(6.6, -38.0, -11.0, .8)),        # voller: Hebelraum (z bis ZC+9,3) braucht Wand
        (m["bruecke_u"], klinge(6.0, ZC - 9.4, ZC + 13.0, .8)),
    ]
    k = gestapelt(eb)
    # Riss entlang der Klingenkante: schmale Fuge in der Spitze
    zk = [(OBEN, vorn_min(OBEN) + 3.5), (-80, -12.0), (m["kabel_o"], -9.5), (m["steg_o"], -11.0)]
    voll = k
    for (y0, z0), (y1, z1) in zip(zk, zk[1:]):
        lang = math.hypot(y1 - y0, z1 - z0)
        w = math.degrees(math.atan2(z1 - z0, y1 - y0))
        k -= Pos(0, (y0 + y1) / 2, (z0 + z1) / 2) * Rot(-w, 0, 0) * Box(1.0, lang, 2.2)
    RISS['C'] = voll - k
    return k


def sohle_c(m):
    o, u = m["polster_o"], m["polster_u"]
    return gestapelt([
        (o, klinge(4.6, ZC - 7.6, ZC + 8.4)),
        (o - 1.2, klinge(5.4, ZC - 8.4, ZC + 9.6)),
        (u - 5.0, klinge(1.4, ZC - 1.0, ZC + 3.0)),
    ])


RICHTUNGEN = {"A": ("Kralle", aussen_a, sohle_a), "B": ("Panzer", aussen_b, sohle_b), "C": ("Klinge", aussen_c, sohle_c)}


def bauen(kenn, luft=None, feder=False, kennung=0, filament_stifte=False, opfer=False):
    """luft: Spiel des Rahmens je Seite (Standard f.RAHMEN_LUFT); feder: Federtasche in der Brücke; kennung: Kerben am Rahmen.
    filament_stifte: Schalter auf Filamentstiften statt auf angedruckten Zapfen. Seit 14.12. abends wieder Zapfen
    (Nelson: Prototyp-Prinzip „Schalter aufschieben, sitzt fest“). Die Halbschalen liegen beim Druck auf der Außenflanke,
    die Schnittfläche oben → Zapfen wachsen nach oben (die Stifte stammten noch aus der alten Lage auf der Schnittfläche)."""
    name, aussen, sohle = RICHTUNGEN[kenn]
    links, rechts, m = f.halter(G, RUHE, aussen=aussen, kanal=kanal, filament_stifte=filament_stifte, feder=feder)
    r, _ = f.rahmen(G, RUHE, sohle=sohle, luft=luft, kennung=kennung, opfer=opfer)
    teile = {"halter_links": links, "halter_rechts": rechts, "rahmen": r, "stange": f.stange(G, RUHE),
             "schalter": f.schalter_platzhalter(G, RUHE)}
    if RISS.get(kenn) is not None and RISS[kenn].solids():
        teile["riss"] = RISS[kenn]
    return teile, m


def wand_pruefen(teile):
    """Kanal und Tibia dürfen nirgends die Außenhaut durchbrechen: Halter muss geschlossen um den Kanal liegen."""
    m = f.masse(G, RUHE)
    k = kanal(m)
    h = teile["halter_links"] + teile["halter_rechts"]
    huelle = h.bounding_box()
    return {"kanal_mm3": round(k.volume, 1), "halter_mm3": round(h.volume, 1),
            "hoehe_mm": round(huelle.size.Y, 1)}


def auf_flanke(teil, seite, m):
    """Halbschale mit der ebenen Außenflanke aufs Bett legen (Schnittfläche oben). seite +1 = rechts (x ≥ 0)."""
    neigung = math.degrees(math.atan((FLANKE_O - FLANKE_U) / (OBEN - m["bruecke_u"])))
    t = Rot(0, 90 * seite, 0) * Rot(0, 0, seite * neigung) * teil
    bb = t.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * t


def druckteile(kenn, ziel, luft=None, feder=False, kennung=0, endung=""):
    """STL je Druckteil in Druckausrichtung. A: Halbschalen auf der Außenflanke (Schnittfläche oben), Rahmen kopfüber.
    B, C: noch die alte Lage auf der Schnittfläche (haben Brücken, Druck-Prüfung meldet das)."""
    from build123d import export_stl as stl
    teile, m = bauen(kenn, luft=luft, feder=feder, kennung=kennung, opfer=True)   # Opferrippen nur in der Druckdatei
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    if kenn == "A":
        stl(auf_flanke(teile["halter_links"], -1, m), str(ziel / f"fuss_{kenn}_halter_links{endung}.stl"))
        stl(auf_flanke(teile["halter_rechts"], 1, m), str(ziel / f"fuss_{kenn}_halter_rechts{endung}.stl"))
    else:
        stl(f.fuer_druck(teile["halter_links"], "links_schnitt"), str(ziel / f"fuss_{kenn}_halter_links.stl"))
        stl(f.fuer_druck(teile["halter_rechts"], "rechts_schnitt"), str(ziel / f"fuss_{kenn}_halter_rechts.stl"))
    stl(f.fuer_druck(teile["rahmen"], "rahmen_kopf"), str(ziel / f"fuss_{kenn}_rahmen{endung}.stl"))
    return m


# --- Geteilter Rahmen (15.12.2026, nach Befund Welle 9) -------------------------------------------------------------
# Die Kralle ist 11,2 mm breit, der Rahmen 5,9 mm: einteilig gibt es keine saubere Drucklage (kopfüber 6,8-mm-Brücke,
# auf der Seite hängt die Kralle über). Deshalb: Rahmen flach auf der Seite (glatte Gleitflächen, keine Brücke, keine
# Opferrippen) + Kralle als eigenes Teil, Schnittfläche unten. Der Rahmen steckt mit seinem Fuß 1 mm tief in einer Tasche
# der Kralle (richtet aus, verdreht nicht), die Stahlstange geht durch den Rahmen 3 mm tief in die Kralle, dazu Kleber.
HOLM_U = 1.5          # Unterholm: so tief reicht der Rahmen unter polster_o
TASCHE_T = 1.0        # so tief steckt er in der Kralle
TASCHE_LUFT = 0.10    # Spiel je Seite in der Tasche (Kleber füllt)
STANGE_KRALLE = 3.0   # Stange reicht so weit zusätzlich in die Kralle


def geteilt(teile, m, luft=None):
    """Rahmen (einteilig, ohne Opferrippen) → (rahmen, kralle, stangenlänge) in Einbaulage."""
    luft = f.RAHMEN_LUFT if luft is None else luft
    r = teile["rahmen"]
    rx = f.HEBEL_BREIT / 2 + f.HEBEL_LUFT - luft
    fz = f.BRUECKE_Z + 2 * f.LUFT + f.SEITE - luft
    unten = m["polster_o"] - HOLM_U - TASCHE_T
    fuss = f.box(-rx, rx, unten, 0, f.ZC - fz, f.ZC + fz)
    rahmen = r & fuss
    tasche = f.box(-rx - TASCHE_LUFT, rx + TASCHE_LUFT, unten - TASCHE_LUFT, 0,
                   f.ZC - fz - TASCHE_LUFT, f.ZC + fz + TASCHE_LUFT)
    kralle = (r - tasche) & f.box(-30, 30, -300, m["polster_o"] - HOLM_U, -80, 30)
    tief = m["polster_o"] - f.SITZ_UNTEN - STANGE_KRALLE
    kralle -= f.zyl_y(tief, unten + 0.5, f.STANGE_PRESS)
    rahmen -= f.zyl_y(unten - 0.5, m["polster_o"], f.STANGE_PRESS)
    stange = round(m["stange"] + STANGE_KRALLE, 1)
    return rahmen, kralle, stange


def druckteile_geteilt(ziel, lufte=(0.30, 0.45), feder=True):
    """Probe: Halbschalen (wie Welle 9) + je Spiel ein flacher Rahmen (Kerben 1, 2, …) + eine Kralle."""
    from build123d import export_stl as stl
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    teile, m = bauen("A", luft=lufte[0], feder=feder, opfer=False)
    stl(auf_flanke(teile["halter_links"], -1, m), str(ziel / "fuss_A_halter_links.stl"))
    stl(auf_flanke(teile["halter_rechts"], 1, m), str(ziel / "fuss_A_halter_rechts.stl"))
    for i, luft in enumerate(lufte, 1):
        t, _ = bauen("A", luft=luft, feder=feder, kennung=i, opfer=False)
        rahmen, kralle, stange = geteilt(t, m, luft)
        stl(flach(Rot(0, 90, 0) * rahmen), str(ziel / f"fuss_A_rahmen_l{round(luft * 100):03d}.stl"))
        if i == 1:
            stl(flach(Rot(-90, 0, 0) * kralle), str(ziel / "fuss_A_kralle.stl"))
    return m, stange


def flach(t):
    bb = t.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * t


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "geteilt":
    # python cad/fuss_design.py geteilt <ziel> [luft1 luft2 …]
    lufte = tuple(float(x) for x in sys.argv[3:]) or (0.30, 0.45)
    m, stange = druckteile_geteilt(sys.argv[2], lufte)
    print("Stange", stange, "mm")
    sys.exit(0)


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "druck":
    # python cad/fuss_design.py druck <ziel> [A] [luft] [kennung] [feder 0/1]
    a = sys.argv
    luft = float(a[4]) if len(a) > 4 else None
    kennung = int(a[5]) if len(a) > 5 else 0
    feder = len(a) > 6 and a[6] == "1"
    endung = f"_l{round(luft * 100):03d}" if luft is not None else ""
    m = druckteile(a[3] if len(a) > 3 else "A", a[2], luft=luft, feder=feder, kennung=kennung, endung=endung)
    print("Stange", m["stange"], "mm")
    sys.exit(0)

if __name__ == "__main__":
    import trimesh
    from build123d import import_step
    aus = Path(sys.argv[1])
    aus.mkdir(parents=True, exist_ok=True)
    tib = import_step(str(f.TIBIA)) & f.box(-30, 30, -100, -20, -60, 10)
    infos = {}
    for kenn in (sys.argv[2:] or RICHTUNGEN):
        teile, m = bauen(kenn)
        teile["tibia"] = tib
        szene = trimesh.Scene()
        for n, t in teile.items():
            p = aus / f"_{kenn}_{n}.stl"
            export_stl(t, str(p))
            szene.add_geometry(trimesh.load(p), node_name=n, geom_name=n)
            p.unlink()
        szene.export(aus / f"fuss_{kenn}.glb")
        bb = (teile["halter_links"] + teile["halter_rechts"] + teile["rahmen"]).bounding_box()
        g = (teile["halter_links"].volume + teile["halter_rechts"].volume + teile["rahmen"].volume) / 1000 * 1.27
        infos[kenn] = {"name": RICHTUNGEN[kenn][0], "breite_x_mm": round(bb.size.X, 1), "tiefe_z_mm": round(bb.size.Z, 1),
                       "hoehe_mm": round(bb.size.Y, 1), "unter_tibia_mm": round(f.T_SPITZE - bb.min.Y, 1),
                       "gramm_petg_voll": round(g, 1)}
        print(kenn, infos[kenn], flush=True)
    (aus / "fuss_design.json").write_text(json.dumps(infos, ensure_ascii=False, indent=1))
