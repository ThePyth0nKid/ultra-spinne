"""Bodendicke eines Druckteils: Strahlen von unten (Raster 0,25 mm). Wo über dem Bett (oder über einer flachen Fuge
bis 1 mm) eine Tasche liegt, ist der erste Austritt die Wand darunter. Einzelne Streifschüsse an senkrechten Kanten
zählen nicht: eine dünne Stelle muss auch an allen 8 Nachbarpunkten dünn sein.
Aufruf: python werkzeug/boden_dicke.py <teil.stl> [grenze=1.2]
Exit 0 = in Ordnung, 1 = mehr als 1 mm² dünner als die Grenze, 2 = keine Taschen gefunden (nicht anwendbar, Lage prüfen)."""
import sys

import numpy as np
import trimesh


def main(pfad, grenze=1.2):
    m = trimesh.load(pfad, force="mesh")
    lo, hi = m.bounds
    gx, gy = np.arange(lo[0] + .3, hi[0] - .3, 0.25), np.arange(lo[1] + .3, hi[1] - .3, 0.25)
    xs, ys = np.meshgrid(gx, gy)
    o = np.c_[xs.ravel(), ys.ravel(), np.full(xs.size, lo[2] - 1)]
    ort, ray, _ = m.ray.intersects_location(o, np.tile([0, 0, 1.0], (len(o), 1)), multiple_hits=True)
    dick = np.full(xs.size, np.inf)
    for r in np.unique(ray):
        z = np.sort(ort[ray == r][:, 2])
        z = z[np.r_[True, np.diff(z) > 1e-4]]
        if len(z) >= 2 and z[0] < lo[2] + 1.0 and z[1] < hi[2] - 0.3:
            dick[r] = z[1] - z[0]
    d = dick.reshape(xs.shape)
    if not np.isfinite(d).any():
        print("keine Taschen über dem Bett gefunden – nicht anwendbar, Lage prüfen")
        return 2
    # Nachbarn ohne Tasche (inf) zählen als dünn-neutral: am Taschenrand nicht verdecken
    rand = np.pad(np.where(np.isfinite(d), d, -np.inf), 1, mode="edge")
    nachbar_max = np.full(d.shape, -np.inf)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            nachbar_max = np.maximum(nachbar_max, rand[dy:dy + d.shape[0], dx:dx + d.shape[1]])
    endlich = np.pad(np.isfinite(d), 1).astype(int)
    taschen_nachbarn = sum(endlich[dy:dy + d.shape[0], dx:dx + d.shape[1]] for dy in (0, 1, 2) for dx in (0, 1, 2)) - 1
    echt = np.isfinite(d) & (nachbar_max < grenze) & (taschen_nachbarn >= 5)   # Einzelpunkt am Taschenrand = Streifschuss
    flaeche = echt.sum() * 0.0625
    print(f"dünnster Boden (flächig) {np.where(echt, nachbar_max, np.inf).min() if echt.any() else d[np.isfinite(d)].min():.2f} mm; "
          f"Fläche unter {grenze} mm: {flaeche:.1f} mm²")
    for iy, ix in list(zip(*np.nonzero(echt)))[:8]:
        print(f"   {d[iy, ix]:.2f} mm bei x {xs[iy, ix]:.1f} y {ys[iy, ix]:.1f}")
    return 1 if flaeche > 1.0 else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.2))
