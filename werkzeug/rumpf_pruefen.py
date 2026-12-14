"""Prüft den Rumpf (cad/ultra_rumpf.py):
 1. Bein-Freiraum: jedes Teil gegen das Belegungsgitter aus Bein-Sweep + festen Rumpfteilen (werkzeug/freiraum.py),
    Gitter um ABSTAND mm aufgeblasen.
 2. Einbauteile: Jetson, Servo2040, Osmo (alle Neigungen) gegen jedes Teil, exakt (Schnittvolumen).
 3. Teile gegeneinander, exakt.
Aufruf: python werkzeug/rumpf_pruefen.py <frei.npz> [abstand_mm]
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from scipy import ndimage
from build123d import export_stl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))
import ultra_rumpf as r

d = np.load(sys.argv[1]); B = d["belegt"]; O = d["o"]; R = float(d["r"])
ABSTAND = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
k = int(np.ceil(ABSTAND / R))
kugel = np.linalg.norm(np.mgrid[-k:k + 1, -k:k + 1, -k:k + 1], axis=0) <= k
B_dick = ndimage.binary_dilation(B, structure=kugel)
ABST = ndimage.distance_transform_edt(~B) * R      # Abstand jeder Zelle zur nächsten belegten (mm, ±R/2)

teile = r.teile_im_koerper()
fehler = 0
print(f"1) Bein-Freiraum (Abstand {ABSTAND} mm, Raster {R} mm)")
tmp = Path("/tmp") if False else Path(sys.argv[1]).parent
for n, t in teile.items():
    if n == "huelsen":
        print("   huelsen        stehen auf der Versteifung neben den Servo-Ecken (statisch, ~0,7-1,2 mm Luft laut Konturmessung)")
        continue
    p = tmp / f"_pr_{n}.stl"; export_stl(t, str(p)); m = trimesh.load(p)
    pts = m.voxelized(pitch=R * 0.5).fill().points
    i = np.floor((pts - O) / R).astype(int)
    ok = np.all((i >= 0) & (i < np.array(B.shape)), axis=1); i = i[ok]
    hart = B[i[:, 0], i[:, 1], i[:, 2]]; weich = B_dick[i[:, 0], i[:, 1], i[:, 2]]
    dist = ABST[i[:, 0], i[:, 1], i[:, 2]]; j = np.argmin(dist); q0 = pts[ok][j]
    print(f"   {n:14s} kleinster Abstand ~{dist[j]:.1f} mm bei ({q0[0]:.0f}, {q0[1]:.0f}, {q0[2]:.0f})")
    if weich.any():
        q = pts[ok][weich]
        print(f"   {n:14s} {'KOLLISION' if hart.any() else 'zu nah'}: {weich.sum()} Punkte, "
              f"x {q[:,0].min():.0f}..{q[:,0].max():.0f} y {q[:,1].min():.0f}..{q[:,1].max():.0f} z {q[:,2].min():.0f}..{q[:,2].max():.0f}")
        fehler += 1

print("2) Einbauteile")
jx, jy = r.JETSON_MITTE
einbau = {
    "jetson": r.box(jx - r.JETSON_PLATINE[0] / 2, jx + r.JETSON_PLATINE[0] / 2, jy - r.JETSON_PLATINE[1] / 2, jy + r.JETSON_PLATINE[1] / 2, r.DECK_O + r.JETSON_BOLZEN_H, r.DECK_O + r.JETSON_BOLZEN_H + r.JETSON_H),
    "jetson_luft": r.box(jx - 30, jx + 30, jy - 30, jy + 30, r.DECK_O + r.JETSON_BOLZEN_H + r.JETSON_H,
                         r.DECK_O + r.JETSON_BOLZEN_H + r.JETSON_H + 6),
    "servo2040": r.box(r.SERVO2040_MITTE[0] - 21, r.SERVO2040_MITTE[0] + 21, r.SERVO2040_MITTE[1] - 31,
                       r.SERVO2040_MITTE[1] + 31, r.DECK_U - 14, r.DECK_U - 0.01),
}
for w in r.NEIGUNG:
    einbau[f"osmo_{w:.0f}grad"] = r.osmo_huelle(w)
for en, e in einbau.items():
    for n, t in teile.items():
        x = t & e; v = x.volume
        if v > 0.5:
            bb = x.bounding_box()
            print(f"   {en} schneidet {n}: {v:.0f} mm³ bei x {bb.min.X:.0f}..{bb.max.X:.0f} y {bb.min.Y:.0f}..{bb.max.Y:.0f} z {bb.min.Z:.0f}..{bb.max.Z:.0f}"); fehler += 1
print("   geprüft:", ", ".join(einbau))

print("3) Teile gegeneinander")
namen = list(teile)
for a in range(len(namen)):
    for b in range(a + 1, len(namen)):
        v = (teile[namen[a]] & teile[namen[b]]).volume
        if v > 0.5:
            print(f"   {namen[a]} / {namen[b]}: {v:.0f} mm³"); fehler += 1
print("FERTIG:", "alles frei" if fehler == 0 else f"{fehler} Befunde")
