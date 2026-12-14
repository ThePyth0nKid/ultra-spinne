"""Fügt Beine- und Rumpf-GLB (mm, z oben) zu einem Modell für die IGOULTRA Werkstatt zusammen (m, y oben).
Vorher: spinne_pose.py, spinne_gesamt.py --nur-beine, rumpf_glb.py (siehe docs/stand.md).
Aufruf: .cad/bin/python werkzeug/spinne_glb_werkstatt.py <beine.glb> <rumpf.glb> ~/werkstatt-daten/modelle/spinne.glb
Das Ergebnis bleibt privat: Die Beine stammen aus der Vorlage H-0996 (eigene Lizenz).
"""
import sys
from pathlib import Path
import numpy as np, trimesh

beine, rumpf, ziel = (Path(a).expanduser() for a in sys.argv[1:4])
T = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]) @ np.diag([0.001, 0.001, 0.001, 1.0])
szene = trimesh.Scene()
for i, datei in enumerate((beine, rumpf)):
    teil = trimesh.load(datei)
    for knoten in teil.graph.nodes_geometry:
        lage, geo = teil.graph[knoten]
        m = teil.geometry[geo].copy()
        m.apply_transform(T @ lage)
        szene.add_geometry(m, node_name=f"{i}_{knoten}", geom_name=f"{i}_{knoten}")
szene.export(ziel)
print(f"{len(szene.geometry)} Teile, {np.round(szene.extents * 1000)} mm -> {ziel}")
