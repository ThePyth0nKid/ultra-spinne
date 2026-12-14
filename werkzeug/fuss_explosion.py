"""GLB des Ultra-Fußes V2 mit allen Einzelteilen als eigene Knoten (für die Explosionsansicht).
Aufruf: python werkzeug/fuss_explosion.py <ziel.glb> [g]
Knotennamen = Teilenamen; die Seite verschiebt sie entlang EXPLOSION (mm, CAD-Achsen, z oben nach Drehung).
"""
import sys, json
from pathlib import Path
import numpy as np, trimesh
from build123d import export_stl, import_step, Pos, Box

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))
import ultra_fuss_v2 as f

ziel = Path(sys.argv[1]); g = float(sys.argv[2]) if len(sys.argv) > 2 else 3.5
L, R, m = f.halter(g); rahmen, _ = f.rahmen(g)
tib = import_step(str(f.TIBIA)) & Pos(0, -78, 0) * Box(40, 32, 80)          # nur die Spitze zeigen
mitte_y = -100.0

stifte = {"stift_tibia": (-82.0, f.ZC)}
y_br = (m["bruecke_o"] + m["bruecke_u"]) / 2
stifte["stift_bruecke_1"] = (y_br, f.ZC - 3.0); stifte["stift_bruecke_2"] = (y_br, f.ZC + 3.0)

teile = {
    "tibia": (tib, (150, 150, 155, 255)),
    "halter_links": (L, (30, 30, 34, 255)),
    "halter_rechts": (R, (52, 52, 58, 255)),
    "schalter": (f.schalter_platzhalter(g), (240, 240, 232, 255)),
    "rahmen": (rahmen, (200, 40, 50, 255)),
    "stange": (f.stange(g), (200, 200, 205, 255)),
}
for n, (y, z) in stifte.items():
    teile[n] = (f.zyl_x(y, z, 1.75, x0=-9, x1=9), (90, 90, 95, 255))

# Explosionsrichtung je Teil (CAD: x quer, y = Beinachse/oben, z = Bauteilbreite)
EXPLOSION = {
    "tibia": (0, 34, 0), "halter_links": (-26, 0, 0), "halter_rechts": (26, 0, 0),
    "schalter": (-13, 6, 0), "rahmen": (0, -30, 0), "stange": (0, -12, 26),
    "stift_tibia": (-46, 6, 0), "stift_bruecke_1": (46, -6, 0), "stift_bruecke_2": (46, -6, 0),
}
szene = trimesh.Scene()
for n, (teil, farbe) in teile.items():
    p = ziel.parent / f"_x_{n}.stl"; export_stl(teil, str(p))
    mm = trimesh.load(p); mm.apply_translation((0, -mitte_y, -f.ZC))
    mm.visual = trimesh.visual.ColorVisuals(mm, face_colors=np.tile(farbe, (len(mm.faces), 1)))
    szene.add_geometry(mm, node_name=n, geom_name=n)
szene.export(ziel)
print(json.dumps(EXPLOSION))
print(f"GLB {ziel} | Stange {m['stange']} mm | Fuß unter Tibia {f.T_SPITZE - m['polster_u']:.1f} mm")
