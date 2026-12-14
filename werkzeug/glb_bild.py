"""Schnelles Vorschaubild eines GLB mit mehreren Knoten (je Knoten eine Farbe), schräg + von vorn + von der Seite.
Aufruf: python werkzeug/glb_bild.py <datei.glb> <ziel.png> [titel]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

FARBEN = {"halter_links": "#2b2f36", "halter_rechts": "#3a3f48", "rahmen": "#e8b341", "stange": "#c0c6cf",
          "schalter": "#3fcf8e", "tibia": "#8a1f1f"}
LICHT = np.array([0.4, 0.8, 0.6]) / np.linalg.norm([0.4, 0.8, 0.6])


def zeichnen(ax, szene, elev, azim, titel):
    alle = []
    for name, geo in szene.geometry.items():
        knoten = [n for n in szene.graph.nodes_geometry if szene.graph[n][1] == name]
        tf = szene.graph[knoten[0]][0] if knoten else np.eye(4)
        m = geo.copy()
        m.apply_transform(tf)
        tri = m.vertices[m.faces]
        # CAD: y entlang der Tibia nach oben -> im Bild als z
        tri = tri[:, :, [0, 2, 1]]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        hell = 0.35 + 0.65 * np.clip(n @ LICHT, 0, 1)
        basis = np.array(matplotlib.colors.to_rgb(FARBEN.get(name, "#888888")))
        farben = np.clip(basis[None, :] * (0.55 + 0.9 * hell[:, None]), 0, 1)
        ax.add_collection3d(Poly3DCollection(tri, facecolors=farben, edgecolors="none"))
        alle.append(tri.reshape(-1, 3))
    p = np.vstack(alle)
    mitte, r = (p.max(0) + p.min(0)) / 2, (p.max(0) - p.min(0)).max() / 2
    for i, setz in enumerate((ax.set_xlim, ax.set_ylim, ax.set_zlim)):
        setz(mitte[i] - r, mitte[i] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev, azim)
    ax.set_axis_off()
    ax.set_title(titel, color="#8a93a0", fontsize=8)


def main(glb, ziel, titel=""):
    szene = trimesh.load(glb)
    fig = plt.figure(figsize=(12, 5), dpi=130)
    fig.patch.set_facecolor("#0d0f12")
    for i, (e, a, t) in enumerate(((18, -55, "schräg"), (0, -90, "von vorn"), (0, 0, "von der Seite"))):
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        ax.set_facecolor("#0d0f12")
        zeichnen(ax, szene, e, a, t)
    fig.suptitle(titel, color="#e6e8eb")
    fig.tight_layout()
    fig.savefig(ziel, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    main(*sys.argv[1:4])
