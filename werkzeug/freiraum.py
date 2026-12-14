"""Belegungsgitter im Körperrahmen: alle Bein-Lagen aus dem Sweep + feste Rumpfteile aus pose.json.
Aufruf: python werkzeug/freiraum.py <sweep.json> <pose.json> <ziel.npz> [raster_mm]
Speichert ein bool-Gitter 'belegt' (x, y, z) mit Ursprung 'o' und Raster 'r'.
"""
import sys, json
from pathlib import Path
import numpy as np, trimesh

sweep = json.load(open(sys.argv[1])); pose = json.load(open(sys.argv[2])); ziel = sys.argv[3]
R = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
O = np.array([-160.0, -260.0, -60.0]); N = np.ceil(np.array([320, 460, 260]) / R).astype(int)
belegt = np.zeros(N, bool)


def eintragen(pts):
    i = np.floor((pts - O) / R).astype(int)
    ok = np.all((i >= 0) & (i < N), axis=1)
    i = i[ok]; belegt[i[:, 0], i[:, 1], i[:, 2]] = True


cache = {}
def punkte(datei):
    if datei not in cache:
        m = trimesh.load(datei)
        v = m.voxelized(pitch=R * 0.7).fill()
        cache[datei] = np.hstack([v.points, np.ones((len(v.points), 1))])
    return cache[datei]


for lage in sweep["lagen"]:
    for datei, T in lage["teile"]:
        eintragen((punkte(datei) @ np.array(T).T)[:, :3])

basis = next(np.array(t["T"]) for t in pose["teile"] if t["datei"].endswith("base.stl"))
Bi = np.linalg.inv(basis)
bein_links = set(sweep["links"])
fest = []
for t in pose["teile"]:
    n = Path(t["datei"]).name
    if t["link"] in bein_links or n in ("electronics.stl",):
        continue
    T = Bi @ np.array(t["T"]); T[:3, 3] *= 1000.0
    eintragen((punkte(t["datei"]) @ T.T)[:, :3]); fest.append(n)
np.savez_compressed(ziel, belegt=belegt, o=O, r=R)
print("feste Teile:", sorted(set(fest)))
print(f"belegt {belegt.sum()} Zellen à {R} mm -> {ziel}")
