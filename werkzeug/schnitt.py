"""Schneidet ein STEP-Teil auf Höhe z (oder x/y) und listet die Innenkonturen (Taschen/Fenster) mit Maßen.
Aufruf: python schnitt.py <teil.step> <achse> <wert>"""
import sys
from build123d import import_step, Plane, Axis, Vector
s = import_step(sys.argv[1]); ax = sys.argv[2]; v = float(sys.argv[3])
pl = {"z": Plane.XY.offset(v), "y": Plane.XZ.offset(-v), "x": Plane.YZ.offset(v)}[ax]
sec = s.intersect(pl.to_location() * __import__("build123d").Rectangle(1000, 1000).face()) if False else s & pl
for f in (sec.faces() if hasattr(sec, "faces") else []):
    ob = f.outer_wire().bounding_box()
    print(f"Fläche außen {ob.size.X:.2f} x {ob.size.Y:.2f} x {ob.size.Z:.2f} @ ({ob.min.X:.2f},{ob.min.Y:.2f},{ob.min.Z:.2f})")
    for w in f.inner_wires():
        b = w.bounding_box()
        print(f"   Loch {b.size.X:6.2f} x {b.size.Y:6.2f} x {b.size.Z:6.2f}  min ({b.min.X:7.2f},{b.min.Y:7.2f},{b.min.Z:7.2f})")
