"""Schreibt alle Teile der Ultra-Spinne als STL (mm, eigener Rahmen) und die Stückliste für Blender.

Quelle der Wahrheit bleibt der CAD-Code (cad/*.py) und das URDF der Vorlage. Nach jeder CAD-Änderung neu laufen lassen
(macht `werkzeug/blender/aktualisieren.sh`).

Aufruf: .cad/bin/python werkzeug/blender/teile_exportieren.py [modell-ordner]   (Standard: modell/)
Ausgabe: <ordner>/teile/*.stl, <ordner>/teile.json, <ordner>/kinematik.json
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HIER / "cad"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kinematik as kin_mod  # noqa: E402

URDF = HIER / "vorlage/H-0996-Hardware/hexapod.urdf"

# Baustand: was es schon wirklich gibt (Quelle docs/stand.md). gedruckt | gekauft | geplant
STATUS_VORLAGE = {"base.stl": "geplant", "femur.stl": "gedruckt", "tibia.stl": "gedruckt",
                  "bracket_A.stl": "geplant", "bracket_B.stl": "geplant", "top_stiffeners.stl": "geplant",
                  "bottom_stiffeners.stl": "geplant", "battery_mount.stl": "geplant",
                  "MG996R.stl": "gekauft", "battery.stl": "gekauft"}
STATUS_RUMPF = {"deck": "gedruckt", "huelsen": "gedruckt", "kinn": "gedruckt", "kopfhaube": "geplant",
                "vorderkoerper": "geplant", "hinterleib": "geplant", "bauchplatte": "geplant",
                "riss_vk": "geplant", "riss_hl": "geplant", "jetson": "gekauft", "servo2040": "gekauft",
                "osmo": "gekauft", "linse": "gekauft"}
STATUS_FUSS = "geplant"          # Welle 3 Probe wartet auf Freigabe

ROLLE_VORLAGE = {"MG996R.stl": "servo", "battery.stl": "akku"}
ROLLE_RUMPF = {"riss_vk": "riss", "riss_hl": "riss", "jetson": "platine", "servo2040": "platine_blau",
               "osmo": "osmo", "linse": "linse"}
ROLLE_FUSS = {"stange": "stahl", "schalter": "schalter", "riss": "riss"}
WEGLASSEN = {"electronics.stl"}  # Pi-Platzhalter der Vorlage, ersetzt durch Jetson


def git_stand():
    try:
        h = subprocess.check_output(["git", "-C", str(HIER), "rev-parse", "--short", "HEAD"], text=True).strip()
        dreckig = subprocess.check_output(["git", "-C", str(HIER), "status", "--porcelain", "--", "cad", "werkzeug"],
                                          text=True).strip()
        return h + ("+ungespeichert" if dreckig else "")
    except Exception:
        return "?"


def stl(teil, pfad):
    from build123d import export_stl
    export_stl(teil, str(pfad))
    return str(pfad)


def main():
    ziel = (Path(sys.argv[1]) if len(sys.argv) > 1 else HIER / "modell").resolve()   # absolute Pfade in teile.json
    teile_dir = ziel / "teile"
    teile_dir.mkdir(parents=True, exist_ok=True)

    kin = kin_mod.urdf_lesen(URDF)
    kin_mod.speichern(kin, ziel / "kinematik.json")
    liste = []

    # 1) Vorlagenteile je URDF-Link
    for link, visuals in kin["visuals"].items():
        for i, (datei, T) in enumerate(visuals):
            pfad = (URDF.parent / datei).resolve()
            n = pfad.name
            if n in WEGLASSEN:
                continue
            liste.append({"name": f"{link}__{pfad.stem}" + (f"_{i}" if i else ""), "datei": str(pfad),
                          "link": link, "T": T, "rolle": ROLLE_VORLAGE.get(n, "petg"),
                          "status": STATUS_VORLAGE.get(n, "geplant"), "gruppe": "vorlage"})

    # 2) Rumpf (Körperrahmen = Rahmen von base.stl, Visual-Ursprung von base ist die Einheitsmatrix)
    import ultra_rumpf as r
    from build123d import Cylinder, Pos, Rot
    # Der Rumpf-CAD (cad/ultra_rumpf.py) ist im „Körperrahmen“ der alten pose.json gezeichnet. Dort lag die Grundplatte
    # am Schwerpunkt statt am URDF-Rahmen, also um den Trägheits-Ursprung von base versetzt (0 | 1,42 | 6,58 mm).
    # Gegenüber Beinen und Versteifungen stimmt der Rumpf. Darum hier genau diesen Versatz anwenden (geprüft 12.12.2026:
    # untere Versteifung liegt im URDF bündig unter der Platte, in pose.json 6,5 mm darunter in der Luft).
    import xml.etree.ElementTree as ET
    traeg = ET.parse(URDF).getroot().find("link[@name='base']/inertial/origin")
    versatz = [float(v) for v in traeg.get("xyz").split()]
    base_T = (np.asarray(next(T for d, T in kin["visuals"]["base"] if d.endswith("base.stl")))
              @ np.array([[1, 0, 0, versatz[0]], [0, 1, 0, versatz[1]], [0, 0, 1, versatz[2]], [0, 0, 0, 1]])).tolist()
    rumpf = dict(r.teile_im_koerper())
    rumpf.update(r.riss_licht())
    jx, jy = r.JETSON_MITTE
    pw, pl = r.JETSON_PLATINE
    z0 = r.DECK_O + r.JETSON_BOLZEN_H
    rumpf["jetson"] = r.box(jx - pw / 2, jx + pw / 2, jy - pl / 2, jy + pl / 2, z0, z0 + r.JETSON_H)
    rumpf["servo2040"] = r.box(-21, 21, r.SERVO2040_MITTE[1] - 31, r.SERVO2040_MITTE[1] + 31, r.DECK_U - 12, r.DECK_U - 1)
    rumpf["osmo"] = r.osmo_huelle(12.0)
    y_a, z_a = r.GP_ACHSE
    linse = Pos(-15, y_a + r.OSMO_GR[1] / 2 + 1.5, z_a + r.OSMO_UEBER_ACHSE + 26) * Rot(90, 0, 0) * Cylinder(11, 3)
    rumpf["linse"] = Pos(0, y_a, z_a) * Rot(-12, 0, 0) * Pos(0, -y_a, -z_a) * linse
    # Spinnenaugen: LED-Kuppeln in den Bohrungen der Kopfhaube (Lage wie in ultra_rumpf.kopfhaube)
    from build123d import Sphere
    augen = None
    for x, d in ((-11, 5.0), (11, 5.0), (-24, 3.0), (24, 3.0)):
        a = Pos(x, 108, r.KH_Z1 - 1.0) * Sphere(d / 2) + Pos(x, 108, r.KH_Z1 - 4.0) * Cylinder(d / 2, 6)
        augen = a if augen is None else augen + a
    rumpf["augen"] = augen
    STATUS_RUMPF["augen"] = "geplant"
    ROLLE_RUMPF["augen"] = "auge"
    for n, teil in rumpf.items():
        if teil is None:
            continue
        kopf = n in ("kinn", "kopfhaube", "osmo", "linse", "augen")   # bewegen sich später mit dem Kopf
        liste.append({"name": f"rumpf__{n}", "datei": stl(teil, teile_dir / f"rumpf_{n}.stl"),
                      "link": "base", "T": base_T, "rolle": ROLLE_RUMPF.get(n, "petg"),
                      "status": STATUS_RUMPF.get(n, "geplant"), "gruppe": "kopf" if kopf else "rumpf",
                      "kopf_achse_mm": [versatz[0] * 1000, y_a + versatz[1] * 1000, z_a + versatz[2] * 1000]
                      if kopf else None})

    # 3) Fuß A Kralle an jeder Tibia (Rahmen der Tibia-STL)
    import fuss_design as fd
    fteile, _ = fd.bauen("A")
    fuss_dateien = {n: stl(t, teile_dir / f"fuss_A_{n}.stl") for n, t in fteile.items() if t is not None}
    for bein in range(1, 7):
        link = f"leg_{bein}_tibia"
        T = next(T for d, T in kin["visuals"][link] if d.endswith("tibia.stl"))
        for n, datei in fuss_dateien.items():
            liste.append({"name": f"{link}__fuss_{n}", "datei": datei, "link": link, "T": T,
                          "rolle": ROLLE_FUSS.get(n, "petg"), "status": STATUS_FUSS, "gruppe": "fuss"})

    # Fußspitze (tiefster Punkt der Sohle im Rahmen von tibia.stl, mm) für Sim und Bodenkontakt
    import trimesh
    sohle = trimesh.load(fuss_dateien["rahmen"])
    v = sohle.vertices
    spitze_mm = v[np.argmin(v[:, 1])]                     # Tibia-STL: Bein zeigt nach −y

    info = {"git": git_stand(), "einheit_mesh": "mm", "teile": liste,
            "fuss_spitze_im_tibia_stl_mm": spitze_mm.tolist()}
    with open(ziel / "teile.json", "w") as f:
        json.dump(info, f, indent=1)
    zahl = {}
    for t in liste:
        zahl[t["status"]] = zahl.get(t["status"], 0) + 1
    print(f"{len(liste)} Teile -> {ziel / 'teile.json'} | {zahl} | Fußspitze Tibia-STL {np.round(spitze_mm, 1)} mm")


if __name__ == "__main__":
    main()
