"""Einschmelzmuttern-Löcher eines STL finden: je Loch Mündung (mm) + Richtung ins Teil.
Ein Loch zählt als Mutter-Loch, wenn sein Durchmesser zwischen 4,1 und 4,7 liegt (Vorlage: 4,3 / 4,5).
Aufruf: python werkzeug/muttern_loecher.py teil.stl [...]  → JSON auf stdout {datei: [[x,y,z,ax,ay,az], …]}"""
import json
import sys

import numpy as np
import trimesh

SCHRITT = 0.25


def muttern(pfad):
    m = trimesh.load(pfad)
    erg = []
    for ax in range(3):
        lo, hi = m.bounds[0][ax], m.bounds[1][ax]
        spur = {}
        for z in np.arange(lo + 0.1, hi, SCHRITT):
            o = [0, 0, 0]; o[ax] = z; nr = [0, 0, 0]; nr[ax] = 1
            s = m.section(plane_origin=o, plane_normal=nr)
            if s is None:
                continue
            for e in s.discrete:
                if len(e) < 12:
                    continue
                c = e.mean(0); r = np.linalg.norm(e - c, axis=1)
                if r.std() < 0.05 and 1.2 < r.mean() < 3.0:
                    k = tuple(round(float(v), 1) for i, v in enumerate(c) if i != ax)
                    spur.setdefault(k, []).append((float(z), 2 * float(r.mean())))
        gruppen = []                                   # nahe Mitten (< 1 mm) zu einem Loch zusammenfassen
        for k, v in spur.items():
            for g in gruppen:
                if np.hypot(k[0] - g[0][0], k[1] - g[0][1]) < 1.0:
                    g[1].extend(v)
                    break
            else:
                gruppen.append([k, list(v)])
        for k, v in gruppen:
            v.sort()
            zs = [z for z, d in v if 4.1 <= d <= 4.7]
            if len(zs) < 3:
                continue
            z0, z1 = min(zs), max(zs)

            def offen(z):                              # Ring auf r = 2,0 hinter dem Ende: leer = offen; Material = Boden
                pts = []                               # oder Verengung (auf der Achse läge man im dünneren Loch)
                for w in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                    q = [k[0] + 2.0 * np.cos(w), k[1] + 2.0 * np.sin(w)]; q.insert(ax, z)
                    pts.append(q)
                return not m.contains(pts).any()
            unten, oben = offen(z0 - 0.6), offen(z1 + 0.6)
            if oben and not unten:
                mund, richtung = z1 + 0.1, -1
            elif unten and not oben:
                mund, richtung = z0 - 0.1, 1
            else:                                      # beide offen (Durchgang) oder unklar: kürzere Seite zur Oberfläche
                mund, richtung = (z1 + 0.1, -1) if (m.bounds[1][ax] - z1) <= (z0 - m.bounds[0][ax]) else (z0 - 0.1, 1)
            p = [round(float(x), 2) for x in k]; p.insert(ax, round(mund, 2))
            a = [0, 0, 0]; a[ax] = richtung
            erg.append(p + a)
    return erg


if __name__ == "__main__":
    print(json.dumps({p: muttern(p) for p in sys.argv[1:]}))
