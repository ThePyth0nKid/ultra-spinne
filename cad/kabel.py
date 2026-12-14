"""Kabelwege am Bein: Kabelrohre (Clip + facettiertes Rohr) für Tibia und Femur, Bein-Steckleiste.

Tibia (H-0996): zwei Platten à 4 mm, dazwischen ≈ 6 mm Spalt. Der Clip umgreift die VORDERE Platte (+z), die Haken
greifen in den Spalt; vorn ein Rohr, das den verdeckten Kanal des Fußes fortsetzt (2 Adern 0,14 mm²).
Femur: Rahmen mit zwei Holmen 4 × 14 mm (y 10,5…14,5 bzw. −14,5…−10,5, z 0…14). Clip um einen Holm, außen ein Rohr für
Servokabel T + Fußadern.
Rohre mit seitlicher Nut: Kabel werden eingedrückt, kein Einfädeln nötig.

Druck: alles ohne Stützen. Clips stehen auf ihrem Profil (Rohrachse senkrecht, 8 mm hoch), Steckleiste auf dem Rücken.
Aufruf: python cad/kabel.py <ausgabeordner>  → STL je Teil + kabel.glb (Bezug Tibia/Femur) + kabel.json
"""
import json
import math
import sys
from pathlib import Path

from build123d import Box, Cylinder, Plane, Polygon, Pos, Rot, Text, extrude, export_stl, import_step, loft

HIER = Path(__file__).resolve().parent.parent
TIBIA = HIER / "vorlage/H-0996-Hardware/CAD/step/parts/tibia.step"
FEMUR = HIER / "vorlage/H-0996-Hardware/CAD/step/parts/femur.step"

SPIEL = 0.25
WAND = 1.6
HAKEN = 1.1            # wie weit die Haken hinter die Platte greifen
CLIP_L = 8.0           # Länge des Clips entlang des Beins
PLATTE_T = 4.0         # Dicke Tibia-Platte / Femur-Holm
# Kabel
ADER_D = 1.05          # 0,14 mm² mit Isolierung (≈ 26 AWG)
SERVO_KABEL = (3.8, 1.4)   # Annahme Flachkabel 3 × 26 AWG, im Passtest prüfen (Messung offen)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def achtkant_rohr_y(y0, y1, mitte_xz, r_aussen, r_innen, nut_b, nut_richtung):
    """Facettiertes Rohr entlang y. nut_richtung: (dx, dz) Einheitsvektor, wohin die Einsteck-Nut zeigt."""
    cx, cz = mitte_xz
    pts = [(cx + r_aussen * math.cos(math.pi / 8 + i * math.pi / 4), cz + r_aussen * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    pl = lambda y: Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    flach = lambda y: pl(y) * Polygon(*[(x, -z) for x, z in pts], align=None)
    r = loft([flach(y0), flach(y1)], ruled=True)
    r -= Pos(cx, (y0 + y1) / 2, cz) * Rot(90, 0, 0) * Cylinder(r_innen, abs(y1 - y0) + 2)
    dx, dz = nut_richtung
    # Nut: von der Bohrung nach außen
    laenge = r_aussen + 1
    w = math.degrees(math.atan2(dx, dz))
    r -= Pos(cx + dx * laenge / 2, (y0 + y1) / 2, cz + dz * laenge / 2) * Rot(0, w, 0) * Box(nut_b, abs(y1 - y0) + 2, laenge)
    return r


def tibia_platte(y):
    """Breite (x) und z-Lage der vorderen Tibia-Platte bei y, aus dem STEP gemessen."""
    tib = import_step(str(TIBIA))
    s = tib & box(-30, 30, y - .2, y + .2, -60, 10)
    teile = sorted(s.solids(), key=lambda t: t.bounding_box().max.Z)
    vorn = teile[-1].bounding_box()
    return vorn.size.X, vorn.min.Z, vorn.max.Z


def tibia_clip(y):
    """Clip um die vordere Tibia-Platte bei Höhe y, Rohr vorn (+z) für 2 Adern."""
    breite, z0, z1 = tibia_platte(y)
    bx = breite / 2 + SPIEL
    y0, y1 = y - CLIP_L / 2, y + CLIP_L / 2
    c = box(-bx - WAND, bx + WAND, y0, y1, z0 - HAKEN - .8, z1 + SPIEL + WAND)
    c -= box(-bx, bx, y0 - 1, y1 + 1, z0 - SPIEL, z1 + SPIEL)                         # Platte
    c -= box(-bx + HAKEN, bx - HAKEN, y0 - 1, y1 + 1, z0 - HAKEN - 2, z0)              # Öffnung hinten zwischen den Haken
    # Einführschrägen an den Haken (aufschieben von hinten)
    for s in (-1, 1):
        c -= Pos(s * (bx - HAKEN), (y0 + y1) / 2, z0 - HAKEN - .8) * Rot(0, 45, 0) * Box(1.2, CLIP_L + 2, 1.2)
    rohr_z = z1 + SPIEL + WAND + 2.2
    rohr = achtkant_rohr_y(y0, y1, (0, rohr_z), 3.4, 1.35, 1.0, (1, 0))              # 2 Adern, Nut seitlich
    c = c + rohr
    c -= Pos(0, (y0 + y1) / 2, rohr_z) * Rot(90, 0, 0) * Cylinder(1.35, CLIP_L + 2)   # Bohrung frei halten
    return c, {"y": y, "platte_breit": round(breite, 2), "platte_z": [round(z0, 2), round(z1, 2)], "rohr_z": round(rohr_z, 2)}


def femur_clip(x, seite=1):
    """Clip um einen Femur-Holm (seite +1: y 10,5…14,5), Rohr außen für Servokabel + Fußadern."""
    y_in, y_out = (10.5, 14.5) if seite > 0 else (-14.5, -10.5)
    x0, x1 = x - CLIP_L / 2, x + CLIP_L / 2
    lo, hi = min(y_in, y_out), max(y_in, y_out)
    c = box(x0, x1, lo - SPIEL - HAKEN - .8 if seite > 0 else lo - SPIEL - WAND,
            hi + SPIEL + WAND if seite > 0 else hi + SPIEL + HAKEN + .8, -SPIEL - WAND, 14 + SPIEL + WAND)
    c -= box(x0 - 1, x1 + 1, lo - SPIEL, hi + SPIEL, -SPIEL, 14 + SPIEL)                # Holm
    innen = lo - SPIEL if seite > 0 else hi + SPIEL                                     # Fensterseite
    oeffnung = box(x0 - 1, x1 + 1, innen - 3 if seite > 0 else innen, innen if seite > 0 else innen + 3, HAKEN - SPIEL, 14 - HAKEN + SPIEL)
    c -= oeffnung
    # Rohr außen, Achse entlang x: Rohr bauen entlang y und drehen
    r_innen = max(SERVO_KABEL) / 2 + 1.2
    rohr = achtkant_rohr_y(-CLIP_L / 2, CLIP_L / 2, (0, 0), r_innen + 1.6, r_innen, 1.8, (0, 1))
    y_rohr = (hi + SPIEL + WAND + r_innen + .8) if seite > 0 else (lo - SPIEL - WAND - r_innen - .8)
    rohr = Pos(x, y_rohr, 7.0) * Rot(0, 0, 90) * rohr                                    # Nut zeigt nach oben (+z)
    return c + rohr, {"x": x, "seite": seite, "rohr_innen_d": round(2 * r_innen, 2), "y_rohr": round(y_rohr, 2)}


# ---------- Bein-Steckleiste ----------
DUPONT = (7.9, 2.75)   # Querschnitt eines 3-poligen Dupont-Gehäuses (2,54er Raster) + Spiel
SCHACHT_T = 10.0
STECKER = ["C", "F", "T", "S"]


def steckleiste(bein="L1"):
    """4 Schächte nebeneinander (C, F, T, S), Buchstaben vorn eingeprägt, Bein-Kennung oben auf der Rückwand."""
    n = len(STECKER)
    raster = DUPONT[1] + 2.2               # Gehäusedicke + Steg
    b = n * raster + 2.2
    vorn, hinten = 1.8, 5.0
    tief = vorn + DUPONT[0] + hinten
    s = box(0, b, 0, tief, 0, SCHACHT_T)
    for i in range(n):
        x = 2.2 + i * raster
        s -= box(x, x + DUPONT[1], vorn, vorn + DUPONT[0], -1, SCHACHT_T + 1)
        # Rastnase: 0,3 mm Verengung in halber Höhe hält das Gehäuse
        s += box(x - .01, x + .3, vorn + 2, vorn + DUPONT[0] - 2, SCHACHT_T / 2 - .5, SCHACHT_T / 2 + .5)
        buchstabe = extrude(Plane.XZ * Text(STECKER[i], 4.2, font="Arial Black"), amount=-.6)
        s -= Pos(x + DUPONT[1] / 2, -.01, SCHACHT_T / 2) * buchstabe
    fl = box(-9, b + 9, 0, tief, 0, 3)                      # Flansch mit zwei M3-Löchern
    for xh in (-4.5, b + 4.5):
        fl -= Pos(xh, tief / 2, 1.5) * Cylinder(1.7, 4)
    s += fl
    kennung = extrude(Plane.XY.offset(SCHACHT_T) * Text(bein, 3.4, font="Arial Black"), amount=-.6)
    s -= Pos(b / 2, vorn + DUPONT[0] + hinten / 2, 0) * kennung
    return s, {"breite": round(b + 18, 1), "tief": round(tief, 1), "hoehe": SCHACHT_T}


def fuer_druck(teil, art):
    """Clips sind reine Profile (alles läuft entlang der Beinachse): Profil flach aufs Bett, Rohrachse senkrecht.
    Dann gibt es keinen Überhang und keine Brücke, die Rohrbohrung ist ein senkrechtes Loch.
    (Welle 2 lagen sie hochkant auf 43–63 mm², Steg und Rohrdecke in der Luft → Spaghetti.)"""
    if art == "tibia_clip":
        teil = Rot(90, 0, 0) * teil            # Beinachse y -> senkrecht
    elif art == "femur_clip":
        teil = Rot(0, 90, 0) * teil            # Holmachse x -> senkrecht
    elif art != "steckleiste":                 # Steckleiste liegt schon richtig (Rücken unten)
        raise ValueError(f"unbekannte Druckart {art!r}")
    bb = teil.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * teil


if __name__ == "__main__":
    import trimesh
    aus = Path(sys.argv[1])
    aus.mkdir(parents=True, exist_ok=True)
    info = {}
    teile = {}
    for y in (-46.0, -28.0):
        c, i = tibia_clip(y)
        teile[f"tibia_clip_{int(-y)}"] = (c, "tibia_clip")
        info[f"tibia_clip_{int(-y)}"] = i
    for x in (10.0, 50.0):
        c, i = femur_clip(x)
        teile[f"femur_clip_{int(x)}"] = (c, "femur_clip")
        info[f"femur_clip_{int(x)}"] = i
    s, i = steckleiste("L1")
    teile["steckleiste_L1"] = (s, "steckleiste")
    info["steckleiste_L1"] = i
    for n, (t, art) in teile.items():
        export_stl(fuer_druck(t, art), str(aus / f"{n}.stl"))
        info[n]["gramm"] = round(t.volume / 1000 * 1.27, 2)
    # Bezugsszenen
    for bezug, namen in (("tibia", [k for k in teile if k.startswith("tibia")]), ("femur", [k for k in teile if k.startswith("femur")])):
        sz = trimesh.Scene()
        ref = import_step(str(TIBIA if bezug == "tibia" else FEMUR))
        for n, t in [(bezug, ref)] + [(k, teile[k][0]) for k in namen]:
            p = aus / f"_{n}.stl"
            export_stl(t, str(p))
            sz.add_geometry(trimesh.load(p), node_name=n, geom_name=n)
            p.unlink()
        sz.export(aus / f"kabel_{bezug}.glb")
    (aus / "kabel.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
    print(json.dumps(info, ensure_ascii=False, indent=1))
