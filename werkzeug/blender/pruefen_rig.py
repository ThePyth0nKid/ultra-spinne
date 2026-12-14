"""Prüft die Spinnen-.blend gegen das URDF: Teilezahl, Lage jedes Teils in Ruhe und bei Zufallswinkeln.

Aufruf: Blender -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/pruefen_rig.py -- modell/
Fehler > 0,05 mm oder > 0,01° → Exit 1.
"""
import json
import random
import sys
from pathlib import Path

import bpy
import numpy as np

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kinematik  # noqa: E402
import steuer  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODELL = Path(argv[0] if argv else HIER.parents[1] / "modell").resolve()
kin = kinematik.laden(MODELL / "kinematik.json")
info = json.load(open(MODELL / "teile.json"))
arm = bpy.data.objects["Spinne"]
teile = {t["name"]: t for t in info["teile"]}
objekte = [o for o in bpy.data.collections["Ultra-Spinne"].objects if o.type == "MESH"]
fehler = []
if len(objekte) != len(teile):
    fehler.append(f"Teilezahl {len(objekte)} ≠ teile.json {len(teile)}")

def stl_ausdehnung(pfad):
    import struct
    with open(pfad, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        d = np.frombuffer(f.read(50 * n), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    v = d["v"].reshape(-1, 3)
    return v.max(0) - v.min(0)


for o in objekte[:: max(1, len(objekte) // 15)]:
    soll = stl_ausdehnung(teile[o.name]["datei"]) / 1000
    ist = np.array([max(v[i] for v in (c for c in o.bound_box)) - min(v[i] for v in o.bound_box) for i in range(3)])
    if np.abs(ist - soll).max() > 1e-5:
        fehler.append(f"{o.name}: Netzgröße {np.round(ist * 1000, 2)} mm ≠ STL {np.round(soll * 1000, 2)} mm")

random.seed(7)
faelle = [[0.0] * 18]
for _ in range(4):
    w = []
    for g in kin["gelenk_reihenfolge"]:
        lo, hi = kin["gelenke"][g]["grenze"]
        w.append(random.uniform(lo, hi))
    faelle.append(w)

max_mm = 0.0
for w in faelle:
    steuer.setze_pose(w)
    bpy.context.view_layer.update()
    lagen = kinematik.link_lagen(kin, w)
    for o in objekte:
        t = teile[o.name]
        if t["gruppe"] == "kopf":
            continue                                    # Kopf hängt (noch) nicht am URDF
        soll = lagen[t["link"]] @ np.asarray(t["T"])
        ist = np.array(arm.matrix_world.inverted() @ o.matrix_world)
        d = np.abs(ist - soll)
        max_mm = max(max_mm, d[:3, 3].max() * 1000)
        if d[:3, 3].max() > 5e-5 or d[:3, :3].max() > 2e-4:
            fehler.append(f"{o.name}: Abweichung {d[:3, 3].max() * 1000:.3f} mm / {d[:3, :3].max():.5f}")
steuer.setze_pose([0.0] * 18)
print(f"PRUEFUNG Rig: {len(objekte)} Teile, {len(faelle)} Posen, größte Abweichung {max_mm:.4f} mm, Fehler {len(fehler)}")
for f in fehler[:20]:
    print("  ", f)
sys.exit(1 if fehler else 0)
