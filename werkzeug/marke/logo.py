"""Logo der Ultra-Spinne aus der echten Konstruktion (14.12.2026).

Grundform = Außenkontur der Grundplatte (Schnitt durch `teile/ruthex/base_ruthex.stl`, 1 mm vereinfacht) mit den sechs
Servofenstern. Vorne = oben im Logo. Der goldene Riss ist das IGOULTRA-Zeichen (Farbe = Riss-COB im 3D-Zwilling,
`werkzeug/blender/materialien.py` GOLD 1.0/0.56/0.10).

Aufruf:  python werkzeug/marke/logo.py <zielordner>      → <variante>_<grund>.svg + varianten.json
Varianten: A Grundplatte · B Platte mit Beinen · C Emblem (Sechseck) · D Facetten-Spinne · E Platte + Wortmarke quer
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh

HIER = Path(__file__).resolve().parents[2]
GOLD = "#FF8F1A"
GRUND = {"dunkel": ("#0B0B0C", "#F4F4F2"), "hell": ("#FFFFFF", "#0B0B0C")}   # (Hintergrund, Zeichen)
SCHRIFT = "Archivo"                                                          # Wortmarke (Google Fonts, width 112, 800)


def kontur():
    m = trimesh.load(HIER / "teile/ruthex/base_ruthex.stl")
    p, _ = m.section(plane_origin=[0, 0, 1], plane_normal=[0, 0, 1]).to_2D()
    big = max(p.polygons_full, key=lambda q: q.area)
    aussen = list(big.exterior.simplify(1.0).coords)
    fenster = [list(i.simplify(1.0).coords) for i in big.interiors
               if 600 < abs(trimesh.path.polygons.Polygon(i).area) < 1200 and len(i.simplify(1.0).coords) <= 9]
    return aussen, fenster


def pfad(punkte, s=1.0, dx=0.0, dy=0.0):
    # SVG-y zeigt nach unten: vorne (+y) soll oben liegen → y spiegeln
    return "M" + " L".join(f"{x * s + dx:.1f},{-y * s + dy:.1f}" for x, y in punkte) + " Z"


def _band(punkte, breiten):
    """Geschlossene Fläche entlang einer Linie mit Gehrung: an jedem Knick laufen beide Kanten auf der Winkelhalbierenden
    zusammen (Abstand w / cos(halber Knickwinkel), gedeckelt bei 3 w) – keine Lücke, kein Absatz."""
    from shapely.geometry import Polygon
    P = np.array(punkte, float)
    links, rechts = [], []
    for i, (pt, w) in enumerate(zip(P, breiten)):
        ns = []
        if i > 0:
            d = P[i] - P[i - 1]; ns.append(np.array([-d[1], d[0]]) / np.linalg.norm(d))
        if i < len(P) - 1:
            d = P[i + 1] - P[i]; ns.append(np.array([-d[1], d[0]]) / np.linalg.norm(d))
        m = sum(ns); m = m / np.linalg.norm(m)
        f = min(w / max(float(np.dot(m, ns[0])), 1e-6), 3 * w)
        links.append(pt + m * f); rechts.append(pt - m * f)
    return Polygon(links + rechts[::-1]).buffer(0)


def riss(x0, y0, y1, breite, zacken=6, s=1.0, ast=True):
    """Riss wie ein echter Sprung: ungleiche Zacken, dick in der Mitte, spitz an den Enden, ein fest angewachsener
    Seitenast. Fester Zufall (Startwert 11) → jedes Mal derselbe Riss. Rückgabe: SVG-Pfad (eine geschlossene Fläche)."""
    rng = np.random.default_rng(11)
    schritte = rng.uniform(0.7, 1.3, zacken); schritte = schritte / schritte.sum() * (y1 - y0)
    ys = np.concatenate([[y0], y0 + np.cumsum(schritte)])
    xs, seite = [x0], 1
    for i in range(1, zacken):
        seite = -seite if rng.random() < 0.8 else seite
        xs.append(x0 + seite * breite * rng.uniform(0.45, 1.0))
    xs.append(x0)
    w = [0.05] + [breite * 0.32 * math.sin(math.pi * i / zacken) ** 0.6 + 0.6 for i in range(1, zacken)] + [0.05]
    form = _band(list(zip(xs, ys)), w)
    if ast:
        i = 2; bx, by = xs[i], ys[i]
        r = 1 if bx < x0 else -1
        L = (y1 - y0) * 0.2
        form = form.union(_band([(bx, by), (bx + r * L * 0.5, by + L * 0.35), (bx + r * L, by + L * 0.3)],
                                [w[i] * 0.8, w[i] * 0.45, 0.05]))
    geo = [form] if form.geom_type == "Polygon" else list(form.geoms)
    return " ".join("M" + " L".join(f"{x * s:.2f},{y * s:.2f}" for x, y in g.exterior.coords) + " Z" for g in geo)


def beine(farbe, staerke=17):
    """Draufsicht im Stand: Coxa+Femur entlang des Arms, Tibia knickt nach vorn/hinten. Ecken spitz (miter)."""
    arme = [((88.7, 0), (1, 0), 0), ((69.9, 94.5), (1, 1), 28), ((69.7, -95.1), (1, -1), -28)]
    teile = []
    for sx in (1, -1):
        for (ax, ay), (dx, dy), knick in arme:
            n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
            k = (ax + dx * 40, ay + dy * 40)
            w = math.atan2(dy, dx) + math.radians(knick)
            f = (k[0] + math.cos(w) * 56, k[1] + math.sin(w) * 56)
            pts = [(ax - dx * 4, ay - dy * 4), k, f]
            pts = [(sx * x, -y) for x, y in pts]
            teile.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{farbe}" '
                         f'stroke-width="{staerke}" stroke-linejoin="miter" stroke-miterlimit="6" stroke-linecap="butt"/>')
    return "".join(teile)


def svg(inhalt, vb, bg):
    x, y, w, h = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>{inhalt}</svg>')


def wortmarke(x, y, groesse, farbe, anker="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anker}" font-family="{SCHRIFT}, Arial Black, sans-serif" '
            f'font-weight="800" font-stretch="112%" font-size="{groesse}" letter-spacing="1" fill="{farbe}">'
            f'ULTRA<tspan fill="{GOLD}">-</tspan>SPINNE</text>')


def varianten():
    aussen, fenster = kontur()
    platte = pfad(aussen) + " " + " ".join(pfad(f) for f in fenster)
    r = riss(0, -60, 60, 11)
    aus = {}
    for g, (bg, ink) in GRUND.items():
        A = f'<path d="{platte}" fill="{ink}" fill-rule="evenodd"/><path d="{r}" fill="{GOLD}"/>'
        aus[("A", g)] = svg(A, (-125, -125, 250, 250), bg)
        B = beine(ink) + A
        aus[("B", g)] = svg(B, (-200, -200, 400, 400), bg)
        sechseck = " ".join(f"{195 * math.cos(math.radians(90 + 60 * i)):.1f},{195 * math.sin(math.radians(90 + 60 * i)):.1f}"
                            for i in range(6))
        C = (f'<polygon points="{sechseck}" fill="none" stroke="{ink}" stroke-width="12" stroke-linejoin="miter"/>'
             f'<g transform="scale(0.72)">{beine(ink, 15)}<path d="{platte}" fill="{ink}" fill-rule="evenodd"/></g>'
             f'<path d="{riss(0, -232, 232, 20)}" fill="{GOLD}"/>')
        aus[("C", g)] = svg(C, (-235, -235, 470, 470), bg)
        # D: abstrakt – Vorderkörper + Hinterleib als Facetten-Sechsecke, Beine als Knickstriche
        def hexa(cx, cy, rx, ry):
            return " ".join(f"{cx + rx * math.cos(math.radians(60 * i)):.1f},{cy + ry * math.sin(math.radians(60 * i)):.1f}"
                            for i in range(6))
        D = (beine(ink, 14) + f'<polygon points="{hexa(0, -40, 46, 58)}" fill="{ink}"/>'
             f'<polygon points="{hexa(0, 62, 58, 70)}" fill="{ink}"/><path d="{riss(0, 0, 124, 9)}" fill="{GOLD}"/>')
        aus[("D", g)] = svg(D, (-215, -215, 430, 430), bg)
        E = (f'<g transform="translate(0,0) scale(0.62)">{beine(ink)}<path d="{platte}" fill="{ink}" fill-rule="evenodd"/>'
             f'<path d="{r}" fill="{GOLD}"/></g>' + wortmarke(125, 26, 78, ink, "start"))
        aus[("E", g)] = svg(E, (-135, -135, 1000, 270), bg)
    return aus


if __name__ == "__main__":
    ziel = Path(sys.argv[1]); ziel.mkdir(parents=True, exist_ok=True)
    liste = []
    for (v, g), s in varianten().items():
        (ziel / f"{v}_{g}.svg").write_text(s)
        liste.append(f"{v}_{g}.svg")
    (ziel / "varianten.json").write_text(json.dumps(liste))
    print(len(liste), "SVG nach", ziel)
