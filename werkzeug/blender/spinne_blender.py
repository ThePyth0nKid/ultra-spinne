"""Baut die Ultra-Spinne als animierbares Blender-Modell aus modell/teile.json + modell/kinematik.json.

Aufruf (headless):
  /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 \
      -P werkzeug/blender/spinne_blender.py -- modell/ modell/ultra_spinne.blend

Aufbau:
- Armatur „Spinne“: Knochen `koerper` (frei), je Bein `B<n>_coxa|femur|tibia` und `kopf_schwenk` → `kopf_neigen`.
  Jeder Gelenk-Knochen zeigt entlang seiner URDF-Achse; gedreht wird NUR um die lokale Y-Achse (Winkel = URDF-Winkel
  in rad, Vorzeichen wie in der Firmware/Simulation). Die anderen Achsen sind gesperrt, Grenzen aus dem URDF.
- Alle Teile hängen starr an ihrem Knochen (kein Gewichtsmalen, nichts verbiegt sich – wie beim echten Roboter).
- Eigenschaften am Armatur-Objekt: explosion (0…1), riss_licht, augen_licht, augen_farbe, stand (Git + Datum).
- Jedes Teil trägt rolle, status (gedruckt|gekauft|geplant), gruppe; steuer.py schaltet Look und Baustand.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kinematik  # noqa: E402
import materialien  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODELL = Path(argv[0] if argv else HIER.parents[1] / "modell").resolve()
ZIEL = Path(argv[1]).resolve() if len(argv) > 1 else MODELL / "ultra_spinne.blend"

GELENK_KURZ = {"coxa": "coxa", "femur": "femur", "tibia": "tibia"}
KNOCHEN_LAENGE = 0.022


def knochen_name(gelenk):
    # leg_3_femur -> B3_femur
    _, bein, art = gelenk.split("_")
    return f"B{bein}_{art}"


def m4(a):
    return Matrix([list(r) for r in np.asarray(a)])


def main():
    kin = kinematik.laden(MODELL / "kinematik.json")
    info = json.load(open(MODELL / "teile.json"))
    stand_md = HIER.parents[1] / "docs" / "stand.md"
    stand_datum = ""
    if stand_md.exists():
        import datetime
        stand_datum = datetime.date.fromtimestamp(stand_md.stat().st_mtime).isoformat()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sz = bpy.context.scene
    sz.name = "Ultra-Spinne"
    sz.render.fps = 30
    sz.unit_settings.system = "METRIC"
    sz.unit_settings.length_unit = "MILLIMETERS"
    sz.view_settings.view_transform = "AgX"

    coll = bpy.data.collections.new("Ultra-Spinne")
    sz.collection.children.link(coll)

    lagen = kinematik.link_lagen(kin)                    # Ruhelage: alle Winkel 0, Körper im Ursprung
    gelenk_von_kind = {g["kind"]: g for g in kin["gelenke"].values()}

    # ---------------- Armatur
    arm_data = bpy.data.armatures.new("Spinne_Rig")
    arm_data.display_type = "STICK"
    arm = bpy.data.objects.new("Spinne", arm_data)
    coll.objects.link(arm)
    arm.show_in_front = True
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    k = eb.new("koerper")
    k.head, k.tail = (0, 0, 0), (0, 0.06, 0)
    grenzen = {}
    for gname in kin["gelenk_reihenfolge"]:
        g = kin["gelenke"][gname]
        J = lagen[g["eltern"]] @ np.asarray(g["T"])
        achse = J[:3, :3] @ np.asarray(g["achse"], float)
        achse /= np.linalg.norm(achse)
        b = eb.new(knochen_name(gname))
        b.head = Vector(J[:3, 3])
        b.tail = Vector(J[:3, 3] + achse * KNOCHEN_LAENGE)
        quer = J[:3, 0] - np.dot(J[:3, 0], achse) * achse
        if np.linalg.norm(quer) < 1e-6:
            quer = J[:3, 1] - np.dot(J[:3, 1], achse) * achse
        b.align_roll(Vector(quer))
        grenzen[b.name] = g["grenze"]
    # Eltern-Knochen: nächstes Drehgelenk oberhalb, sonst koerper
    for gname in kin["gelenk_reihenfolge"]:
        g = kin["gelenke"][gname]
        eb[knochen_name(gname)].parent = eb[knochen_fuer_link(g["eltern"], gelenk_von_kind)]
    # Kopf: Schwenken (Hochachse) und Neigen (Querachse) um die GoPro-Achse; bis der Schwenk-Neige-Kopf
    # konstruiert ist, bewegt sich die heutige Kopfgruppe (Kinn, Haube, Osmo) daran.
    kopf_mm = next((t["kopf_achse_mm"] for t in info["teile"] if t.get("kopf_achse_mm")), [0, 92, 30])
    kopf = Vector(kopf_mm) * 0.001
    ks = eb.new("kopf_schwenk")
    ks.head, ks.tail = kopf, kopf + Vector((0, 0, KNOCHEN_LAENGE))
    ks.parent = eb["koerper"]
    ks.align_roll(Vector((1, 0, 0)))
    kn = eb.new("kopf_neigen")
    kn.head, kn.tail = kopf, kopf + Vector((KNOCHEN_LAENGE, 0, 0))
    kn.parent = ks
    kn.align_roll(Vector((0, 0, 1)))
    grenzen["kopf_schwenk"] = [math.radians(-90), math.radians(90)]
    grenzen["kopf_neigen"] = [math.radians(-30), math.radians(30)]
    bpy.ops.object.mode_set(mode="OBJECT")

    for pb in arm.pose.bones:
        if pb.name == "koerper":
            pb.rotation_mode = "QUATERNION"
            continue
        pb.rotation_mode = "XYZ"
        pb.lock_rotation = (True, False, True)
        pb.lock_location = (True, True, True)
        pb.lock_scale = (True, True, True)
        lo, hi = grenzen[pb.name]
        c = pb.constraints.new("LIMIT_ROTATION")
        c.use_limit_y = True
        c.min_y, c.max_y = lo, hi
        c.owner_space = "LOCAL"
        pb["urdf_grenze"] = [lo, hi]

    arm["explosion"] = 0.0
    arm["riss_licht"] = 8.0
    arm["augen_licht"] = 0.0
    arm["augen_farbe"] = [1.0, 0.12, 0.05]
    arm["stand"] = f"git {info.get('git', '?')} · stand.md {stand_datum}"
    arm["gelenk_reihenfolge"] = [knochen_name(g) for g in kin["gelenk_reihenfolge"]]
    for name, lo, hi in (("explosion", 0.0, 1.0), ("riss_licht", 0.0, 60.0), ("augen_licht", 0.0, 60.0)):
        ui = arm.id_properties_ui(name)
        ui.update(min=lo, max=hi, soft_min=lo, soft_max=hi)
    ui = arm.id_properties_ui("augen_farbe")
    ui.update(subtype="COLOR", min=0.0, max=1.0)

    # ---------------- Materialien
    mats = materialien.alle(arm)

    # ---------------- Teile
    netze = {}
    for t in info["teile"]:
        datei = t["datei"]
        if datei not in netze:
            vorher = set(bpy.data.objects)
            bpy.ops.wm.stl_import(filepath=datei, global_scale=0.001)
            neu = [o for o in bpy.data.objects if o not in vorher]
            me = neu[0].data
            me.transform(neu[0].matrix_basis)       # Import legt global_scale aufs Objekt → ins Netz übernehmen
            me.name = Path(datei).stem
            for o in neu:
                bpy.data.objects.remove(o)
            me.shade_smooth()
            try:
                me.set_sharp_from_angle(angle=math.radians(32))
            except AttributeError:
                pass
            netze[datei] = me
        me = netze[datei]
        o = bpy.data.objects.new(t["name"], me)
        coll.objects.link(o)
        o.material_slots  # noqa: B018 – Slot anlegen
        if not me.materials:
            me.materials.append(None)
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mats[t["rolle"]]
        for key in ("rolle", "status", "gruppe", "link"):
            o[key] = t[key]

        knochen = "kopf_neigen" if t["gruppe"] == "kopf" else knochen_fuer_link(t["link"], gelenk_von_kind)
        M = m4(lagen[t["link"]]) @ m4(t["T"])           # Weltlage in Ruhe (Mesh ist schon in Metern)
        bone = arm.data.bones[knochen]
        P = arm.matrix_world @ bone.matrix_local @ Matrix.Translation((0, bone.length, 0))
        o.parent = arm
        o.parent_type = "BONE"
        o.parent_bone = knochen
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = P.inverted() @ M
        o["knochen"] = knochen

    explosion_treiber(arm, coll)
    bpy.context.view_layer.update()

    # Körper so heben, dass in Ruhe nichts unter dem Boden liegt (Animationen setzen die Höhe selbst)
    zmin = min((o.matrix_world @ Vector(c)).z for o in coll.objects if o.type == "MESH" for c in o.bound_box)
    arm.location.z = -zmin
    arm["ruhe_hoehe"] = -zmin

    ZIEL.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ZIEL), compress=True)
    netz_zahl = sum(1 for o in coll.objects if o.type == "MESH")
    print(f"OK {ZIEL} | {netz_zahl} Teile, {len(arm.data.bones)} Knochen | {arm['stand']}")


def knochen_fuer_link(link, gelenk_von_kind):
    """Nächstes Drehgelenk oberhalb des Links → dessen Knochen; ganz oben: koerper."""
    while link in gelenk_von_kind:
        g = gelenk_von_kind[link]
        if g["typ"] == "revolute":
            return knochen_name(g["name"])
        link = g["eltern"]
    return "koerper"


# Explosion: Rumpfteile fahren nach oben/unten, Beinteile radial nach außen (je weiter außen, desto weiter).
# Die Richtungen sind in der Ruhelage berechnet: Explosion nur im Stand benutzen (nicht beim Laufen/Kippen).
RUMPF_WEG = {"deck": (0, 0, .05), "huelsen": (0, 0, .03), "jetson": (0, 0, .10), "servo2040": (0, 0, -.05),
             "bauchplatte": (0, 0, -.08), "vorderkoerper": (0, 0, .16), "riss_vk": (0, 0, .16),
             "hinterleib": (0, -.03, .14), "riss_hl": (0, -.03, .14), "kopfhaube": (0, .06, .20),
             "augen": (0, .06, .20), "kinn": (0, .09, .02), "osmo": (0, .12, .09), "linse": (0, .12, .09),
             "top_stiffeners": (0, 0, .02), "bottom_stiffeners": (0, 0, -.03), "battery_mount": (0, 0, -.06),
             "battery": (0, 0, -.10), "base": (0, 0, 0)}
BEIN_STUFE = {"coxa_motor": 1, "coxa_bracket_A": 2, "coxa_bracket_B": 2, "femur_bracket_A": 3, "femur_bracket_B": 3,
              "femur_motor": 3, "femur": 4, "tibia_motor": 5, "tibia_bracket_A": 6, "tibia_bracket_B": 6, "tibia": 7}


def explosion_treiber(arm, coll):
    bpy.context.view_layer.update()
    for o in coll.objects:
        if o.type != "MESH":
            continue
        n = o.name
        if n.startswith("leg_"):
            link_teil = o["link"].split("_", 2)[2]               # leg_3_femur_motor -> femur_motor
            stufe = BEIN_STUFE.get(link_teil, 4) + (2 if "__fuss_" in n else 0)
            mitte = sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
            radial = Vector((mitte.x, mitte.y, 0)).normalized()
            weg = radial * 0.018 * stufe + Vector((0, 0, -0.015 if "__fuss_" in n else 0))
        else:
            weg = Vector(RUMPF_WEG.get(n.partition("__")[2], (0, 0, 0)))
        if weg.length == 0:
            continue
        # delta_location wirkt im Elternraum (Knochenende) → Weltrichtung in diesen Raum drehen
        eltern = (o.matrix_world @ o.matrix_basis.inverted()).to_3x3().normalized()
        lokal = eltern.inverted() @ weg
        o["explosion_weg"] = list(weg)
        for i in range(3):
            fc = o.driver_add("delta_location", i)
            d = fc.driver
            d.type = "SCRIPTED"
            v = d.variables.new()
            v.name = "e"
            v.targets[0].id = arm
            v.targets[0].data_path = '["explosion"]'
            d.expression = f"e*{lokal[i]:.6f}"


if __name__ == "__main__":
    main()
