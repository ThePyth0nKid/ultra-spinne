"""Schraubenliste der Ultra-Spinne, berechnet aus dem Zusammenbau (Bauanleitung, 13.12.2026).

Quelle: modell/teile.json (Lage jedes Teils aus URDF + Rumpf-CAD, gebaut von werkzeug/blender/teile_exportieren.py) und
die Löcher der Teile (Schnitte entlang der lokalen Achsen, wie werkzeug/muttern_loecher.py).

Je Einschmelzmutter (Loch Ø 4,1–4,7) wird die Kette gleichachsiger Löcher anderer Teile gesucht (Achsen parallel,
Abstand < 0,8 mm). Klemmlänge = Weg von der Muttern-Mündung bis zur äußeren Fläche des letzten Durchgangslochs (Kopfauflage;
bei Senkung: Senkungsoberkante, Senkkopf zählt zur Länge). Einschraubtiefe soll ≥ 4 mm sein und darf das Muttern-Loch
nicht durchstoßen. Gewählt wird die längste Normlänge, die beides erfüllt.
Ohne Kette (Servolaschen: das Servonetz hat keine Laschenlöcher) gilt die gemessene Laschendicke 2,57 (QY3240MG, Foto 176)
als Klemmlänge – Herkunft „Servolasche, gemessen“.

Aufruf: python werkzeug/bauanleitung/schrauben.py [ziel.json]   (Standard docs/bauanleitung/schrauben.json)
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

HIER = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HIER / "werkzeug/blender"))
import kinematik  # noqa: E402  (URDF-Vorwärtskinematik, Ruhelage = alle Gelenke 0)
LASCHE = 2.57                                  # QY3240MG, Messschieber 13.12. (Werkstatt-Foto 176)
NORM = [6, 8, 10, 12, 16, 20, 25, 30]          # M3-Längen im üblichen Sortiment
MIN_EIN = 3.6                                  # ≈ 4 mm; unter der Versteifung reicht es nur für 3,7 mm (M3×12, Klemmlänge 8,3)
SCHRITT = 0.2


def loecher(stl):
    """Runde Löcher eines Teils: [{achse, mitte (2D), seg: [(t, d)…]}] in STL-mm."""
    m = trimesh.load(stl)
    if not m.is_watertight:
        print(f"WARNUNG: {Path(stl).name} nicht dicht – offene Lochenden nur aus dem Lochverlauf", file=sys.stderr)
    erg = []
    for ax in range(3):
        lo, hi = m.bounds[0][ax], m.bounds[1][ax]
        spur = []
        for t in np.arange(lo + SCHRITT / 2, hi, SCHRITT):
            o = [0, 0, 0]; o[ax] = t; nr = [0, 0, 0]; nr[ax] = 1
            s = m.section(plane_origin=o, plane_normal=nr)
            if s is None:
                continue
            for e in s.discrete:
                if len(e) < 12:
                    continue
                c = e.mean(0); r = np.linalg.norm(e - c, axis=1)
                if r.std() < 0.06 and 1.3 < r.mean() < 3.2:
                    k = [float(v) for i, v in enumerate(c) if i != ax]
                    for h in spur:
                        if np.hypot(k[0] - h["mitte"][0], k[1] - h["mitte"][1]) < 0.8:
                            h["seg"].append((float(t), 2 * float(r.mean())))
                            break
                    else:
                        spur.append({"achse": ax, "mitte": k, "seg": [(float(t), 2 * float(r.mean()))]})
        erg += [h for h in spur if len(h["seg"]) >= 3]
    for h in erg:
        h["seg"].sort()
        # Welches Ende des Muttern-Abschnitts ist offen (Luft)? Probe: Ring r = 1,8 knapp hinter dem Ende –
        # im Material = zu, sonst offen. Sonst würde ein Sackloch an seinem Boden „geöffnet“ (Femur 13.12.).
        mu = [t for t, d in h["seg"] if art(d) == "mutter"]
        h["offen"] = {}
        if mu and m.is_watertight:                  # contains() ist nur auf dichten Netzen verlässlich
            for name, t in (("t0", min(mu) - 0.4), ("t1", max(mu) + 0.4)):
                pts = []
                for w in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                    q = [h["mitte"][0] + 1.8 * np.cos(w), h["mitte"][1] + 1.8 * np.sin(w)]
                    q.insert(h["achse"], t)
                    pts.append(q)
                h["offen"][name] = not bool(m.contains(np.array(pts)).any())
    return erg


def art(d):
    return "mutter" if 4.1 <= d <= 4.7 else ("durch" if 3.0 <= d <= 3.6 else ("senk" if d > 4.7 else "andere"))


def welt(h, T):
    """Achse (Einheitsvektor) und Punkt auf der Achse (t = 0) in Welt-mm; t-Werte bleiben entlang der Achse gleich."""
    R, tr = T[:3, :3], T[:3, 3] * 1000.0
    p = list(h["mitte"]); p.insert(h["achse"], 0.0)
    a = np.zeros(3); a[h["achse"]] = 1.0
    return R @ a, R @ np.array(p) + tr


def norm_laenge(klemm, tief, tief_mutter):
    """Längste Normlänge mit Einschraubtiefe ≥ min(4, Mutternlänge) und ≤ erlaubte Lochtiefe − 0,3; sonst None."""
    gut = [L for L in NORM if L - klemm >= min(MIN_EIN, tief_mutter - 0.3) and L - klemm <= tief - 0.3]
    return max(gut) if gut else None


def main(ziel):
    d = json.loads((HIER / "modell/teile.json").read_text())
    # teile.json: Lage je Teil RELATIV zu seinem URDF-Link → Weltlage = Linklage (Ruhelage) · Teillage
    lagen = kinematik.link_lagen(kinematik.laden(HIER / "modell/kinematik.json"))
    teile = [t for t in d["teile"] if t.get("datei", "").endswith(".stl")]
    cache = {}
    inst = []
    servos = []                                    # Weltnetze der Servos (für „Servolasche an der Mündung?“)
    for t in teile:
        if t["datei"] not in cache:
            cache[t["datei"]] = loecher(t["datei"])
        T = np.asarray(lagen[t["link"]], dtype=float) @ np.array(t["T"], dtype=float)
        if t.get("rolle") == "servo":            # Servonetz der Vorlage ist nicht geschlossen → lokaler Hüllquader
            M = T.copy(); M[:3, 3] *= 1000.0
            servos.append((np.linalg.inv(M), trimesh.load(t["datei"]).bounds))
        for h in cache[t["datei"]]:
            a, p = welt(h, T)
            inst.append({"teil": t["name"], "h": h, "a": a, "p": p})
    verb = []
    for i in inst:
        mu = [(tt, dd) for tt, dd in i["h"]["seg"] if art(dd) == "mutter"]
        if len(mu) < 3:
            continue
        t0, t1 = mu[0][0], mu[-1][0]
        alle = i["h"]["seg"]
        # Mündung: das Ende des Muttern-Abschnitts, an dem das Loch nicht weitergeht
        unten_weiter = any(tt < t0 - 0.3 for tt, _ in alle)
        o0, o1 = i["h"]["offen"].get("t0"), i["h"]["offen"].get("t1")
        if o1 and not o0:
            mund, raus = t1, 1.0
        elif o0 and not o1:
            mund, raus = t0, -1.0
        else:                                       # beide offen/zu: wie bisher nach dem Lochverlauf
            mund, raus = (t1, 1.0) if unten_weiter else (t0, -1.0)  # raus = Richtung aus dem Loch heraus (in t)
        tief_mutter = t1 - t0 + SCHRITT
        # erlaubte Tiefe: bis zum Ende des ganzen Lochs auf der Innenseite (läuft es als Durchgang weiter, darf die
        # Schraube dort hinein); Mindest-Einschraubtiefe bleibt an der Mutter (≥ 4 mm bzw. Muttern-Länge)
        innen = [tt for tt, _ in alle if (tt < t0 if raus > 0 else tt > t1)]
        tief = (abs((min(innen) if raus > 0 else max(innen)) - mund) + SCHRITT) if innen else tief_mutter
        mund_p = i["p"] + i["a"] * mund
        raus_v = i["a"] * raus
        # liegt direkt vor der Mündung ein Servo (seine Lasche)? Dann darf die Kette um die Laschendicke weiter weg beginnen
        probe = mund_p + raus_v * (LASCHE / 2)
        an_servo = False
        for inv, b in servos:
            q = (inv @ np.append(probe, 1.0))[:3]
            an_servo |= bool(np.all(q > b[0] - 0.3) and np.all(q < b[1] + 0.3))
        luecke = 1.5 + (LASCHE if an_servo else 0.0)
        kette, aussen, senk = [], 0.0, False
        kandidaten = []
        for j in inst:
            if j["teil"] == i["teil"] or abs(np.dot(j["a"], i["a"])) < 0.999:
                continue
            q = j["p"] - mund_p
            if np.linalg.norm(q - np.dot(q, i["a"]) * i["a"]) > 0.8:
                continue
            # Abstände der Lochsegmente von j zur Mündung, gemessen in Raus-Richtung
            werte = [(np.dot(j["p"] + j["a"] * tt - mund_p, raus_v), dd) for tt, dd in j["h"]["seg"]]
            werte = [(w, dd) for w, dd in werte if w > -0.5]
            if not werte or max(w for w, _ in werte) > 25:
                continue
            if not any(art(dd) in ("durch", "senk") for _, dd in werte):
                continue
            kandidaten.append((min(w for w, _ in werte), max(w for w, _ in werte), j["teil"], werte))
        # Kette Lage für Lage: das erste Teil beginnt an der Mündung (Lücke nur für eine Servolasche), jedes weitere
        # schließt an das Ende des vorigen an (Review 13.12.: sonst fiel ein zweites gestapeltes Teil heraus)
        ende = 0.0
        for anfang, schluss, teil, werte in sorted(kandidaten, key=lambda k: k[0]):
            if anfang > ende + (luecke if not kette else 1.5):
                break
            kette.append(teil)
            ende = max(ende, schluss)
            aussen = max(aussen, schluss + SCHRITT / 2)
            senk |= any(art(dd) == "senk" for _, dd in werte)
        if kette and aussen < 1.0:                  # Kette ohne Klemmlänge ist ein Messfehler (Review: rumpf__augen)
            kette, aussen = [], 0.0
            unklar = True
        else:
            unklar = False
        if kette:
            klemm = aussen
            herkunft = "berechnet aus CAD (Lochkette" + (", Servolasche dazwischen)" if an_servo else ")")
        elif an_servo:
            klemm, herkunft = LASCHE, "Servolasche (Laschendicke 2,57 gemessen); Lage aus CAD"
        else:
            klemm, herkunft = None, ("Lochkette ohne Klemmlänge (Netz prüfen)" if unklar else
                                     "Gegenstück im Modell nicht gefunden") + " – am Bau prüfen"
        L = norm_laenge(klemm, tief, tief_mutter) if klemm is not None else None
        verb.append({"mutter_in": i["teil"], "kette": sorted(set(kette)), "servolasche": an_servo,
                     "klemm_mm": round(klemm, 2) if klemm is not None else None,
                     "loch_tief_mm": round(tief, 2), "laenge_mm": L,
                     "kopf": "Senkkopf (DIN 7991)" if senk else "Zylinderkopf (DIN 912)",
                     "herkunft": herkunft if (L or klemm is None) else herkunft + " – keine Normlänge passt, am Bau prüfen",
                     "ort": [round(float(v), 1) for v in mund_p],
                     "raus": [round(float(v), 4) for v in raus_v]})
    # Zwei Teile mit Muttern Rücken an Rücken (z. B. Halter A an Halter A): dieselbe Schraube taucht zweimal auf → einmal zählen
    weg = set()
    for k, v in enumerate(verb):
        for m_, w in enumerate(verb):
            if m_ > k and v["kette"] == [w["mutter_in"]] and w["kette"] == [v["mutter_in"]] \
                    and np.linalg.norm(np.subtract(v["ort"], w["ort"])) < 20 and m_ not in weg and k not in weg:
                weg.add(m_)
    verb = [v for k, v in enumerate(verb) if k not in weg]
    zusammen = {}
    for v in verb:
        k = (v["mutter_in"].split("__")[0], tuple(v["kette"]), v["laenge_mm"], v["kopf"])
        g = zusammen.setdefault(k, {**v, "anzahl": 0, "einzeln": []})
        g["anzahl"] += 1
        g["einzeln"].append({"ort": v["ort"], "raus": v["raus"], "klemm_mm": v["klemm_mm"]})
    liste = sorted(zusammen.values(), key=lambda v: (v["mutter_in"], v["kette"]))
    Path(ziel).parent.mkdir(parents=True, exist_ok=True)
    Path(ziel).write_text(json.dumps({"quelle": "modell/teile.json + Löcher der Teile", "laschendicke_mm": LASCHE,
                                      "normlaengen": NORM, "verbindungen": liste}, ensure_ascii=False, indent=1))
    for v in liste:
        print(f"{v['anzahl']:3d} × M3×{v['laenge_mm']} {v['kopf'][:9]:9s} in {v['mutter_in']:38s} durch {','.join(v['kette']) or '—':45s}"
              f" klemm {v['klemm_mm'] if v['klemm_mm'] is not None else '–'} tief {v['loch_tief_mm']:5.2f} {'(Servo)' if v['servolasche'] else ''}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HIER / "docs/bauanleitung/schrauben.json")
