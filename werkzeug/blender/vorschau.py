"""Vorschaubilder der Spinnen-.blend im Studio-Look des 3D-Baukastens.

Aufruf: Blender -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/vorschau.py -- \
          <ziel-ordner> [bewegung.json] [bild ...] [--look echt|igoultra] [--baustand alles|echt|geist] \
          [--explosion 0..1] [--stufe probe|hoch] [--format 9:16|16:9] [--kamera schraeg|tief|seite|oben]
Ohne Bewegung: Ruhelage (Beine gestreckt). Ergebnis: <ziel>/<name>_<bild>.png
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(Path.home() / "projects/lernvideos/3d-baukasten"))
import steuer  # noqa: E402
import studio  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
opt = {}
frei = []
i = 0
while i < len(argv):
    if argv[i].startswith("--"):
        opt[argv[i][2:]] = argv[i + 1]
        i += 2
    else:
        frei.append(argv[i])
        i += 1
ziel = Path(frei[0])
ziel.mkdir(parents=True, exist_ok=True)
bew_pfad = next((f for f in frei[1:] if f.endswith(".json")), None)
bilder = [int(f) for f in frei[1:] if f.isdigit()] or [1]

sz = bpy.context.scene
studio.qualitaet(sz, opt.get("stufe", "probe"), opt.get("format", "9:16"))
sz.render.use_motion_blur = False
sz.view_settings.look = "AgX - Medium High Contrast"
studio.welt(sz)
boden = studio.boden(8.0)
arm = steuer.spinne()
arm["explosion"] = float(opt.get("explosion", 0))
steuer.setze_baustand(opt.get("baustand", "alles"))
steuer.setze_look(opt.get("look", "echt"))
name = "ruhe"
if bew_pfad:
    bew = steuer.bewegung_laden(bew_pfad)
    steuer.bewegung_anwenden(bew)
    name = bew["name"]

cam, cziel = studio.kamera("Kamera", linse=50, blende=5.6)
sz.camera = cam
for b in bilder:
    sz.frame_set(b)
    bpy.context.view_layer.update()
    mitte = arm.matrix_world @ arm.pose.bones["koerper"].matrix.translation + Vector((0, 0.02, 0))
    studio_licht = [o for o in sz.objects if o.type == "LIGHT"]
    for o in studio_licht:
        bpy.data.objects.remove(o)
    studio.studiolicht(mitte, 0.75)
    winkel = {"schraeg": (35, 24, 0.85), "tief": (20, 6, 0.70), "seite": (90, 12, 0.85), "oben": (0, 70, 0.9)}
    az, h, ab = winkel[opt.get("kamera", "schraeg")]
    # Spinne schaut nach +y; Kamera von vorn heißt also von +y her
    cam.location = studio.kugel(mitte, ab, az + 180, h)
    cziel.location = mitte
    sz.render.filepath = str(ziel / f"{name}_{opt.get('look', 'echt')}_{opt.get('kamera', 'schraeg')}_{b:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("BILD", sz.render.filepath)
