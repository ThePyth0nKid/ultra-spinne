"""Bilder und 3D je Bauschritt aus dem 3D-Zwilling (Bauanleitung, 13.12.2026).

Aufruf: Blender -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/bauanleitung_render.py -- \
          docs/bauanleitung [probe] [nur=B2,C3]
Liest docs/bauanleitung/anleitung.json (Schritte mit "render") und schrauben.json. Je Schritt:
  bilder/schritte/<id>.jpg  Übersicht: bisher verbaute Teile echt, neue orange, Schrauben des Schritts schweben 14 mm
                            vor ihren Löchern (Lego-Stil)
  bilder/nah/<id>_1.jpg     Nahaufnahme der neuen Teile
  3d/<id>.glb               sichtbare Teile + Schrauben, Animation „Zusammenbau“: neue Teile und Schrauben fahren ein
Die .blend wird nicht gespeichert. Ruhelage = Gelenke 0 (wie werkzeug/bauanleitung/schrauben.py).
"""
import fnmatch
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(Path.home() / "projects/lernvideos/3d-baukasten"))
import steuer  # noqa: E402
sys.path.insert(0, str(HIER.parent / "bauanleitung"))
import glb_versatz  # noqa: E402
import studio  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
basis = Path(args[0])
probe = "probe" in args
nur = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("nur=")), None)
anl = json.loads((basis / "anleitung.json").read_text(encoding="utf-8"))
schr = json.loads((basis / "schrauben.json").read_text(encoding="utf-8"))["verbindungen"]
for o in ("bilder/schritte", "bilder/nah", "3d"):
    (basis / o).mkdir(parents=True, exist_ok=True)
MM = 0.001
ANIM = 30                                       # Bilder je Zusammenbau (1 s bei 30 fps)

sz = bpy.context.scene
studio.qualitaet(sz, "probe" if probe else "hoch", "16:9")
sz.render.resolution_x, sz.render.resolution_y = 1600, 900
sz.render.use_motion_blur = False
sz.render.image_settings.file_format = "JPEG"
sz.render.image_settings.quality = 86
sz.render.use_stamp = False                    # keine Metadaten (Pfad der .blend) ins Bild – Repo ist öffentlich
for _k in ("date", "time", "render_time", "frame", "frame_range", "memory", "hostname", "camera", "lens", "scene", "marker", "filename", "sequencer_strip", "note"):
    if hasattr(sz.render, "use_stamp_" + _k):
        setattr(sz.render, "use_stamp_" + _k, False)
sz.view_settings.look = "AgX - Medium High Contrast"
studio.welt(sz, farbe=(0.16, 0.17, 0.19), staerke=1.0)
arm = steuer.spinne()
arm["explosion"] = 0.0
steuer.setze_baustand("alles")
steuer.setze_look("echt")
bpy.context.view_layer.update()
teile = [o for o in bpy.data.collections["Ultra-Spinne"].objects if o.type == "MESH"]
echt = {o.name: o.material_slots[0].material for o in teile}
neu_mat = studio.pbr("Neu", (1.0, 0.33, 0.04), rauheit=0.45)
stahl = studio.metall("Schraube", (0.72, 0.73, 0.75), rauheit=0.3)
pts0 = [o.matrix_world @ Vector(c) for o in teile for c in o.bound_box]
boden = studio.boden(8.0, z=min(p.z for p in pts0) - 0.0005, farbe=(0.20, 0.21, 0.23), rauheit=0.6)
cam, cziel = studio.kamera("Kamera", linse=50, blende=11.0)
sz.camera = cam
# Schraubenlagen sind im Grundplatten-Rahmen gerechnet (Grundplatte = Einheitsmatrix) → in die Welt der Szene
base = next(o for o in teile if o.name.startswith("base__"))
M_base = base.matrix_world.copy()


def passt(o, muster):
    return any(fnmatch.fnmatch(o.name, m) for m in muster)


def schrauben_fuer(schritt):
    """Zylinderkopf-/Senkschrauben des Schritts als Objekte; Rückgabe [(obj, raus-Vektor Welt)]."""
    erg = []
    for v in schr:
        # Muster "mutter_in" oder "mutter_in>kette" ("x>" = ohne Kette, z. B. reine Servolaschen)
        def trifft(m):
            mu, _, ke = m.partition(">")
            ke, _, ohne = ke.partition("!")
            if not fnmatch.fnmatch(v["mutter_in"], mu):
                return False
            if ohne and any(fnmatch.fnmatch(k, ohne) for k in v["kette"]):
                return False
            if ">" not in m:
                return True
            return (not v["kette"]) if ke == "" else any(fnmatch.fnmatch(k, ke) for k in v["kette"])
        if not any(trifft(m) for m in schritt.get("schrauben", [])):
            continue
        if not v["laenge_mm"]:                     # Länge unbekannt → keine erfundene Schraube zeichnen
            print("OHNE LÄNGE", schritt["id"], v["mutter_in"], flush=True)
            continue
        L = v["laenge_mm"]
        senk = v["kopf"].startswith("Senk")
        for e in v["einzeln"]:
            raus = (M_base.to_3x3() @ Vector(e["raus"])).normalized()
            mund = M_base @ (Vector(e["ort"]) * MM)
            kopf = mund + raus * ((e["klemm_mm"] or 2.6) * MM)
            schaft_mitte = kopf - raus * (L * MM / 2)
            rot = raus.to_track_quat("Z", "Y").to_euler()
            s = studio.zyl("schraube", 0.0015, L * MM, tuple(schaft_mitte), stahl, segmente=16, drehung=tuple(rot))
            k_h = 0.0017 if senk else 0.003
            k = studio.zyl("kopf", 0.0028, k_h, tuple(kopf + raus * (k_h / 2 - (0.0017 if senk else 0))), stahl,
                           segmente=24, drehung=tuple(rot))
            for ob in (s, k):
                erg.append((ob, raus))
    return erg


def kamera_auf(objs, az, h, f):
    bpy.context.view_layer.update()              # neue/verschobene Schrauben: matrix_world sonst veraltet
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mitte, groesse = (lo + hi) / 2, max((hi - lo).length, 0.05)
    boden.hide_render = h < 0                    # Blick von unten: Boden ausblenden
    for o in [o for o in sz.objects if o.type == "LIGHT"]:
        daten = o.data
        bpy.data.objects.remove(o)
        if daten.users == 0:
            bpy.data.lights.remove(daten)
    studio.studiolicht(mitte, max(0.4, groesse * 2.0))
    cam.location = studio.kugel(mitte, groesse * f * 0.95, az + 180, h)
    cziel.location = mitte
    return mitte


def rendern(ziel):
    sz.render.filepath = str(ziel)
    bpy.ops.render.render(write_still=True)
    print("BILD", ziel, flush=True)


def glb_export(sichtbar, neu, schrauben, ziel, mitte_alt):
    """Eigene Szene mit Kopien (ohne Eltern), neue Teile fahren aus 60 mm ein, Schrauben aus 14 mm."""
    sc = bpy.data.scenes.new("Zusammenbau")
    sc.render.fps = 30
    sc.frame_start, sc.frame_end = 0, ANIM + 1
    kopien = []
    for o in sichtbar:
        c = o.copy()
        c.parent = None
        c.matrix_world = o.matrix_world.copy()
        c.animation_data_clear()
        c.material_slots[0].link = "OBJECT"
        c.material_slots[0].material = neu_mat if o in neu else echt.get(o.name, o.material_slots[0].material)
        if o.name.split("__")[-1].startswith("MG996R"):
            d = c.modifiers.new("vereinfacht", "DECIMATE"); d.ratio = 0.15
        sc.collection.objects.link(c)
        if o in neu:
            weg = (o.matrix_world.translation - mitte_alt)
            weg = (weg.normalized() if weg.length > 1e-6 else Vector((0, 0, 1))) * 0.06
            kopien.append((c, weg))
    for ob, raus in schrauben:
        c = ob.copy(); c.matrix_world = ob.matrix_world.copy()
        sc.collection.objects.link(c)
        kopien.append((c, raus * 0.014))
    # Eine Action „Zusammenbau“ mit einem Slot je Objekt, als NLA-Streifen (Blender 5, Falle 21/22 im Skill
    # foto-zu-modell): der glTF-Export mit mode ACTIONS macht daraus genau EINE benannte Animation.
    # Absolute Schlüssel (weg → Platz). Die Ruhelage im GLB setzt danach glb_versatz.ruhe_auf_ende() auf den letzten
    # Schlüssel: ohne aktive Action schreibt der Export sonst 0 als Ruhelage (13.12.: Teile standen im Nullpunkt).
    act = bpy.data.actions.new("Zusammenbau")
    for c, weg in kopien:
        ziel_ort = c.location.copy()
        ad = c.animation_data_create()
        ad.action = act
        c.location = ziel_ort + weg
        c.keyframe_insert("location", frame=1)
        c.location = ziel_ort
        c.keyframe_insert("location", frame=1 + ANIM)
    for c, _ in kopien:
        ad = c.animation_data
        spur = ad.nla_tracks.new()
        spur.name = "Zusammenbau"
        streifen = spur.strips.new("Zusammenbau", 1, act)
        streifen.extrapolation = "NOTHING"      # vor dem Streifen: fertig montiert (Ruhezustand im GLB)
        ad.action = None
    sc.frame_set(0)
    if ziel.exists():
        ziel.unlink()                              # nie ein altes GLB stehen lassen
    with bpy.context.temp_override(scene=sc):
        ergebnis = bpy.ops.export_scene.gltf(filepath=str(ziel), export_format="GLB", use_active_scene=True,
                                  export_apply=True, export_animations=True, export_animation_mode="ACTIONS",
                                  export_yup=True, export_materials="EXPORT")
    if "FINISHED" not in ergebnis or not ziel.exists() or ziel.stat().st_size < 1000:
        raise RuntimeError(f"GLB-Export gescheitert: {ziel} ({ergebnis})")
    glb_versatz.ruhe_auf_ende(ziel)
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o)               # Kopien teilen ihre Netze mit dem Original – Netze bleiben
    bpy.data.scenes.remove(sc)
    bpy.data.actions.remove(act)
    print("GLB", ziel, flush=True)


bisher = []
mitte_alt = Vector((0, 0, 0))
for ab in anl["abschnitte"]:
    for s in ab["schritte"]:
        r = s.get("render")
        if r is None:
            continue
        bisher += r["zeigen"]
        if nur and s["id"] not in nur:
            continue
        for o in teile:
            sichtbar = (passt(o, bisher) and not passt(o, r.get("verstecken", []))) or passt(o, r.get("neu", []))
            o.hide_render = o.hide_viewport = not sichtbar
            o.material_slots[0].material = neu_mat if passt(o, r.get("neu", [])) else echt[o.name]
        bpy.context.view_layer.update()
        sichtbar = [o for o in teile if not o.hide_render]
        neu = [o for o in sichtbar if passt(o, r.get("neu", []))]
        alt = [o for o in sichtbar if o not in neu]
        if alt:
            pts = [o.matrix_world.translation for o in alt]
            mitte_alt = sum(pts, Vector()) / len(pts)
        sch = schrauben_fuer(s)
        for ob, raus in sch:                     # im Bild schweben die Schrauben 14 mm vor ihren Löchern
            ob.location = ob.location + raus * 0.014
        fokus = [o for o in sichtbar if passt(o, r.get("fokus", r["zeigen"]))] or sichtbar
        az, h, f = r.get("kamera", [35, 30, 1.7])
        kamera_auf(fokus + [ob for ob, _ in sch], az, h, f)
        rendern(basis / f"bilder/schritte/{s['id']}.jpg")
        if neu:
            kamera_auf(neu + [ob for ob, _ in sch], az, max(h, 20) if h >= 0 else h, f * 0.75)
            rendern(basis / f"bilder/nah/{s['id']}_1.jpg")
        for ob, raus in sch:                     # zurück an den Platz für das GLB
            ob.location = ob.location - raus * 0.014
        bpy.context.view_layer.update()          # sonst liest glb_export die schwebende matrix_world (Review 13.12.)
        glb_export(sichtbar, neu, sch, basis / f"3d/{s['id']}.glb", mitte_alt)
        for ob, _ in sch:
            daten = ob.data
            bpy.data.objects.remove(ob)
            if daten.users == 0:
                bpy.data.meshes.remove(daten)
print("FERTIG", flush=True)
