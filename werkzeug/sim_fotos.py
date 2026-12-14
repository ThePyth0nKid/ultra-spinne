"""Headless-Lauf der H-0996-Physik: rendert Bilder ohne Fenster und misst Stabilität.
Aufruf aus vorlage/H-0996-Simulation mit PYTHONPATH=.:
  python sim_fotos.py <ausgabe> [--urdf PFAD] [--kraft Nm]
"""
import argparse, math, pathlib
import numpy as np
import pybullet as p, pybullet_data
import pybullet_utils.bullet_client as bc
from PIL import Image
from simulation import Firmware, SimTransport, paths
from simulation.bullet.interface import BulletInterface
from hexapod import GaitId, HexapodClient

ap = argparse.ArgumentParser()
ap.add_argument("ausgabe"); ap.add_argument("--urdf", default=str(paths.default_urdf()))
ap.add_argument("--kraft", type=float, default=1.08, help="Servokraft in Nm (MG996R 1.08, QY3240MG @6V ~3.5)")
a = ap.parse_args()
out = pathlib.Path(a.ausgabe); out.mkdir(parents=True, exist_ok=True)
fw = Firmware(); bot = HexapodClient(SimTransport(fw)); bot.set_gait(GaitId.TRIPOD)
phys = bc.BulletClient(connection_mode=p.DIRECT)
phys.setAdditionalSearchPath(pybullet_data.getDataPath()); phys.setGravity(0, 0, -9.81)
phys.loadURDF("plane.urdf")
robot = phys.loadURDF(a.urdf, [0, 0, 0.20], [0, 0, 0, 1], flags=phys.URDF_USE_INERTIA_FROM_FILE)
iface = BulletInterface(phys, robot, force=a.kraft)
masse = sum(phys.getDynamicsInfo(robot, j)[0] for j in range(-1, phys.getNumJoints(robot)))
timeline = [(0.5, bot.enable), (5.0, lambda: bot.set_body_pose(roll=5, pitch=-5, yaw=5)),
            (7.0, lambda: bot.set_body_pose(roll=0, pitch=0, yaw=0)),
            (8.0, lambda: bot.set_velocity(120, 0, 0)), (12.0, lambda: bot.set_velocity(120, 0, 20)),
            (18.0, lambda: bot.set_velocity(0, 0, 0))]
W, H = 960, 540
shots = {4.5: "02_steht", 9.5: "04_laeuft", 15.0: "06_kurve", 19.5: "07_stopp"}
dt = 1 / 50; t = 0.0; ti = 0; frames = []; hoehen = []; kipp = 0.0
while t < 20.0:
    while ti < len(timeline) and t >= timeline[ti][0]:
        timeline[ti][1](); ti += 1
    bot.heartbeat(); fw.update(dt); iface.apply(fw.servos(), powered=fw.powered())
    for _ in range(5): phys.stepSimulation()
    t += dt
    pos, orn = phys.getBasePositionAndOrientation(robot)
    rpy = phys.getEulerFromQuaternion(orn)
    if t > 4.0:
        hoehen.append(pos[2]); kipp = max(kipp, math.degrees(max(abs(rpy[0]), abs(rpy[1]))))
    key = next((k for k in shots if abs(t - k) < dt / 2), None)
    gif = int(round(t / dt)) % 5 == 0 and t > 7.5
    if key or gif:
        view = phys.computeViewMatrixFromYawPitchRoll(pos, 0.65, 150, -28, 0, 2)
        proj = phys.computeProjectionMatrixFOV(50, W / H, 0.01, 10)
        img = phys.getCameraImage(W, H, view, proj, renderer=phys.ER_TINY_RENDERER, lightDirection=[1, 1, 2], shadow=1)[2]
        im = Image.fromarray(np.reshape(img, (H, W, 4))[:, :, :3].astype(np.uint8))
        if key: im.save(out / f"{shots[key]}.png")
        if gif: frames.append(im.resize((480, 270)))
frames[0].save(out / "laufen.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
print(f"Masse {masse*1000:.0f} g | Kraft {a.kraft} Nm | Körperhöhe ab Stehen: min {min(hoehen)*100:.1f} cm, Mittel {np.mean(hoehen)*100:.1f} cm | max. Neigung {kipp:.1f}° | Weg {math.hypot(pos[0], pos[1])*100:.0f} cm")
