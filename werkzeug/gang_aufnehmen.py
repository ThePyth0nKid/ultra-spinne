"""Zeichnet echte Firmware-Bewegungen der Ultra-Spinne in der Physik auf (für den 3D-Zwilling in Blender).

Die Firmware (bridge/libhexapod_fw.so = echter C++-Kern) läuft wie in sim_fotos.py. Geändert gegenüber der Vorlage:
- Tibia ist um unseren Fuß A Kralle verlängert (Länge und Winkelversatz aus modell/teile.json berechnet), damit die
  Firmware mit der echten Fußspitze rechnet (offen in docs/stand.md: „Firmware: Tibia verlängern“).
- Jede Tibia bekommt die echte Sohle von Fuß A als Kontaktkörper (sonst stünde die Sim auf der alten Tibia-Spitze).
- Massen aus sim/ultra.urdf (QY3240MG, PETG, Jetson, Osmo, Akku).

Aufruf aus vorlage/H-0996-Simulation (Env hexapod-sim, PYTHONPATH=.):
  micromamba run -n hexapod-sim python ../../werkzeug/gang_aufnehmen.py <szene|alle> [--kraft 3.5] [--fps 30]
Ausgabe: bewegungen/<szene>.json  {name, fps, knochen[18], bilder:[{t, w[18] rad, k[x,y,z,qw,qx,qy,qz]}], marken}
"""
import argparse
import json
import math
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pybullet as p
import pybullet_data
import pybullet_utils.bullet_client as bc
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "werkzeug/blender"))
import kinematik  # noqa: E402
from hexapod import GaitId, HexapodClient  # noqa: E402
from hexapod.client import DEFAULT_CONFIG  # noqa: E402
from simulation import Firmware, SimTransport  # noqa: E402
from simulation.bullet.interface import BulletInterface  # noqa: E402

KUGEL_R = 0.006

# Szenen: Liste (Zeit s, Befehl). Jede Szene startet frisch (aus, liegend) und läuft bis 'ende'.
def szenen(bot):
    return {
        "aufstehen": {"ende": 5.0, "plan": [(0.3, bot.enable)]},
        "tripod_vor": {"ende": 12.0, "plan": [(0.3, bot.enable), (4.5, lambda: bot.set_velocity(120, 0, 0)),
                                              (10.5, lambda: bot.set_velocity(0, 0, 0))]},
        "tripod_schnell": {"ende": 10.0, "plan": [(0.3, bot.enable), (4.5, lambda: bot.set_velocity(250, 0, 0)),
                                                  (8.5, lambda: bot.set_velocity(0, 0, 0))]},
        "wave_vor": {"ende": 14.0, "plan": [(0.1, lambda: bot.set_gait(GaitId.WAVE)), (0.3, bot.enable),
                                            (4.5, lambda: bot.set_velocity(80, 0, 0)),
                                            (12.5, lambda: bot.set_velocity(0, 0, 0))]},
        "ripple_vor": {"ende": 12.0, "plan": [(0.1, lambda: bot.set_gait(GaitId.RIPPLE)), (0.3, bot.enable),
                                              (4.5, lambda: bot.set_velocity(100, 0, 0)),
                                              (10.5, lambda: bot.set_velocity(0, 0, 0))]},
        "drehen": {"ende": 12.0, "plan": [(0.3, bot.enable), (4.5, lambda: bot.set_velocity(0, 0, 40)),
                                          (10.5, lambda: bot.set_velocity(0, 0, 0))]},
        "seitwaerts": {"ende": 10.0, "plan": [(0.3, bot.enable), (4.5, lambda: bot.set_velocity(0, 120, 0)),
                                              (8.5, lambda: bot.set_velocity(0, 0, 0))]},
        "koerper_tanz": {"ende": 14.0, "plan": [(0.3, bot.enable),
                                                (4.5, lambda: bot.set_body_pose(roll=10)),
                                                (5.7, lambda: bot.set_body_pose(roll=-10)),
                                                (6.9, lambda: bot.set_body_pose(pitch=10)),
                                                (8.1, lambda: bot.set_body_pose(pitch=-10)),
                                                (9.3, lambda: bot.set_body_pose(yaw=15)),
                                                (10.5, lambda: bot.set_body_pose(yaw=-15)),
                                                (11.7, lambda: bot.set_body_pose(z=-20)),
                                                (12.8, lambda: bot.set_body_pose())]},
        # Befund 12.12.: Die Firmware-Sitzpose (Coxa ≈ 90°) fährt die Beine in den Rumpf → nicht für Clips,
        # liegt in bewegungen/befunde/ (außerhalb der Prüf- und Render-Liste), bis die Firmware angepasst ist.
        "hinsetzen": {"ende": 9.0, "plan": [(0.3, bot.enable), (4.5, bot.shutdown)], "befund": True},
        # Akku leer: Servos verlieren schlagartig die Kraft, die Spinne sackt zusammen (Physik, keine Firmware-Bewegung)
        "akku_leer": {"ende": 7.5, "plan": [(0.3, bot.enable)], "strom_weg": 5.0},
    }


def fuss_geometrie(kin, teile):
    """Länge (mm) und Winkelversatz (°) der Tibia bis zur neuen Fußspitze, gemessen in der Drehebene des Tibia-Gelenks
    von Bein 1. Zum Vergleich die alte Tibia-Spitze (tiefster Punkt von tibia.stl) – muss ≈ 99,6 mm ergeben."""
    import trimesh
    lagen = kinematik.link_lagen(kin)
    g = kin["gelenke"]["leg_1_tibia"]
    J = lagen[g["eltern"]] @ np.asarray(g["T"])
    achse = J[:3, :3] @ np.asarray(g["achse"])
    T_tib = lagen["leg_1_tibia"] @ np.asarray(next(T for d, T in kin["visuals"]["leg_1_tibia"] if d.endswith("tibia.stl")))
    tibia_stl = trimesh.load(REPO / "vorlage/H-0996-Hardware/CAD/stl/parts/tibia.stl")
    alt_mm = tibia_stl.vertices[np.argmin(tibia_stl.vertices[:, 1])]
    neu_mm = np.asarray(teile["fuss_spitze_im_tibia_stl_mm"])

    def in_ebene(pt_mm):
        w = (T_tib @ np.r_[pt_mm * 0.001, 1])[:3] - J[:3, 3]
        return w - np.dot(w, achse) * achse

    a, n = in_ebene(alt_mm), in_ebene(neu_mm)
    winkel = math.degrees(math.atan2(np.dot(np.cross(a, n), achse), np.dot(a, n)))
    return np.linalg.norm(a) * 1000, np.linalg.norm(n) * 1000, winkel


def matrix_rpy(R):
    """URDF-rpy (fest x, dann y, dann z) aus einer Drehmatrix."""
    p_ = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    if abs(math.cos(p_)) > 1e-9:
        return math.atan2(R[2, 1], R[2, 2]), p_, math.atan2(R[1, 0], R[0, 0])
    return math.atan2(-R[1, 2], R[1, 1]), p_, 0.0


def urdf_mit_fuss(quelle, teile, ziel):
    """Jede Tibia bekommt die echte Sohle (Rahmen von Fuß A, konvexe Hülle) als Kontaktkörper – nicht nur eine Kugel
    an der Spitze, sonst taucht beim Aufstehen die Sohlenkante in den Boden (Prüfer 12.12.: −1,4 mm)."""
    r = ET.parse(quelle).getroot()
    kin = kinematik.laden(REPO / "modell/kinematik.json")
    sohle = next(t["datei"] for t in teile["teile"] if t["name"].endswith("__fuss_rahmen"))
    for l in r.findall("link"):
        name = l.get("name")
        if name.endswith("_tibia") and name.startswith("leg_"):
            T_vis = np.asarray(next(T for d, T in kin["visuals"][name] if d.endswith("tibia.stl")))
            c = ET.SubElement(l, "collision", {"name": name + "_fuss"})
            ET.SubElement(c, "origin", {"xyz": " ".join(f"{v:.6f}" for v in T_vis[:3, 3]),
                                        "rpy": " ".join(f"{v:.9f}" for v in matrix_rpy(T_vis[:3, :3]))})
            geo = ET.SubElement(c, "geometry")
            ET.SubElement(geo, "mesh", {"filename": sohle, "scale": "0.001 0.001 0.001"})
    ET.ElementTree(r).write(ziel)


def spitze_im_link(kin, link, punkt_mm):
    """Punkt aus dem Rahmen von tibia.stl (mm) in den Rahmen des Tibia-Links (m) – je Bein verschieden gedreht."""
    T_vis = np.asarray(next(T for d, T in kin["visuals"][link] if d.endswith("tibia.stl")))
    return (T_vis @ np.r_[np.asarray(punkt_mm) * 0.001, 1])[:3]


def link_rahmen_basis(phys, robot):
    """Weltlage des URDF-Rahmens 'base' (PyBullet liefert den Schwerpunkt)."""
    pos, orn = phys.getBasePositionAndOrientation(robot)
    lp, lo = phys.getDynamicsInfo(robot, -1)[3:5]
    ip, io = phys.invertTransform(lp, lo)
    return phys.multiplyTransforms(pos, orn, ip, io)


def aufnehmen(name, kin, teile, cfg, urdf, kraft, fps, pruef):
    fw = Firmware()
    bot = HexapodClient(SimTransport(fw))
    bot.provision(cfg)
    bot.set_gait(GaitId.TRIPOD)
    sz = szenen(bot)[name]
    phys = bc.BulletClient(connection_mode=p.DIRECT)
    phys.setAdditionalSearchPath(pybullet_data.getDataPath())
    phys.setGravity(0, 0, -9.81)
    boden = phys.loadURDF("plane.urdf")
    phys.changeDynamics(boden, -1, lateralFriction=1.0)
    robot = phys.loadURDF(str(urdf), [0, 0, 0.12], [0, 0, 0, 1], flags=phys.URDF_USE_INERTIA_FROM_FILE)
    iface = BulletInterface(phys, robot, force=kraft)
    namen = [phys.getJointInfo(robot, j)[1].decode() for j in iface.joints]
    assert namen == kin["gelenk_reihenfolge"], "Gelenkreihenfolge PyBullet ≠ URDF"
    tibia_idx = [j for j in range(phys.getNumJoints(robot))
                 if phys.getJointInfo(robot, j)[12].decode() in {f"leg_{b}_tibia" for b in range(1, 7)}]
    dt, unter = 1 / 60, 4                     # 60-Hz-Firmwaretakt, Physik 240 Hz; jedes 2. Tick = 30-fps-Bild
    phys.setTimeStep(dt / unter)
    assert 60 % fps == 0, "fps muss 60 teilen"
    t, ti, bilder, naechstes = 0.0, 0, [], 0.0
    tick = 0
    fk_max = 0.0
    folge = []
    plan = sz["plan"]
    while t < sz["ende"] - 1e-9:
        while ti < len(plan) and t >= plan[ti][0]:
            plan[ti][1]()
            ti += 1
        bot.heartbeat()
        fw.update(dt)
        iface.apply(fw.servos(), powered=fw.powered() and t < sz.get("strom_weg", 1e9))
        for _ in range(unter):
            phys.stepSimulation()
        tick += 1
        t = tick * dt
        while naechstes <= t + 1e-9:
            w = [phys.getJointState(robot, j)[0] for j in iface.joints]
            if pruef and 3.5 <= naechstes <= 4.4:
                soll = [math.radians(v) for v in fw.servos()]
                folge.append(max(abs(x - y) for x, y in zip(soll, w)))
            pos, orn = link_rahmen_basis(phys, robot)
            k = [*pos, orn[3], orn[0], orn[1], orn[2]]
            bilder.append({"t": round(naechstes, 4), "w": [round(v, 6) for v in w], "k": [round(v, 6) for v in k]})
            if pruef:
                T = np.eye(4)
                T[:3, :3] = np.array(phys.getMatrixFromQuaternion(orn)).reshape(3, 3)
                T[:3, 3] = pos
                lagen = kinematik.link_lagen(kin, w, T)
                for j in tibia_idx:
                    st = phys.getLinkState(robot, j, computeForwardKinematics=True)
                    lname = phys.getJointInfo(robot, j)[12].decode()
                    fk_max = max(fk_max, np.abs(np.array(st[4]) - lagen[lname][:3, 3]).max())
            naechstes += 1 / fps
    phys.disconnect()
    boden_korrektur(bilder, kin, teile, 0.0)     # Kontakt-Nachgiebigkeit der Physik (bis 1,2 mm im Stand, 5–9 ohne Kraft)
    if folge:
        print(f"  Folgefehler Servo im Stand: max {math.degrees(max(folge)):.2f}°")
    marken = [{"t": z, "was": getattr(f, "__name__", "befehl")} for z, f in plan]
    return {"name": name, "fps": fps, "quelle": "Firmware H-0996 in PyBullet, gang_aufnehmen.py",
            "knochen": [f"B{g.split('_')[1]}_{g.split('_')[2]}" for g in kin["gelenk_reihenfolge"]],
            "bilder": bilder, "marken": marken}, fk_max


def boden_korrektur(bilder, kin, teile, ab):
    """PyBullet-Kontakte geben nach: beim Aufstehen sinkt eine Sohle bis 1,2 mm ein, beim Aufprall ohne Servokraft mehr
    (gemessen 12.12.). Für das Bild wird der Körper ab 'ab' je Bild so weit angehoben, dass die tiefste Sohlenecke auf
    z = 0 liegt. Wo nichts einsinkt, ändert sich nichts."""
    import trimesh
    sohle = next(t["datei"] for t in teile["teile"] if t["name"].endswith("__fuss_rahmen"))
    ecken = trimesh.load(sohle).convex_hull.vertices * 0.001
    ecken_h = np.c_[ecken, np.ones(len(ecken))]
    vis = {i: np.asarray(next(T for d, T in kin["visuals"][f"leg_{i}_tibia"] if d.endswith("tibia.stl")))
           for i in range(1, 7)}
    for b in bilder:
        if b["t"] < ab:
            continue
        x, y, z, qw, qx, qy, qz = b["k"]
        T = np.eye(4)
        T[:3, :3] = np.array(p.getMatrixFromQuaternion([qx, qy, qz, qw])).reshape(3, 3)
        T[:3, 3] = (x, y, z)
        lagen = kinematik.link_lagen(kin, b["w"], T)
        tief = min((lagen[f"leg_{i}_tibia"] @ vis[i] @ ecken_h.T)[2].min() for i in range(1, 7))
        if tief < 0:
            b["k"][2] = round(z - tief, 6)


def bodenkontakt(bew, kin, teile):
    """Tiefste Fußspitze je Bild über dem Boden (mm) und Körperhöhe im Stand."""
    tiefst = []
    for b in bew["bilder"]:
        T = np.eye(4)
        x, y, z, qw, qx, qy, qz = b["k"]
        T[:3, :3] = np.array(p.getMatrixFromQuaternion([qx, qy, qz, qw])).reshape(3, 3)
        T[:3, 3] = (x, y, z)
        lagen = kinematik.link_lagen(kin, b["w"], T)
        zs = [(lagen[f"leg_{i}_tibia"] @ np.r_[spitze_im_link(kin, f"leg_{i}_tibia",
                                                               teile["fuss_spitze_im_tibia_stl_mm"]), 1])[2]
              for i in range(1, 7)]
        tiefst.append(min(zs) * 1000)
    return np.array(tiefst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("szene")
    ap.add_argument("--kraft", type=float, default=3.5, help="Nm, QY3240MG @6 V ≈ 3,5")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--versatz-vorzeichen", type=float, default=-1.0,
                    help="Richtung des Tibia-Winkelversatzes: −1 geprüft 12.12. (Hüfte 78,9 mm, Vorlage 81,3, Soll 80)")
    ap.add_argument("--original", action="store_true", help="Vorlage ohne Fuß (Vergleich)")
    ap.add_argument("--pruef", action="store_true", help="FK Blender-Formel gegen PyBullet prüfen")
    a = ap.parse_args()

    modell = REPO / "modell"
    kin = kinematik.laden(modell / "kinematik.json")
    with open(modell / "teile.json") as f:
        teile = json.load(f)
    alt, neu, versatz = fuss_geometrie(kin, teile)
    with open(DEFAULT_CONFIG) as f:
        cfg = yaml.safe_load(f)
    if a.original:
        neu, versatz = 99.6, 0.0
    cfg["kinematics"]["legs"]["tibia"] = round(neu, 2)
    trim = cfg["hardware"]["trim"]
    for bein in trim:
        trim[bein][2] = round(trim[bein][2] + a.versatz_vorzeichen * versatz, 2)
    print(f"Tibia alt {alt:.1f} mm (Konfig 99,6) → mit Fuß {neu:.1f} mm, Winkelversatz {versatz:+.2f}° "
          f"(trim Tibia {trim['front_right'][2]})")

    tmp = Path(tempfile.mkdtemp())
    urdf = tmp / "ultra_fuss.urdf"
    if a.original:
        urdf = REPO / "sim/ultra.urdf"
    else:
        urdf_mit_fuss(REPO / "sim/ultra.urdf", teile, urdf)
    namen = list(szenen(HexapodClient(SimTransport(Firmware()))).keys()) if a.szene == "alle" else [a.szene]
    ziel = REPO / "bewegungen"
    ziel.mkdir(exist_ok=True)
    for n in namen:
        bew, fk = aufnehmen(n, kin, teile, cfg, urdf, a.kraft, a.fps, a.pruef)
        bew["tibia_mm"], bew["tibia_versatz_grad"] = round(neu, 2), round(a.versatz_vorzeichen * versatz, 2)
        tief = bodenkontakt(bew, kin, teile)
        stand = [b["k"][2] * 1000 for b in bew["bilder"] if 3.5 <= b["t"] <= 4.4]
        hueft = []
        for b in bew["bilder"]:
            if 3.5 <= b["t"] <= 4.4:
                T = np.eye(4)
                x, y, z, qw, qx, qy, qz = b["k"]
                T[:3, :3] = np.array(p.getMatrixFromQuaternion([qx, qy, qz, qw])).reshape(3, 3)
                T[:3, 3] = (x, y, z)
                lg = kinematik.link_lagen(kin, b["w"], T)
                hueft.append(np.mean([(lg[kin["gelenke"][f"leg_{i}_femur"]["eltern"]]
                                       @ np.asarray(kin["gelenke"][f"leg_{i}_femur"]["T"]))[2, 3]
                                      for i in range(1, 7)]) * 1000)
        bew["huefte_im_stand_mm"] = round(float(np.mean(hueft)), 1) if hueft else None
        ordner = ziel / "befunde" if szenen(HexapodClient(SimTransport(Firmware())))[n].get("befund") else ziel
        ordner.mkdir(exist_ok=True)
        with open(ordner / f"{n}.json", "w") as f:
            json.dump(bew, f, separators=(",", ":"))
        print(f"{n}: {len(bew['bilder'])} Bilder | Körper (base) im Stand {np.mean(stand):.1f} mm | "
              f"Hüftgelenke {bew['huefte_im_stand_mm']} mm (Soll 80) | tiefste Fußspitze min {tief.min():+.1f} / Mittel {np.median(tief):+.1f} mm über Boden"
              + (f" | FK-Abweichung {fk * 1000:.3f} mm" if a.pruef else ""))


if __name__ == "__main__":
    main()
