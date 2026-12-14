"""Schnitt durch ein STL-Netz (trimesh): listet Außenkontur und Löcher je Schnittebene.
Aufruf: python stl_schnitt.py <teil.stl> <x|y|z> <wert> [wert ...]"""
import sys, trimesh, numpy as np
m = trimesh.load(sys.argv[1]); ax = "xyz".index(sys.argv[2])
for v in map(float, sys.argv[3:]):
    n = np.zeros(3); n[ax] = 1; o = np.zeros(3); o[ax] = v
    sec = m.section(plane_origin=o, plane_normal=n)
    print(f"--- {sys.argv[2]}={v}")
    if sec is None: print("  (nichts)"); continue
    p2, T = sec.to_2D()
    for poly in p2.polygons_full:
        x0, y0, x1, y1 = poly.exterior.bounds; print(f"  außen {x1-x0:.2f} x {y1-y0:.2f}")
        for h in poly.interiors:
            a0, b0, a1, b1 = h.bounds
            c = (T @ np.array([(a0+a1)/2, (b0+b1)/2, 0, 1]))[:3]
            print(f"    loch {a1-a0:.2f} x {b1-b0:.2f}  Mitte ({c[0]:.2f},{c[1]:.2f},{c[2]:.2f})")
