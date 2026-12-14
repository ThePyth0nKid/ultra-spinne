"""Bauschritte der Ultra-Spinne als Lego-Anleitung: je Schritt nur die bis dahin verbauten Teile, die neuen orange.

Aufruf: Blender -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/bauschritte.py -- \
          <schritte.json> <ziel-ordner> [probe]
schritte.json: [{"id": "b1", "zeigen": ["muster*", …], "neu": ["muster*", …], "fokus": ["muster*", …],
                 "verstecken": ["muster*", …] (nur in diesem Schritt ausblenden; „neu“ bleibt sichtbar),
                 "kamera": [azimut, hoehe, abstand_faktor]}]  (Muster per fnmatch auf den Objektnamen; "zeigen" wirkt
                 kumulativ: jeder Schritt zeigt alles aus den Schritten davor plus seine eigenen Teile)
Die .blend wird NICHT gespeichert. Ruhelage (Beine gestreckt) wie im Zwilling.
"""
import fnmatch
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(Path.home() / "projects/lernvideos/3d-baukasten"))
import steuer  # noqa: E402
import studio  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
schritte = json.loads(Path(args[0]).read_text(encoding="utf-8"))
ziel = Path(args[1])
ziel.mkdir(parents=True, exist_ok=True)
probe = len(args) > 2 and args[2] == "probe"

sz = bpy.context.scene
studio.qualitaet(sz, "probe" if probe else "hoch", "16:9")
sz.render.resolution_x, sz.render.resolution_y = 1600, 900
sz.render.use_motion_blur = False
sz.view_settings.look = "AgX - Medium High Contrast"
studio.welt(sz, farbe=(0.16, 0.17, 0.19), staerke=1.0)
arm = steuer.spinne()
arm["explosion"] = 0.0
steuer.setze_baustand("alles")
steuer.setze_look("echt")
teile = [o for o in bpy.data.collections["Ultra-Spinne"].objects if o.type == "MESH"]
echt = {o.name: o.material_slots[0].material for o in teile}
neu_mat = studio.pbr("Neu", (1.0, 0.33, 0.04), rauheit=0.45)
pts0 = [o.matrix_world @ Vector(c) for o in teile for c in o.bound_box]
boden_z = min(p.z for p in pts0)
studio.boden(8.0, z=boden_z - 0.0005, farbe=(0.20, 0.21, 0.23), rauheit=0.6)
cam, cziel = studio.kamera("Kamera", linse=50, blende=11.0)
sz.camera = cam


def passt(o, muster):
    return any(fnmatch.fnmatch(o.name, m) for m in muster)


bisher = []
for s in schritte:
    bisher += s["zeigen"]
    for o in teile:
        sichtbar = (passt(o, bisher) and not passt(o, s.get("verstecken", []))) or passt(o, s.get("neu", []))
        o.hide_render = o.hide_viewport = not sichtbar
        o.material_slots[0].material = neu_mat if passt(o, s.get("neu", [])) else echt[o.name]
    bpy.context.view_layer.update()
    fokus = [o for o in teile if passt(o, s.get("fokus", s["zeigen"])) and not o.hide_render]
    pts = [o.matrix_world @ Vector(c) for o in fokus for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mitte = (lo + hi) / 2
    groesse = max((hi - lo).length, 0.06)
    for o in [o for o in sz.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    studio.studiolicht(mitte, max(0.4, groesse * 2.0))
    az, h, f = s.get("kamera", [35, 30, 1.7])
    cam.location = studio.kugel(mitte, groesse * f, az + 180, h)
    cziel.location = mitte
    sz.render.filepath = str(ziel / f"{s['id']}.png")
    bpy.ops.render.render(write_still=True)
    print("BILD", sz.render.filepath, flush=True)
