"""Rendert STEP/STL-Teile als PNG (drei Ansichten + schräg) mit matplotlib, zum Ansehen ohne CAD-Programm.
Aufruf: python cad_ansicht.py <teil.step|stl> <ziel.png>"""
import sys, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from build123d import import_step, import_stl
src, dst = sys.argv[1], sys.argv[2]
shape = import_step(src) if src.lower().endswith(".step") else import_stl(src)
verts, tris = shape.tessellate(0.05, 0.3)
V = np.array([[v.X, v.Y, v.Z] for v in verts]); T = np.array(tris)
fig = plt.figure(figsize=(14, 10))
for i, (el, az, title) in enumerate([(90, -90, "oben (XY)"), (0, -90, "vorn (XZ)"), (0, 0, "Seite (YZ)"), (25, -60, "schräg")]):
    ax = fig.add_subplot(2, 2, i + 1, projection="3d")
    pc = Poly3DCollection(V[T], facecolor=(0.25, 0.3, 0.35), edgecolor=(0, 0, 0, 0.08), linewidth=0.2)
    ax.add_collection3d(pc)
    mn, mx = V.min(0), V.max(0); c = (mn + mx) / 2; r = (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(el, az); ax.set_title(title); ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    try: ax.set_proj_type("ortho" if i < 3 else "persp")
    except Exception: pass
s = V.max(0) - V.min(0)
fig.suptitle(f"{src.split('/')[-1]}  {s[0]:.1f} × {s[1]:.1f} × {s[2]:.1f} mm")
plt.tight_layout(); plt.savefig(dst, dpi=80)
print("ok", dst)
