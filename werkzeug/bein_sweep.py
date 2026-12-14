"""Bein-Sweep ohne Physik: setzt die Gelenke jedes Beins über ein Raster und schreibt die Lage jedes Bein-Meshes
im Körperrahmen (Grundplatte base.stl, mm) als JSON. Prüfen mit werkzeug/verkleidung_pruefen.py.
Aufruf aus vorlage/H-0996-Simulation (Env hexapod-sim):
  python ../../werkzeug/bein_sweep.py <ziel.json> --urdf ../../sim/ultra.urdf [--coxa 50] [--schritte 9]
"""
import argparse, json, math
import numpy as np
import pybullet as p

ap = argparse.ArgumentParser()
ap.add_argument("ziel"); ap.add_argument("--urdf", required=True)
ap.add_argument("--coxa", type=float, default=50.0, help="± Grad Coxa-Schwenk")
ap.add_argument("--schritte", type=int, default=9)
ap.add_argument("--femur", type=float, nargs=2, default=[-90, 90], help="Femur von bis (Grad)")
a = ap.parse_args()

p.connect(p.DIRECT)
robot = p.loadURDF(a.urdf, [0, 0, 0], [0, 0, 0, 1], useFixedBase=True)
gelenke = {}
for j in range(p.getNumJoints(robot)):
    info = p.getJointInfo(robot, j)
    if info[2] == p.JOINT_REVOLUTE:
        gelenke[info[1].decode()] = (j, info[8], info[9])


def mat(pos, orn):
    m = np.eye(4); m[:3, :3] = np.array(p.getMatrixFromQuaternion(orn)).reshape(3, 3); m[:3, 3] = pos
    return m


vis = p.getVisualShapeData(robot)
basis = next(v for v in vis if v[1] == -1 and v[4].decode().endswith("base.stl"))
bpos, born = p.getBasePositionAndOrientation(robot)
T_basis = mat(bpos, born) @ mat(basis[5], basis[6])
T_inv = np.linalg.inv(T_basis)

# Links je Bein: alle Kind-Links der Coxa
def bein_links(n):
    j0 = gelenke[f"leg_{n}_coxa"][0]
    links = {j0}
    for j in range(p.getNumJoints(robot)):
        parent = p.getJointInfo(robot, j)[16]
        if parent in links:
            links.add(j)
    return links


coxas = np.radians(np.linspace(-a.coxa, a.coxa, a.schritte))
femurs = np.radians(np.linspace(a.femur[0], a.femur[1], 10))
tibias = np.radians([-5, -60, -120])
aus = {"meshes": {}, "lagen": [], "links": []}
for n in range(1, 7):
    links = bein_links(n); aus["links"] += sorted(links)
    for c in coxas:
        for f in femurs:
            for t in tibias:
                for name, w in (("coxa", c), ("femur", f), ("tibia", t)):
                    j, lo, hi = gelenke[f"leg_{n}_{name}"]
                    p.resetJointState(robot, j, float(np.clip(w, lo, hi)))
                eintrag = {"bein": n, "w": [math.degrees(c), math.degrees(f), math.degrees(t)], "teile": []}
                for v in vis:
                    if v[1] not in links or v[2] != p.GEOM_MESH:
                        continue
                    st = p.getLinkState(robot, v[1], computeForwardKinematics=True)
                    T = T_inv @ mat(st[4], st[5]) @ mat(v[5], v[6])
                    T[:3, 3] *= 1000.0
                    datei = v[4].decode()
                    aus["meshes"][datei] = [float(s) for s in v[3]]
                    eintrag["teile"].append([datei, np.round(T, 5).tolist()])
                aus["lagen"].append(eintrag)
    for name in ("coxa", "femur", "tibia"):
        p.resetJointState(robot, gelenke[f"leg_{n}_{name}"][0], 0.0)
json.dump(aus, open(a.ziel, "w"))
print(f"{len(aus['lagen'])} Lagen, {len(aus['meshes'])} Meshes -> {a.ziel}")
