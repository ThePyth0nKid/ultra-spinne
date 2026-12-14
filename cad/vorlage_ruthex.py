"""Vorlage-Teile H-0996 auf den Standard-Einsatz ruthex GE-M3X5.7 umstellen (Nelson, 14.12.2026).

Die Vorlage hat Einsatzlöcher Ø 4,5 (Femur, Tibia, Grundplatte) und Ø 4,3 (Servohalter). Dieses Skript liest das
Original-STEP, füllt genau diese Löcher und bohrt sie auf Ø 4,0 (ruthex, `cad/einsatz.py`) neu – gleiche Achse,
gleiche Lage, gleiche Tiefe. Andere Löcher (Ø 3,2 / 4,0 / Durchgänge) bleiben unverändert.

Aufruf:  python cad/vorlage_ruthex.py <zielordner> [teil …] [--lochbild 45.6]   Teile: femur tibia motor_bracket base
         --lochbild: Laschen-Längsabstand der Hüftservos in der Grundplatte (Vorlage 48,0; Ergebnis der Lehre Welle 5a).
         Die 24 Laschenlöcher rücken symmetrisch zur Servomitte; je Loch wird die Restwand gemessen (ruthex ≥ 1,6 mm).
Ausgabe: <teil>_ruthex.stl + <teil>_ruthex.json (Lochliste mit Lage, Achse, Tiefe, Warnungen)

Prüfung im Skript: Teil bleibt gültig, Volumen wächst nur um die Ringe, Zahl der Einsatzlöcher vorher = nachher,
kein Loch kürzer als der Einsatz (5,7 mm + 0,5 Luft) – sonst Warnung (Einsatz stünde über).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from build123d import Cylinder, GeomType, Plane, Vector, export_stl, import_step

sys.path.insert(0, str(Path(__file__).resolve().parent))
from einsatz import RUTHEX_M3  # noqa: E402

HIER = Path(__file__).resolve().parent.parent
STEP = HIER / "vorlage/H-0996-Hardware/CAD/step/parts"
VORLAGE_R = {"femur": 2.25, "tibia": 2.25, "base": 2.25, "motor_bracket": 2.15}
MIN_TIEFE = RUTHEX_M3["laenge"] + 0.5


def einsatz_loecher(teil, r_soll):
    """Zylinderflächen mit dem Vorlage-Radius, nach Achse zusammengefasst (OCC teilt Zylinder manchmal in zwei)."""
    loecher = []
    for f in teil.faces():
        if f.geom_type != GeomType.CYLINDER or abs(f.radius - r_soll) > 0.02:
            continue
        ax = f.axis_of_rotation
        d = Vector(ax.direction).normalized()
        o = Vector(ax.position)
        t = [(Vector(v) - o).dot(d) for v in f.vertices()]
        a, b = min(t), max(t)
        mitte0 = o + d * ((a + b) / 2)
        for l in loecher:                                    # gleiche Achse → gleiches Loch
            quer = (mitte0 - l["o"]) - l["d"] * (mitte0 - l["o"]).dot(l["d"])
            if abs(abs(d.dot(l["d"])) - 1) < 1e-6 and quer.length < 0.05:
                ta = [(o + d * x - l["o"]).dot(l["d"]) for x in (a, b)]
                l["a"], l["b"] = min(l["a"], *ta), max(l["b"], *ta)
                break
        else:
            loecher.append({"o": o, "d": d, "a": a, "b": b})
    return loecher


LASCHE_VORLAGE = 48.0       # Längsabstand der Servolaschen-Löcher in der Vorlage-Grundplatte (MG996R)


def laschen_ziele(loecher, lochbild):
    """Paare mit 48,0 mm Abstand (gleiche Achse, Verbindung quer zur Achse) = Laschenlöcher eines Hüftservos.
    Rückgabe: {index: neue Mitte}, beide Löcher symmetrisch zur Servomitte auf `lochbild` mm Abstand."""
    mitten = [l["o"] + l["d"] * ((l["a"] + l["b"]) / 2) for l in loecher]
    ziele = {}
    for i, mi in enumerate(mitten):
        for j, mj in enumerate(mitten):
            if j <= i or abs(abs(loecher[i]["d"].dot(loecher[j]["d"])) - 1) > 1e-6:
                continue
            v = mj - mi
            if abs(v.length - LASCHE_VORLAGE) > 0.1 or abs(v.dot(loecher[i]["d"])) > 0.05:
                continue
            if i in ziele or j in ziele:
                raise SystemExit(f"Loch {i} oder {j} passt zu mehreren Partnern – Paarbildung nicht eindeutig")
            mitte, e = (mi + mj) * 0.5, v.normalized()
            ziele[i], ziele[j] = mitte - e * (lochbild / 2), mitte + e * (lochbild / 2)
    return ziele


def wand_pruefen(voll_stl, neue, r_neu):
    """Kleinste Restwand um jedes neue Loch: Punkte auf der Lochwand (ohne 1,5 mm an Mündung/Grund), Abstand zur
    nächsten Oberfläche des Teils mit gefüllten Löchern."""
    netz = trimesh.load(voll_stl)
    if not netz.is_watertight:
        raise SystemExit("Wandmessung: Netz mit gefüllten Löchern ist nicht dicht, Vorzeichen wäre unzuverlässig")
    ergebnis = []
    for mitte, d, tiefe in neue:
        d = np.array(d) / np.linalg.norm(d)
        a = np.cross(d, [1, 0, 0] if abs(d[0]) < 0.9 else [0, 1, 0]); a /= np.linalg.norm(a)
        b = np.cross(d, a)
        pts = [np.array(mitte) + d * t + r_neu * (math.cos(w) * a + math.sin(w) * b)
               for t in np.linspace(-tiefe / 2 + 1.5, tiefe / 2 - 1.5, 5) for w in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
        ergebnis.append(float(trimesh.proximity.signed_distance(netz, np.array(pts)).min()))
    return ergebnis


def umstellen(name, ziel, lochbild=None):
    teil = import_step(str(STEP / f"{name}.step"))
    r_alt, r_neu = VORLAGE_R[name], RUTHEX_M3["d"] / 2
    v0 = teil.volume
    loecher = einsatz_loecher(teil, r_alt)
    ziele = laschen_ziele(loecher, lochbild) if lochbild else {}
    if lochbild and len(ziele) != 24:                   # 6 Hüftservos × 4 Laschenlöcher, jedes Loch genau einmal
        raise SystemExit(f"{name}: {len(ziele)} statt 24 Laschenlöcher als Paare mit {LASCHE_VORLAGE} mm erkannt")
    liste, warnungen, neue = [], [], []
    voll_teil = teil
    for i, l in enumerate(loecher):
        tiefe = l["b"] - l["a"]
        mitte = l["o"] + l["d"] * ((l["a"] + l["b"]) / 2)
        voll = Plane(origin=mitte, z_dir=l["d"]).location * Cylinder(r_alt + 0.03, tiefe)   # Loch füllen
        voll_teil = voll_teil + voll
        neu_mitte = ziele.get(i, mitte)
        neue.append((neu_mitte, l["d"], tiefe, i in ziele))
    teil = voll_teil
    for neu_mitte, d, tiefe, _ in neue:
        teil = teil - Plane(origin=neu_mitte, z_dir=d).location * Cylinder(r_neu, tiefe + 0.02)
    for l, (neu_mitte, _, tiefe, versetzt) in zip(loecher, neue):
        mitte = neu_mitte
        eintrag = {"mitte": [round(c, 2) for c in mitte], "achse": [round(c, 3) for c in l["d"]],
                   "tiefe_mm": round(tiefe, 2)}
        if versetzt:
            eintrag["lasche"] = True
        if tiefe < MIN_TIEFE:
            eintrag["warnung"] = f"Loch {tiefe:.1f} mm < {MIN_TIEFE:.1f} mm: ruthex (5,7) steht über"
            warnungen.append(eintrag)
        liste.append(eintrag)
    teil = teil.clean()
    nachher = einsatz_loecher(teil, r_neu)
    alt_rest = einsatz_loecher(teil, r_alt)
    ring = sum(math.pi * (r_alt ** 2 - r_neu ** 2) * e["tiefe_mm"] for e in liste)
    pruef = {
        "gueltig": teil.is_valid,
        "loecher_vorher": len(loecher),
        "loecher_ruthex_nachher": len(nachher),
        "alte_loecher_uebrig": len(alt_rest),
        "volumen_plus_mm3": round(teil.volume - v0, 1),
        "volumen_plus_soll_mm3": round(ring, 1),
    }
    ok = (pruef["gueltig"] and pruef["alte_loecher_uebrig"] == 0 and pruef["loecher_ruthex_nachher"] >= len(loecher)
          and abs(pruef["volumen_plus_mm3"] - ring) < 0.15 * ring + 5)
    pruef["ergebnis"] = "ok" if ok and not warnungen else ("warnung" if ok else "FEHLER")
    # Netz: fein, außer es wird undicht. Die Vorlage-Tibia hat zwei Bohrspitzen-Kegel, die OCC bei 0,01/0,1 nicht
    # vernetzt (offene Kanten) → dann 0,05/0,5 (für den Druck reichlich genau).
    stem = f"{name}_ruthex" + (f"_l{str(lochbild).replace('.', '')}" if lochbild else "")
    stl = ziel / f"{stem}.stl"
    for tol, ang in ((0.01, 0.1), (0.05, 0.5)):
        export_stl(teil, str(stl), tolerance=tol, angular_tolerance=ang)
        if trimesh.load(stl).is_watertight:
            break
    pruef["netz"] = {"dicht": bool(trimesh.load(stl).is_watertight), "toleranz_mm": tol}
    if not pruef["netz"]["dicht"]:
        pruef["ergebnis"] = "FEHLER"
    if lochbild:                                         # Restwand um die versetzten Laschenlöcher
        voll_stl = ziel / f".{stem}_voll.stl"
        export_stl(voll_teil, str(voll_stl), tolerance=0.02, angular_tolerance=0.2)
        versetzt = [(tuple(m), tuple(d), t) for m, d, t, v in neue if v]
        waende = wand_pruefen(voll_stl, versetzt, r_neu)
        voll_stl.unlink()
        i_w = 0
        for e in liste:
            if e.get("lasche"):
                e["restwand_mm"] = round(waende[i_w], 2); i_w += 1
        pruef["lochbild_mm"] = lochbild
        pruef["laschen_loecher"] = len(versetzt)
        pruef["restwand_min_mm"] = round(min(waende), 2)
        if min(waende) < RUTHEX_M3["wand"]:
            pruef["ergebnis"] = "FEHLER" if min(waende) < 0.8 else "warnung"
            pruef["restwand_warnung"] = f"Restwand {min(waende):.2f} mm < 1,6 mm (ruthex Mindestwand)"
    (ziel / f"{stem}.json").write_text(json.dumps({"teil": name, "einsatz": "ruthex GE-M3X5.7",
                                                          "loch_d": RUTHEX_M3["d"], "pruefung": pruef,
                                                          "loecher": liste}, ensure_ascii=False, indent=1))
    return pruef


if __name__ == "__main__":
    ziel = Path(sys.argv[1]); ziel.mkdir(parents=True, exist_ok=True)
    args = sys.argv[2:]
    lochbild = None
    if "--lochbild" in args:                             # nur Grundplatte: Laschen-Längsabstand aus der Lehre (Welle 5a)
        k = args.index("--lochbild"); lochbild = float(args[k + 1]); del args[k:k + 2]
    teile = args or list(VORLAGE_R)
    for n in teile:
        print(n, json.dumps(umstellen(n, ziel, lochbild if n == "base" else None), ensure_ascii=False))
