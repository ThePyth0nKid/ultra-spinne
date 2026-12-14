"""Baut aus pose.json (werkzeug/spinne_pose.py) + Ultra-Fuß V2 + Platzhaltern ein GLB der ganzen Spinne.
Aufruf: python werkzeug/spinne_gesamt.py <pose.json> <ziel.glb> [g] [--nur-beine]
Vorne = +y (Laufrichtung in der Simulation), oben = +z, Einheit mm.
"""
import json, sys
from pathlib import Path
import numpy as np, trimesh
from build123d import export_stl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))
import ultra_fuss_v2 as fuss

pose, ziel = sys.argv[1], sys.argv[2]
NUR_BEINE = "--nur-beine" in sys.argv     # ohne Platzhalter (Rumpf kommt aus werkzeug/rumpf_glb.py)
args = [a for a in sys.argv[3:] if not a.startswith("--")]
g = float(args[0]) if args else 3.5
tmp = Path(ziel).parent

FARBE = {  # RGBA 0-255
    "petg": (24, 24, 27, 255), "servo": (40, 70, 140, 255), "fuss": (200, 40, 50, 255),
    "stange": (190, 190, 195, 255), "schalter": (240, 240, 235, 255), "jetson": (60, 140, 60, 255),
    "osmo": (55, 55, 60, 255), "linse": (20, 120, 200, 255), "akku": (200, 160, 40, 255),
}
GEDRUCKT = {"base.stl", "femur.stl", "tibia.stl", "bracket_A.stl", "bracket_B.stl",
            "top_stiffeners.stl", "bottom_stiffeners.stl", "battery_mount.stl"}


def mm_matrix(T):
    T = np.array(T, dtype=float); T[:3, 3] *= 1000.0
    return T


def faerben(m, f):
    m.visual = trimesh.visual.ColorVisuals(m, face_colors=np.tile(FARBE[f], (len(m.faces), 1)))
    return m


szene = trimesh.Scene()
fuss_teile = []
for name, teil, f in (("halter", fuss.halter(g)[0] + fuss.halter(g)[1], "petg"),
                      ("rahmen", fuss.rahmen(g)[0], "fuss"), ("stange", fuss.stange(g), "stange"),
                      ("schalter", fuss.schalter_platzhalter(g), "schalter")):
    p = tmp / f"_fuss_{name}.stl"; export_stl(teil, str(p)); fuss_teile.append((trimesh.load(p), f, name))

d = json.load(open(pose))
koerper_T = None
for i, t in enumerate(d["teile"]):
    datei = Path(t["datei"]); n = datei.name
    if n == "electronics.stl":
        continue                                   # Pi-Platzhalter der Vorlage -> ersetzt durch Jetson
    m = trimesh.load(datei)                        # STL in mm
    T = mm_matrix(t["T"])
    if n == "base.stl":
        koerper_T = T
    f = "petg" if n in GEDRUCKT else ("akku" if n == "battery.stl" else "servo")
    szene.add_geometry(faerben(m, f), node_name=f"{n}_{i}", transform=T)
    if n == "tibia.stl":
        for fm, ff, fn in fuss_teile:
            szene.add_geometry(faerben(fm.copy(), ff), node_name=f"fuss_{fn}_{i}", transform=T)

# Platzhalter im Körperrahmen (Grundplatte: z 0..14 mm, vorne = +y)
def box(gr, mitte, f, name):
    b = trimesh.creation.box(extents=gr); b.apply_translation(mitte)
    szene.add_geometry(faerben(b, f), node_name=name, transform=koerper_T)

if NUR_BEINE:
    box = lambda *a, **k: None
box((150, 95, 4), (0, 0, 27), "petg", "jetson_deck")
box((79, 100, 30), (0, -5, 29 + 15 + 8), "jetson", "jetson_platzhalter")   # 8 mm Bolzen
box((30, 22, 18), (0, 70, 38), "petg", "osmo_halter")                       # GoPro-Halter
box((70.5, 32.8, 44.2), (0, 92, 47 + 22.1), "osmo", "osmo_platzhalter")
linse = trimesh.creation.cylinder(radius=11, height=4); linse.apply_transform(
    trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); linse.apply_translation((-15, 92 + 16.4 + 1.5, 47 + 26))
if not NUR_BEINE:
    szene.add_geometry(faerben(linse, "linse"), node_name="osmo_linse", transform=koerper_T)

# Boden auf z=0 legen (tiefster Punkt = Füße)
zmin = szene.bounds[0][2]
szene.apply_transform(trimesh.transformations.translation_matrix((0, 0, -zmin)))
szene.export(ziel)
b = szene.bounds
print(f"GLB: {ziel} | Größe {b[1][0]-b[0][0]:.0f} x {b[1][1]-b[0][1]:.0f} x {b[1][2]-b[0][2]:.0f} mm | "
      f"Teile {len(szene.geometry)} | Körper-Unterkante über Boden {koerper_T[2,3]-zmin:.0f} mm")
