"""Teilekacheln für die Bauanleitung: jedes Druckteil einzeln im Studio-Look, optional mit schwebenden
Einschmelzmuttern über ihren Löchern (wie in der Vorlage-Animation „heat_set_inserts“).

Aufruf: Blender -b --factory-startup --python-exit-code 1 -P werkzeug/blender/teile_bilder.py -- <liste.json> <ziel-ordner> [probe]
liste.json: [{"name": "femur", "stl": "/pfad.stl", "farbe": "#1b1c1f", "drehung": [rx, ry, rz] (Grad),
              "muttern": [[x, y, z, ax, ay, az], …] (STL-mm: Lochmündung + Richtung, in die die Mutter wandert),
              "kamera": [azimut, hoehe] (Grad, optional)}]
Ergebnis: <ziel>/<name>.png (1200 × 900).
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path.home() / "projects/lernvideos/3d-baukasten"))
import studio  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
liste = json.loads(Path(args[0]).read_text(encoding="utf-8"))
ziel = Path(args[1])
ziel.mkdir(parents=True, exist_ok=True)
probe = len(args) > 2 and args[2] == "probe"
MM = 0.001


def farbe(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


for eintrag in liste:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sz = bpy.context.scene
    studio.qualitaet(sz, "probe" if probe else "hoch", "16:9")
    sz.render.resolution_x, sz.render.resolution_y = 1200, 900
    sz.view_settings.look = "AgX - Medium High Contrast"
    studio.welt(sz, farbe=(0.16, 0.17, 0.19), staerke=1.0)
    bpy.ops.wm.stl_import(filepath=eintrag["stl"])
    teil = bpy.context.selected_objects[0]
    teil.scale = (MM, MM, MM)
    dreh = Euler([math.radians(w) for w in eintrag.get("drehung", [0, 0, 0])])
    teil.rotation_euler = dreh
    bpy.context.view_layer.update()
    mat = studio.pbr("petg", farbe(eintrag.get("farbe", "#1b1c1f")) , rauheit=0.55)
    studio.zuweisen(teil, mat)
    gold = studio.metall("messing", (0.85, 0.62, 0.25), rauheit=0.3)
    dm = dreh.to_matrix()
    for x, y, z, ax, ay, az in eintrag.get("muttern", []):
        mund = dm @ (Vector((x, y, z)) * MM)
        richtung = (dm @ Vector((ax, ay, az))).normalized()
        ort = mund - richtung * 0.009                          # 9 mm vor dem Loch, schwebt Richtung Loch
        rot = richtung.to_track_quat("Z", "Y").to_euler()
        studio.rohrstueck("mutter", 0.0023, 0.0013, 0.0057, tuple(ort), gold, drehung=tuple(rot))
    # Boden unter das Teil, Kamera auf die Hülle
    pts = [o.matrix_world @ Vector(c) for o in sz.objects if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mitte = (lo + hi) / 2
    groesse = (hi - lo).length
    b = studio.boden(4.0, z=lo.z - 0.0005, farbe=(0.20, 0.21, 0.23), rauheit=0.6)
    studio.studiolicht(mitte, max(0.35, groesse * 2.2))
    cam, cziel = studio.kamera("Kamera", linse=50, blende=11.0)
    sz.camera = cam
    az, h = eintrag.get("kamera", [35, 30])
    cam.location = studio.kugel(mitte, groesse * 1.9, az + 180, h)
    cziel.location = mitte
    sz.render.filepath = str(ziel / f"{eintrag['name']}.png")
    bpy.ops.render.render(write_still=True)
    print("BILD", sz.render.filepath, flush=True)
