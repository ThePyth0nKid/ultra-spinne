"""GLB des Rumpfs in der Weltlage der Gesamtansicht (Boden z=0), Geometrie eingebacken, Knoten = Teilname.
Aufruf: python werkzeug/rumpf_glb.py <pose.json> <ziel.glb> [koerper_ueber_boden_mm]
"""
import sys, json
from pathlib import Path
import numpy as np, trimesh
from build123d import export_stl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))
import ultra_rumpf as r

pose = json.load(open(sys.argv[1])); ziel = Path(sys.argv[2])
ueber = float(sys.argv[3]) if len(sys.argv) > 3 else 111.0
basis = next(t for t in pose["teile"] if t["datei"].endswith("base.stl"))
T = np.array(basis["T"], float); T[:3, 3] *= 1000.0; T[2, 3] = ueber

FARBE = {"deck": (30, 30, 34), "huelsen": (30, 30, 34), "kinn": (34, 34, 38), "kopfhaube": (22, 22, 26),
         "vorderkoerper": (22, 22, 26), "hinterleib": (22, 22, 26), "bauchplatte": (40, 40, 44),
         "riss_vk": (255, 176, 32), "riss_hl": (255, 176, 32), "jetson": (60, 140, 60), "servo2040": (30, 90, 160),
         "osmo": (55, 55, 60), "linse": (20, 120, 200)}
jx, jy = r.JETSON_MITTE
teile = dict(r.teile_im_koerper()); teile.update(r.riss_licht())
teile["jetson"] = r.box(jx - 39.5, jx + 39.5, jy - 50, jy + 50, r.DECK_O + r.JETSON_BOLZEN_H, r.DECK_O + r.JETSON_BOLZEN_H + r.JETSON_H)
teile["servo2040"] = r.box(-21, 21, r.SERVO2040_MITTE[1] - 31, r.SERVO2040_MITTE[1] + 31, r.DECK_U - 12, r.DECK_U - 1)
teile["osmo"] = r.osmo_huelle(12.0)
y_a, z_a = r.GP_ACHSE
from build123d import Pos, Rot, Cylinder
linse = Pos(-15, y_a + r.OSMO_GR[1] / 2 + 1.5, z_a + r.OSMO_UEBER_ACHSE + 26) * Rot(90, 0, 0) * Cylinder(11, 3)
teile["linse"] = Pos(0, y_a, z_a) * Rot(-12, 0, 0) * Pos(0, -y_a, -z_a) * linse
szene = trimesh.Scene()
for n, t in teile.items():
    p = ziel.parent / f"_g_{n}.stl"; export_stl(t, str(p)); m = trimesh.load(p); m.apply_transform(T)
    m.visual = trimesh.visual.ColorVisuals(m, face_colors=np.tile((*FARBE[n], 255), (len(m.faces), 1)))
    szene.add_geometry(m, node_name=n, geom_name=n)
szene.export(ziel); print(f"{len(teile)} Teile -> {ziel}")
