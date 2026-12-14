"""Steuerung der Ultra-Spinne in Blender: Pose setzen, Bewegung als Keyframes, Baustand, Look.

In Blender: sys.path.insert(0, "<repo>/werkzeug/blender"); import steuer
Gelenkwinkel in rad im URDF-Sinn (= radians(Servo-Grad der Firmware)), Reihenfolge arm["gelenk_reihenfolge"].
"""
import json
import math

import bpy
from mathutils import Quaternion, Vector


def spinne():
    return bpy.data.objects["Spinne"]


def setze_pose(winkel, koerper=None, arm=None):
    """winkel: Liste (18, Reihenfolge gelenk_reihenfolge) oder dict Knochenname → rad.
    koerper: (x, y, z, qw, qx, qy, qz) der Grundplatte in Weltkoordinaten (Meter) oder None."""
    arm = arm or spinne()
    if not isinstance(winkel, dict):
        winkel = dict(zip(arm["gelenk_reihenfolge"], winkel))
    for name, w in winkel.items():
        arm.pose.bones[name].rotation_euler = (0.0, w, 0.0)
    if koerper is not None:
        kb = arm.pose.bones["koerper"]
        x, y, z, qw, qx, qy, qz = koerper
        kb.location = Vector((x, y, z)) - arm.location     # Knochen liegt in Ruhe im Ursprung, ohne Drehung
        kb.rotation_quaternion = Quaternion((qw, qx, qy, qz))


def bewegung_laden(pfad):
    with open(pfad) as f:
        return json.load(f)


def bewegung_anwenden(bew, start=1, arm=None, name=None, schritt=1):
    """Bewegung (JSON aus gang_aufnehmen.py oder hand_bewegungen.py) als eigene Action mit Keyframes je Bild."""
    arm = arm or spinne()
    arm.location = (0, 0, 0)          # Bewegungen tragen die echte Körperlage
    if arm.animation_data is None:
        arm.animation_data_create()
    # Aufgezeichnete Bewegungen sind die Wahrheit: Grenz-Constraints aus (ohne Servokraft überschreitet die Physik die
    # URDF-Grenze kurz, z. B. Femur 92,8°; gekappt säße der Fuß 5–9 mm im Boden). Grenzen meldet pruefen_bewegung.py.
    for pb in arm.pose.bones:
        for c in pb.constraints:
            if c.type == "LIMIT_ROTATION":
                c.mute = True
    act = bpy.data.actions.new(name or bew.get("name", "bewegung"))
    arm.animation_data.action = act
    namen = bew["knochen"]
    for i, bild in enumerate(bew["bilder"][::schritt]):
        f = start + i * schritt
        setze_pose(dict(zip(namen, bild["w"])), bild.get("k"), arm)
        for n in namen:
            arm.pose.bones[n].keyframe_insert("rotation_euler", index=1, frame=f)
        for key, wert in bild.get("p", {}).items():      # Licht: augen_licht, riss_licht …
            arm[key] = wert
            arm.keyframe_insert(f'["{key}"]', frame=f)
        if bild.get("k") is not None:
            kb = arm.pose.bones["koerper"]
            kb.keyframe_insert("location", frame=f)
            kb.keyframe_insert("rotation_quaternion", frame=f)
    return act, start + (len(bew["bilder"]) - 1)


def setze_baustand(modus="alles"):
    """alles: jedes Teil echt · echt: nur gedruckt/gekauft sichtbar · geist: geplante Teile als Bauplan-Geist."""
    geist = bpy.data.materials["Geist"]
    for o in bpy.data.collections["Ultra-Spinne"].objects:
        if o.type != "MESH":
            continue
        if "_mat_echt" not in o:
            o["_mat_echt"] = o.material_slots[0].material.name
        geplant = o.get("status") == "geplant"
        o.hide_render = o.hide_viewport = (modus == "echt" and geplant)
        o.material_slots[0].material = geist if (modus == "geist" and geplant) else bpy.data.materials[o["_mat_echt"]]


def setze_look(look="echt", linie=1.6):
    """echt: Druck-Look · igoultra: Konturlinien (Freestyle), Riss und Augen glühen kräftiger.
    Licht/Welt der Szene setzt das Clip-Skript (studio.py bzw. dk_look2037)."""
    sz = bpy.context.scene
    arm = spinne()
    if look == "igoultra":
        sz.render.use_freestyle = True
        sz.render.line_thickness_mode = "ABSOLUTE"
        sz.render.line_thickness = linie
        vl = sz.view_layers[0]
        vl.use_freestyle = True
        ls = vl.freestyle_settings.linesets[0] if vl.freestyle_settings.linesets else vl.freestyle_settings.linesets.new("Kontur")
        ls.select_by_visibility = True
        ls.select_by_edge_types = True
        ls.select_silhouette = ls.select_border = ls.select_crease = True
        if ls.linestyle is None:
            ls.linestyle = bpy.data.linestyles.new("Kontur")
        ls.linestyle.color = (0.0, 0.0, 0.0)
        ls.linestyle.thickness = linie
        arm["riss_licht"] = max(arm["riss_licht"], 20.0)
    else:
        sz.render.use_freestyle = False


def winkel_grad(arm=None):
    arm = arm or spinne()
    return {n: round(math.degrees(arm.pose.bones[n].rotation_euler[1]), 2) for n in arm["gelenk_reihenfolge"]}
