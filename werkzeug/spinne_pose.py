"""Stellt die Spinne in der Physik auf und schreibt für jedes sichtbare Teil Mesh-Datei + 4x4-Lage (Meter) als JSON.
Aufruf aus vorlage/H-0996-Simulation (Env hexapod-sim, PYTHONPATH=.):
  python ../../werkzeug/spinne_pose.py <ziel.json> [--urdf PFAD] [--kraft Nm] [--sek 4.5]
"""
import argparse, json
import numpy as np
import pybullet as p, pybullet_data
import pybullet_utils.bullet_client as bc
from simulation import Firmware, SimTransport, paths
from simulation.bullet.interface import BulletInterface
from hexapod import GaitId, HexapodClient

ap = argparse.ArgumentParser()
ap.add_argument("ziel"); ap.add_argument("--urdf", default=str(paths.default_urdf()))
ap.add_argument("--kraft", type=float, default=3.5); ap.add_argument("--sek", type=float, default=4.5)
ap.add_argument("--linkrahmen", action="store_true")
a = ap.parse_args()
LINKRAHMEN = a.linkrahmen
fw = Firmware(); bot = HexapodClient(SimTransport(fw)); bot.set_gait(GaitId.TRIPOD)
phys = bc.BulletClient(connection_mode=p.DIRECT)
phys.setAdditionalSearchPath(pybullet_data.getDataPath()); phys.setGravity(0, 0, -9.81)
phys.loadURDF("plane.urdf")
robot = phys.loadURDF(a.urdf, [0, 0, 0.20], [0, 0, 0, 1], flags=phys.URDF_USE_INERTIA_FROM_FILE)
iface = BulletInterface(phys, robot, force=a.kraft)
t, dt, an = 0.0, 1 / 50, False
while t < a.sek:
    if t >= 0.5 and not an:
        bot.enable(); an = True
    bot.heartbeat(); fw.update(dt); iface.apply(fw.servos(), powered=fw.powered())
    for _ in range(5): phys.stepSimulation()
    t += dt


def mat(pos, orn):
    m = np.eye(4); m[:3, :3] = np.array(phys.getMatrixFromQuaternion(orn)).reshape(3, 3); m[:3, 3] = pos
    return m


teile = []
for vs in phys.getVisualShapeData(robot):
    link, geom, dims, fname = vs[1], vs[2], vs[3], vs[4]
    if geom != p.GEOM_MESH:
        continue
    if link == -1:
        pos, orn = phys.getBasePositionAndOrientation(robot)
    else:
        st = phys.getLinkState(robot, link, computeForwardKinematics=True)
        pos, orn = (st[4], st[5]) if LINKRAHMEN else (st[0], st[1])
    T = mat(pos, orn) @ mat(vs[5], vs[6])
    teile.append(dict(link=link, datei=fname.decode() if isinstance(fname, bytes) else fname,
                      skala=list(dims), T=T.tolist(), farbe=list(vs[7])))
json.dump(dict(teile=teile), open(a.ziel, "w"), indent=1)
pos, _ = phys.getBasePositionAndOrientation(robot)
print(f"{len(teile)} Teile, Körperhöhe {pos[2]*100:.1f} cm -> {a.ziel}")
