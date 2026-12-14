"""Schraubenkette des Jetson-Decks aus dem Zusammenbau (14.12.2026) → Einträge in docs/bauanleitung/schrauben.json.

Kette je Ecke, von oben: M3-Zylinderschraube → Deck (Kopf in der Senkung) → Hülse → obere Versteifung (Senkung Ø 5,66,
Ø 3,25 durch; dort saß vorher ihre eigene M3×10) → ruthex-Einsatz der Grundplatte (Loch Ø 4,0, 8 mm tief).
Gemessen im Zwilling (modell/teile.json, Ruhelage) mit Strahlen entlang der Achse:
  Kopfauflage = Senkungsgrund im Deck (Strahl r = 2,9 mm, innerhalb der Senkung Ø 9,5, außerhalb des Lochs Ø 5,0)
  Mündung     = Oberseite der Grundplatte neben dem Einsatzloch (Strahl r = 2,6 mm)
  Durchgang   = auf dem Schaft (r ≤ 1,5) darf zwischen Kopf und Mündung KEIN Teil getroffen werden
Länge = kürzeste Normlänge mit ≥ 4 mm im Einsatz und ≤ Lochtiefe − 0,3.

Aufruf: .cad/bin/python werkzeug/bauanleitung/deck_kette.py      (nach schrauben.py; hängt an schrauben.json an)
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

HIER = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HIER / "werkzeug/blender"))
sys.path.insert(0, str(HIER / "cad"))
import kinematik  # noqa: E402

NORM = [20, 25, 30, 35, 40]
LOCH_TIEF = 8.0                     # ruthex-Loch in der Grundplatte (teile/ruthex/base_ruthex.json)
MIN_EIN = 4.0
VERSATZ_Y = 1.42                    # Rumpf-CAD-Rahmen → Zwilling (docs/3d_zwilling.md, Fund 1)


def welt_netze():
    d = json.loads((HIER / "modell/teile.json").read_text())
    lagen = kinematik.link_lagen(kinematik.laden(HIER / "modell/kinematik.json"))
    netze = {}
    for t in d["teile"]:
        if not t.get("datei", "").endswith(".stl"):
            continue
        T = np.asarray(lagen[t["link"]], dtype=float) @ np.array(t["T"], dtype=float)
        M = T.copy(); M[:3, 3] *= 1000.0
        m = trimesh.load(t["datei"]); m.apply_transform(M)
        netze[t["name"]] = m
    return netze


def treffer(m, o, a=np.array([0.0, 0.0, -1.0])):
    loc, _, _ = m.ray.intersects_location([o], [a], multiple_hits=True)
    return sorted(float(p[2]) for p in loc)


def ring(m, x, y, r, n=12):
    return [z for w in np.linspace(0, 2 * np.pi, n, endpoint=False)
            for z in treffer(m, np.array([x + r * np.cos(w), y + r * np.sin(w), 200.0]))]


def main():
    import ultra_rumpf
    N = welt_netze()
    deck, base = N["rumpf__deck"], N["base__base"]
    einzeln, bericht = [], []
    for x, y in ultra_rumpf.BEIN_P:
        yw = y + VERSATZ_Y
        kopf = max(ring(deck, x, yw, 2.9))                 # oberste Fläche in der Senkung = Senkungsgrund
        muendung = max(ring(base, x, yw, 2.6))            # Oberseite der Grundplatte am Einsatzloch
        im_weg = sorted({n for n, m in N.items() if n not in ("rumpf__huelsen",)
                         for r in (0.0, 1.5) for z in ring(m, x, yw, r, 8) if muendung + 0.05 < z < kopf - 0.05})
        klemm = kopf - muendung
        L = next((n for n in NORM if n - klemm >= MIN_EIN and n - klemm <= LOCH_TIEF - 0.3), None)
        bericht.append({"ecke": [round(x, 2), round(yw, 2)], "kopf_z": round(kopf, 2), "muendung_z": round(muendung, 2),
                        "klemm_mm": round(klemm, 2), "laenge_mm": L, "im_weg": im_weg})
        einzeln.append({"ort": [round(x, 1), round(yw, 1), round(muendung, 1)], "raus": [0.0, 0.0, 1.0],
                        "klemm_mm": round(klemm, 2)})
        print(f"Ecke ({x:+.2f} | {yw:+.2f}): Kopf z {kopf:.2f}, Grundplatte z {muendung:.2f}, Klemmlänge {klemm:.2f} "
              f"→ M3×{L}, im Weg: {im_weg or 'nichts'}")
    ziel = HIER / "docs/bauanleitung/schrauben.json"
    s = json.loads(ziel.read_text())
    s["verbindungen"] = [v for v in s["verbindungen"] if v.get("herkunft", "").find("deck_kette") < 0]
    Ls = {b["laenge_mm"] for b in bericht}
    s["verbindungen"].append({
        "mutter_in": "base__base", "kette": ["top_stiffeners__top_stiffeners", "rumpf__huelsen", "rumpf__deck"],
        "servolasche": False, "klemm_mm": round(float(np.mean([b["klemm_mm"] for b in bericht])), 2), "loch_tief_mm": LOCH_TIEF,
        "laenge_mm": Ls.pop() if len(Ls) == 1 else None, "kopf": "Zylinderkopf (DIN 912)",
        "herkunft": "deck_kette.py: Strahlen durch den Zwilling (Kopf in der Deck-Senkung bis ruthex-Einsatz der Grundplatte)",
        "anzahl": len(einzeln), "einzeln": einzeln, "ort": einzeln[0]["ort"], "raus": [0.0, 0.0, 1.0]})
    ziel.write_text(json.dumps(s, ensure_ascii=False, indent=1))
    (HIER / "docs/bauanleitung/deck_kette.json").write_text(json.dumps(bericht, ensure_ascii=False, indent=1))
    if any(b["im_weg"] for b in bericht):
        raise SystemExit("ABBRUCH: Ein Teil liegt im Weg der Deck-Schraube")


if __name__ == "__main__":
    main()
