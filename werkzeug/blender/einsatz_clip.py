"""Clips „Gewindeeinsätze fliegen in ihre Löcher“ für die Montage-Shorts (14.12.2026).

Aufruf: Blender -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/einsatz_clip.py -- <plan.json> <ziel> [probe]
plan.json: [{"name": "femur", "teil": "leg_1_femur__femur", "loecher": "teile/ruthex/femur_ruthex.json",
             "auswahl": [0,1,…] (Standard alle), "dauer": 4.0, "schief": false, "ring": [Index…],
             "kamera": [azimut, hoehe, abstand_faktor], "fokus": "loecher"|"teil", "drehen": 20}]
Je Einstellung: nur das Teil sichtbar (Look echt), Einsätze ruthex Ø 4,6 × 5,7 aus Messing fallen gestaffelt aus 20 mm
entlang der Lochachse und sitzen am Ende bündig. „schief“: der erste Einsatz kippt beim Einsinken um 14° (Gag „nicht drücken“).
„ring“: rote Ringe um diese Löcher (z. B. die zwei mit 0,45 mm Restwand). Kamera fährt um „drehen“ Grad.
Ausgabe: <ziel>/<name>/b_####.png (1080 × 1920, 30 fps) und <ziel>/<name>.mp4.
Lochkoordinaten: Lochliste von cad/vorlage_ruthex.py (STEP-mm = STL-mm des Teils im Zwilling).
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(Path.home() / "projects/lernvideos/3d-baukasten"))
import steuer  # noqa: E402
import studio  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
plan = json.loads(Path(args[0]).read_text(encoding="utf-8"))
ziel = Path(args[1]); ziel.mkdir(parents=True, exist_ok=True)
probe = "probe" in args
FPS, MM = 30, 0.001
R_AUSSEN, R_INNEN, LAENGE = 2.3, 1.5, 5.7          # ruthex GE-M3X5.7

sz = bpy.context.scene
studio.qualitaet(sz, "probe" if probe else "hoch", "9:16")
sz.render.fps = FPS
sz.render.use_stamp = False
sz.view_settings.look = "AgX - Medium High Contrast"
studio.welt(sz, farbe=(0.16, 0.17, 0.19), staerke=1.0)
arm = steuer.spinne(); arm["explosion"] = 0.0
steuer.setze_baustand("alles"); steuer.setze_look("echt")
bpy.context.view_layer.update()
teile = [o for o in bpy.data.collections["Ultra-Spinne"].objects if o.type == "MESH"]
messing = studio.metall("Messing", (0.86, 0.62, 0.27), rauheit=0.28)
rot = studio.leuchten("Ring rot", (1.0, 0.12, 0.08), staerke=4.0)
cam, cziel = studio.kamera("Kamera", linse=60, blende=5.6)
sz.camera = cam


def lokal_mm(o):
    """Sind die Mesh-Koordinaten des Teils in mm (STL) oder m?"""
    ext = max(max(c[i] for c in o.bound_box) - min(c[i] for c in o.bound_box) for i in range(3))
    return 1.0 if ext > 1.0 else MM


def loecher_welt(o, liste):
    """[(mund, raus, mitte)] in Weltkoordinaten; Mündung = Lochende näher am Rand des Teils entlang der Achse."""
    f = lokal_mm(o)
    lo = [min(c[i] for c in o.bound_box) / f for i in range(3)]
    hi = [max(c[i] for c in o.bound_box) / f for i in range(3)]
    M = o.matrix_world
    aus = []
    for l in liste:
        m, a, t = Vector(l["mitte"]), Vector(l["achse"]).normalized(), l["tiefe_mm"]
        e1, e2 = m + a * (t / 2), m - a * (t / 2)
        def rand(p):                                  # Abstand zum Hüllquader entlang der Achse
            return min(min(abs(p[i] - lo[i]), abs(hi[i] - p[i])) for i in range(3) if abs(a[i]) > 0.5)
        mund_l, raus_l = (e1, a) if rand(e1) < rand(e2) else (e2, -a)
        mund = M @ (mund_l * f)
        raus = (M.to_3x3() @ raus_l).normalized()
        aus.append((mund, raus))
    return aus


def einsatz(mund, raus, name):
    rot_q = raus.to_track_quat("Z", "Y").to_euler()
    ob = studio.rohrstueck(name, R_AUSSEN * MM, R_INNEN * MM, LAENGE * MM, tuple(mund), messing, segmente=32,
                           drehung=tuple(rot_q), fase=0.25 * MM)
    return ob


GROESSE = [0.03]                                   # Mindestgröße des Bildausschnitts (je Einstellung)


def kamera_auf(punkte, az, h, f):
    lo = Vector((min(p.x for p in punkte), min(p.y for p in punkte), min(p.z for p in punkte)))
    hi = Vector((max(p.x for p in punkte), max(p.y for p in punkte), max(p.z for p in punkte)))
    mitte, groesse = (lo + hi) / 2, max((hi - lo).length, GROESSE[0])
    for o in [o for o in sz.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    studio.studiolicht(mitte, max(0.3, groesse * 2.0))
    cziel.location = mitte
    return mitte, groesse * f


for e in plan:
    for o in teile:
        o.hide_render = o.hide_viewport = o.name != e["teil"]
    teil = bpy.data.objects[e["teil"]]
    liste = json.loads((REPO / e["loecher"]).read_text())["loecher"]
    auswahl = e.get("auswahl") or list(range(len(liste)))
    lw = loecher_welt(teil, [liste[i] for i in auswahl])
    n_bild = int(round(e["dauer"] * FPS))
    neu = []
    stab = max(1, int(0.55 * n_bild / max(1, len(lw))))    # Staffelung: alle in der ersten gut halben Zeit
    for k, (mund, raus) in enumerate(lw):
        ob = einsatz(mund, raus, f"Einsatz_{e['name']}_{k}")
        ende = mund - raus * (LAENGE * MM / 2)               # bündig eingesunken
        start = mund + raus * (20 * MM)
        t0 = 1 + k * stab; t1 = t0 + int(0.5 * FPS); t2 = t1 + int(0.35 * FPS)
        ob.location = start; ob.keyframe_insert("location", frame=1); ob.keyframe_insert("location", frame=t0)
        ob.location = mund + raus * (LAENGE * MM / 2 + 0.3 * MM); ob.keyframe_insert("location", frame=t1)   # aufsetzen
        ob.location = ende; ob.keyframe_insert("location", frame=t2)                                          # einsinken
        if e.get("schief") and k == 0:
            r0 = ob.rotation_euler.copy(); ob.keyframe_insert("rotation_euler", frame=t1)
            ob.rotation_euler = Euler((r0.x + math.radians(14), r0.y, r0.z)); ob.keyframe_insert("rotation_euler", frame=t2)
            ob.location = ende + Vector((0.6 * MM, 0, 0)); ob.keyframe_insert("location", frame=t2)
        neu.append(ob)
    for i in e.get("ring", []):
        mund, raus = loecher_welt(teil, [liste[i]])[0]
        r = studio.torus(f"Ring_{e['name']}_{i}", 4.2 * MM, 0.45 * MM, tuple(mund + raus * 0.6 * MM), rot,
                         drehung=tuple(raus.to_track_quat("Z", "Y").to_euler()))
        neu.append(r)
    bpy.context.view_layer.update()
    if e.get("fokus") == "teil":
        pts = [teil.matrix_world @ Vector(c) for c in teil.bound_box]
    else:
        pts = [m for m, _ in lw] + [m + r * 0.02 for m, r in lw]
    GROESSE[0] = e.get("min_mm", 30) * MM
    mitte, abstand = kamera_auf(pts, *e.get("kamera", [35, 45, 1.6])[:2], e.get("kamera", [35, 45, 1.6])[2])
    az, h = e.get("kamera", [35, 45, 1.6])[:2]
    for b, d in ((1, 0.0), (n_bild, e.get("drehen", 15))):
        cam.location = studio.kugel(mitte, abstand, az + 180 + d, h); cam.keyframe_insert("location", frame=b)
    for fc in (studio.fcurves(cam.animation_data.action) if cam.animation_data else []):   # Blender 5: geschichtete Actions
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    ordner = ziel / e["name"]
    for alt in ordner.glob("b_*.png"):
        alt.unlink()
    studio.render_folge(sz, cam, ordner, 1, n_bild, sig=json.dumps(e, sort_keys=True))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(ordner / "b_%04d.png"),
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(ziel / f"{e['name']}.mp4")], check=True)
    print("CLIP", e["name"], n_bild, "Bilder", flush=True)
    for ob in neu:
        bpy.data.objects.remove(ob)
    if cam.animation_data:
        cam.animation_data_clear()
print("FERTIG", flush=True)
