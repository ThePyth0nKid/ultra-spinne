"""Passtest 1: ein Servo-Fenster aus dem Femur der Vorlage (unverändert), zum Prüfen von Gehäuse und Laschen-Lochbild.
Fenster 43,0 x 21,0 mm, Einschmelzmutter-Löcher 4,5 mm im Raster 48,6 x 10,5 mm."""
import pathlib
from build123d import import_step, Box, Pos, export_stl
V = pathlib.Path(__file__).resolve().parents[1] / "vorlage/H-0996-Hardware/CAD/step/parts"
femur = import_step(str(V / "femur.step"))
bb = femur.bounding_box()
schnitt = Pos(-28.1 + 55.5 / 2, 0, bb.center().Z) * Box(55.5, 40, bb.size.Z + 2)
teil = femur & schnitt
out = pathlib.Path(__file__).resolve().parents[1] / "druck/passtest_1_femur_fenster.stl"
out.parent.mkdir(exist_ok=True); export_stl(teil, str(out))
b = teil.bounding_box(); print(f"{out.name}: {b.size.X:.1f} x {b.size.Y:.1f} x {b.size.Z:.1f} mm, {teil.volume/1000:.1f} cm³ ≈ {teil.volume/1000*1.27:.0f} g PETG")
