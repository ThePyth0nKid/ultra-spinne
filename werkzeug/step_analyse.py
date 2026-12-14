"""Liest STEP-Teile und gibt Bounding Box, Volumen und runde Bohrungen (Zylinderflächen) aus."""
import sys
from collections import Counter
from build123d import import_step, GeomType
for path in sys.argv[1:]:
    s = import_step(path)
    bb = s.bounding_box()
    print(f"\n=== {path.split('/')[-1]}  {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm  (min {bb.min.X:.2f},{bb.min.Y:.2f},{bb.min.Z:.2f})  vol {s.volume:.0f} mm3")
    cyl = []
    for f in s.faces():
        if f.geom_type == GeomType.CYLINDER:
            r = round(f.radius, 2); c = f.center()
            ax = f.axis_of_rotation.direction
            axn = "XYZ"[max(range(3), key=lambda i: abs([ax.X, ax.Y, ax.Z][i]))]
            cyl.append((r * 2, axn, round(c.X, 2), round(c.Y, 2), round(c.Z, 2)))
    for d, cnt in sorted(Counter((c[0], c[1]) for c in cyl).items()):
        print(f"  Ø{d[0]:.2f} Achse {d[1]}: {cnt}x")
    for c in sorted(set(cyl)):
        if c[0] < 12: print("   ", c)
