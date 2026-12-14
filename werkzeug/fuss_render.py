"""Studio-Render des Fuß-Auswahlbogens in Blender (schwarzes PETG, goldener Riss, Stahlstange).
Aufruf: /Applications/Blender.app/Contents/MacOS/Blender -b -P werkzeug/fuss_render.py -- <ordner_mit_fuss_X.glb> <zielordner> [A B C]
Schreibt reihe.png (alle nebeneinander) und je Richtung <X>_vorn.png, <X>_hinten.png.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
quelle, ziel = Path(args[0]), Path(args[1])
kennungen = args[2:] or ["A", "B", "C"]
ziel.mkdir(parents=True, exist_ok=True)
MASSSTAB = 0.01          # mm -> Blender (1 mm = 1 cm, gute Lichtwerte)
ABSTAND = 0.42


def material(name, farbe, rau=0.4, metall=0.0, leucht=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*farbe, 1)
    b.inputs["Roughness"].default_value = rau
    b.inputs["Metallic"].default_value = metall
    if leucht:
        b.inputs["Emission Color"].default_value = (*farbe, 1)
        b.inputs["Emission Strength"].default_value = leucht
    return m


def szene_leeren():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sz = bpy.context.scene
    sz.render.engine = "BLENDER_EEVEE"
    sz.render.resolution_x, sz.render.resolution_y = 1800, 1200
    sz.render.film_transparent = False
    sz.view_settings.view_transform = "AgX"
    sz.view_settings.look = "AgX - Punchy"
    try:
        sz.eevee.use_raytracing = True
    except AttributeError:
        pass
    welt = bpy.data.worlds.new("Welt")
    sz.world = welt
    welt.use_nodes = True
    welt.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.007, 0.009, 1)
    welt.node_tree.nodes["Background"].inputs[1].default_value = 1.0


MAT = {}


def materialien():
    MAT["schwarz"] = material("PETG schwarz", (0.012, 0.013, 0.015), rau=0.42)
    MAT["sohle"] = material("Sohle", (0.025, 0.025, 0.028), rau=0.7)
    MAT["tibia"] = material("Tibia", (0.02, 0.021, 0.024), rau=0.55)
    MAT["stahl"] = material("Stahl", (0.75, 0.76, 0.78), rau=0.25, metall=1.0)
    MAT["gold"] = material("Riss", (1.0, 0.55, 0.12), rau=0.3, leucht=9.0)
    MAT["boden"] = material("Boden", (0.01, 0.011, 0.013), rau=0.28)


def fuss_laden(kenn, dx):
    vorher = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(quelle / f"fuss_{kenn}.glb"))
    neu = [o for o in bpy.data.objects if o not in vorher]
    for o in neu:
        if o.type != "MESH":
            continue
        n = o.name.split(".")[0]
        if n == "schalter":
            o.hide_render = True
            continue
        o.data.materials.clear()
        o.data.materials.append({"riss": MAT["gold"], "stange": MAT["stahl"], "tibia": MAT["tibia"],
                                 "rahmen": MAT["schwarz"]}.get(n, MAT["schwarz"]))
        for p in o.data.polygons:
            p.use_smooth = False
    wurzeln = [o for o in neu if o.parent is None]
    for o in wurzeln:
        o.scale = (MASSSTAB,) * 3
        o.location.x += dx
    bpy.context.view_layer.update()
    return [o for o in neu if o.type == "MESH" and not o.hide_render]


def grenzen(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def licht(name, art, energie, ort, ziel_punkt, farbe=(1, 1, 1), groesse=0.5):
    d = bpy.data.lights.new(name, art)
    d.energy = energie
    d.color = farbe
    if art == "AREA":
        d.size = groesse
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = ort
    o.rotation_euler = (ziel_punkt - Vector(ort)).to_track_quat("-Z", "Y").to_euler()


def kamera(mitte, abstand, azimut, hoehe, linse=70):
    c = bpy.data.cameras.new("Kamera")
    c.lens = linse
    c.clip_start, c.clip_end = 0.01, 100
    o = bpy.data.objects.new("Kamera", c)
    bpy.context.scene.collection.objects.link(o)
    a, h = math.radians(azimut), math.radians(hoehe)
    # Blender: z oben (CAD-y); Fußvorderseite (CAD +z) liegt bei Blender −y
    o.location = mitte + Vector((abstand * math.cos(h) * math.sin(a), -abstand * math.cos(h) * math.cos(a), abstand * math.sin(h)))
    o.rotation_euler = (mitte - o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def buehne(objs):
    lo, hi = grenzen(objs)
    mitte = (lo + hi) / 2
    r = (hi - lo).length
    bpy.ops.mesh.primitive_plane_add(size=r * 10, location=(mitte.x, mitte.y, lo.z))
    bpy.context.object.data.materials.append(MAT["boden"])
    licht("Haupt", "AREA", 110 * r * r, mitte + Vector((-r * .9, -r * 1.1, r * 1.2)), mitte, groesse=r * .8)
    licht("Kante", "AREA", 190 * r * r, mitte + Vector((r * 1.1, r * .9, r * .7)), mitte, farbe=(1.0, 0.72, 0.42), groesse=r * .5)
    licht("Gegen", "AREA", 70 * r * r, mitte + Vector((-r * .2, r * 1.3, r * .3)), mitte, farbe=(0.55, 0.7, 1.0), groesse=r * .6)
    return mitte, r


def rendern(datei):
    bpy.context.scene.render.filepath = str(ziel / datei)
    bpy.ops.render.render(write_still=True)
    print("Render:", ziel / datei, flush=True)


# Reihe
szene_leeren(); materialien()
alle = []
for i, k in enumerate(kennungen):
    alle += fuss_laden(k, (i - (len(kennungen) - 1) / 2) * ABSTAND)
mitte, r = buehne(alle)
kamera(mitte, r * 1.9, -28, 14, linse=55)
rendern("reihe.png")

# Einzeln
for k in kennungen:
    szene_leeren(); materialien()
    objs = fuss_laden(k, 0)
    mitte, r = buehne(objs)
    kamera(mitte, r * 2.7, -35, 12)
    rendern(f"{k}_vorn.png")
    bpy.data.objects.remove(bpy.context.scene.camera)
    kamera(mitte, r * 2.7, 140, 20)
    rendern(f"{k}_hinten.png")
