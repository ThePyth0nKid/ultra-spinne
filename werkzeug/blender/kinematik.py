"""URDF der H-0996 lesen und Vorwärtskinematik rechnen (nur numpy, läuft auch in Blenders Python).

Einheiten: Meter und Radiant wie im URDF. Gelenkwinkel = radians(Servo-Grad der Firmware), Reihenfolge Bein-weise
(Bein 1 Coxa, Femur, Tibia, Bein 2 …), genau wie `simulation/bullet/interface.py`.
"""
import json
import math
import xml.etree.ElementTree as ET

import numpy as np


def rpy_matrix(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def ursprung(el):
    """4×4 aus <origin xyz rpy>."""
    T = np.eye(4)
    if el is None:
        return T
    xyz = [float(v) for v in el.get("xyz", "0 0 0").split()]
    rpy = [float(v) for v in el.get("rpy", "0 0 0").split()]
    T[:3, :3] = rpy_matrix(*rpy)
    T[:3, 3] = xyz
    return T


def achs_drehung(achse, winkel):
    """4×4-Drehung um eine Einheitsachse (Rodrigues)."""
    a = np.asarray(achse, float)
    a = a / np.linalg.norm(a)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    T = np.eye(4)
    T[:3, :3] = np.eye(3) + math.sin(winkel) * K + (1 - math.cos(winkel)) * K @ K
    return T


def urdf_lesen(pfad):
    """→ dict mit 'wurzel', 'gelenke' (Name → Daten), 'visuals' (Link → [(datei, 4×4)]), 'gelenk_reihenfolge'."""
    r = ET.parse(pfad).getroot()
    gelenke, kinder = {}, set()
    for j in r.findall("joint"):
        achse = j.find("axis")
        grenze = j.find("limit")
        g = {"name": j.get("name"), "typ": j.get("type"),
             "eltern": j.find("parent").get("link"), "kind": j.find("child").get("link"),
             "T": ursprung(j.find("origin")).tolist(),
             "achse": [float(v) for v in achse.get("xyz").split()] if achse is not None else [0, 0, 1],
             "grenze": [float(grenze.get("lower")), float(grenze.get("upper"))] if grenze is not None else None}
        gelenke[g["name"]] = g
        kinder.add(g["kind"])
    visuals = {}
    for l in r.findall("link"):
        liste = []
        for v in l.findall("visual"):
            m = v.find("geometry/mesh")
            if m is not None:
                liste.append((m.get("filename"), ursprung(v.find("origin")).tolist()))
        visuals[l.get("name")] = liste
    links = [l.get("name") for l in r.findall("link")]
    wurzel = next(l for l in links if l not in kinder)
    reihenfolge = [g["name"] for g in gelenke.values() if g["typ"] == "revolute"]
    return {"wurzel": wurzel, "gelenke": gelenke, "visuals": visuals, "links": links,
            "gelenk_reihenfolge": reihenfolge}


def link_lagen(kin, winkel=None, koerper=None):
    """Weltlage (4×4) jedes Links. winkel: Liste der 18 Gelenkwinkel (rad) in gelenk_reihenfolge oder dict Name → rad.
    koerper: 4×4 der Wurzel (Standard Einheitsmatrix)."""
    if winkel is None:
        winkel = {}
    elif not isinstance(winkel, dict):
        winkel = dict(zip(kin["gelenk_reihenfolge"], winkel))
    lagen = {kin["wurzel"]: np.eye(4) if koerper is None else np.asarray(koerper, float)}
    offen = list(kin["gelenke"].values())
    while offen:
        rest = []
        for g in offen:
            if g["eltern"] not in lagen:
                rest.append(g)
                continue
            T = lagen[g["eltern"]] @ np.asarray(g["T"])
            if g["typ"] == "revolute":
                T = T @ achs_drehung(g["achse"], winkel.get(g["name"], 0.0))
            lagen[g["kind"]] = T
        if len(rest) == len(offen):
            raise RuntimeError("URDF-Baum nicht zusammenhängend")
        offen = rest
    return lagen


def speichern(kin, pfad):
    with open(pfad, "w") as f:
        json.dump(kin, f, indent=1)


def laden(pfad):
    with open(pfad) as f:
        return json.load(f)
