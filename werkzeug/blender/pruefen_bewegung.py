"""Prüft Bewegungen am Spinnen-Modell: Boden, Durchdringung, Gelenkgrenzen. Ein Clip wird nur gerendert, wenn hier 0 Fehler stehen.

Aufruf: Blender -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/pruefen_bewegung.py -- \
          bewegungen/a.json [b.json …] [--jedes 3] [--bericht modell/pruefung_bewegungen.json]
Regeln:
1. Boden: kein Teil tiefer als −1,0 mm unter z = 0.
2. Rumpf-Schalen, Platinen, Osmo (eigene Teile, nicht die Vorlagen-Grundplatte) gegen alle Beinteile: keine Überschneidung.
3. Beine untereinander: Teile verschiedener Beine überschneiden sich nicht.
4. Gelenkgrenzen in Servo-Grad: Coxa ±35, Femur −90…+60, Tibia −120…0 (Firmware + Rumpf-Freiraum, docs/stand.md).
   Grenzen sind ein Hinweis (die Firmware fährt beim Aufstehen selbst Femur 90°); entscheidend ist die Kollision.
Liegephasen ohne Strom (Physik, vor dem Einschalten / nach „Strom weg“) und Teile, die beide fest am Körper sitzen
(Bauthema, z. B. Hülsen neben den Hüftservos), zählen als Hinweis, nicht als Fehler.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import steuer  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
jedes = int(argv[argv.index("--jedes") + 1]) if "--jedes" in argv else 3
bericht_pfad = Path(argv[argv.index("--bericht") + 1]) if "--bericht" in argv else None
dateien = [a for a in argv if a.endswith(".json") and not (bericht_pfad and a == str(bericht_pfad))]
GRENZE = [(-35, 35), (-90, 60), (-120, 0)]
BODEN_MM = -1.0

arm = steuer.spinne()
objs = [o for o in bpy.data.collections["Ultra-Spinne"].objects if o.type == "MESH"]
rumpf = [o for o in objs if o["gruppe"] in ("rumpf", "kopf") and o["rolle"] not in ("riss", "auge", "linse")]
beine = {b: [o for o in objs if o.name.startswith(f"leg_{b}_") and o["rolle"] not in ("riss", "auge")]
         for b in range(1, 7)}
assert dateien, "keine Bewegungsdateien übergeben"
assert rumpf and all(beine.values()), "Teile-Auswahl leer – Namen/gruppe in teile_exportieren.py geändert?"
dg = bpy.context.evaluated_depsgraph_get()


def baum(o):
    m = o.matrix_world
    me = o.data
    verts = [m @ v.co for v in me.vertices]
    return BVHTree.FromPolygons(verts, [p.vertices[:] for p in me.polygons]), verts


def huelle(verts):
    xs, ys, zs = zip(*verts)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def ueberlappen(a, b, rand=0.0005):
    return all(a[0][i] - rand <= b[1][i] and b[0][i] - rand <= a[1][i] for i in range(3))


gesamt = {}
fehler_summe = 0
for datei in dateien:
    bew = steuer.bewegung_laden(datei)
    steuer.bewegung_anwenden(bew, start=1)
    n = len(bew["bilder"])
    stromlos = []
    if bew["name"] in ("aufstehen", "tripod_vor", "tripod_schnell", "wave_vor", "ripple_vor", "drehen",
                       "seitwaerts", "koerper_tanz", "hinsetzen", "akku_leer"):
        stromlos.append((0.0, 1.2))                     # liegt vor dem Einschalten (Physik)
    if bew["name"] == "akku_leer":
        stromlos.append((5.0, 99))
    funde = {"boden": [], "rumpf_bein": [], "bein_bein": [], "hinweis_statisch": [], "hinweis_grenze": [],
             "hinweis_stromlos": []}
    tiefst = 0.0
    for i in range(0, n, jedes):
        bild = bew["bilder"][i]
        f = 1 + i
        bpy.context.scene.frame_set(f)
        dg.update()
        t = bild["t"]
        ohne_strom = any(a <= t <= b for a, b in stromlos)
        # 4) Grenzen
        for j, w in enumerate(bild["w"][:18]):
            lo, hi = GRENZE[j % 3]
            g = math.degrees(w)
            if g < lo - 0.5 or g > hi + 0.5:
                (funde["hinweis_stromlos"] if ohne_strom else funde["hinweis_grenze"]).append(
                    f"Bild {f} t={t:.2f} {bew['knochen'][j]} {g:.1f}°")
        # Bäume
        baeume = {o.name: baum(o) for o in objs if o["rolle"] not in ("riss", "auge")}
        h = {k: huelle(v[1]) for k, v in baeume.items()}
        z_min = min(h[k][0][2] for k in h) * 1000
        tiefst = min(tiefst, z_min)
        if z_min < BODEN_MM:
            unten = min(h, key=lambda k: h[k][0][2])
            (funde["hinweis_stromlos"] if ohne_strom else funde["boden"]).append(
                f"Bild {f} t={t:.2f} Boden {unten} {z_min:.1f} mm")
        for r in rumpf:
            for b, teile in beine.items():
                for o in teile:
                    if o.name in h and ueberlappen(h[r.name], h[o.name]) and baeume[r.name][0].overlap(baeume[o.name][0]):
                        # Teile am Körperknochen bewegen sich nie gegeneinander: Bauthema, kein Bewegungsfehler
                        statisch = o["knochen"] == "koerper" and r["knochen"] == "koerper"
                        art = "hinweis_statisch" if statisch else ("hinweis_stromlos" if ohne_strom else "rumpf_bein")
                        if not (statisch and i > 0):
                            funde[art].append(f"Bild {f} t={t:.2f} {r.name} × {o.name}")
        for b1 in range(1, 7):
            for b2 in range(b1 + 1, 7):
                for o1 in beine[b1]:
                    for o2 in beine[b2]:
                        if ueberlappen(h[o1.name], h[o2.name]) and baeume[o1.name][0].overlap(baeume[o2.name][0]):
                            funde["bein_bein"].append(f"Bild {f} t={t:.2f} {o1.name} × {o2.name}")
    zahl = sum(len(v) for k, v in funde.items() if not k.startswith("hinweis"))
    fehler_summe += zahl
    gesamt[bew["name"]] = {"fehler": zahl, "tiefster_punkt_mm": round(tiefst, 2),
                           **{k: v[:12] + ([f"… {len(v) - 12} weitere"] if len(v) > 12 else []) for k, v in funde.items()}}
    print(f"PRUEFUNG {bew['name']}: {zahl} Fehler | Boden min {tiefst:.1f} mm | "
          + " · ".join(f"{k} {len(v)}" for k, v in funde.items()))
    for k, v in funde.items():
        for z in v[:4]:
            print(f"   {k}: {z}")
    arm.animation_data.action = None

if bericht_pfad:
    bericht_pfad.write_text(json.dumps(gesamt, indent=1, ensure_ascii=False))
sys.exit(1 if fehler_summe else 0)
