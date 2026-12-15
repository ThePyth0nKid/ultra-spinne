"""Prüfstand: Überschneidungen zwischen allen Teilen des Zwillings, mit wählbarem Servo-Modell.

Zerlegt jedes Teil in Weltlage in Voxel (Würfel, Kante PITCH mm) und zählt gemeinsame Voxel je Teilpaar.
Vergleicht den Vorlage-Platzhalter MG996R mit unserem QY3240MG (cad/servo_qy3240.py): Was mit MG996R frei ist und mit
QY3240MG überschneidet, ist ein Fund. Ruhelage aus modell/teile.json.

Aufruf: python werkzeug/pruefstand.py [--pitch 0.4] [--bericht docs/pruefung/pruefstand_ruhe.json]
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import trimesh

HIER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HIER / "cad"))
sys.path.insert(0, str(HIER / "werkzeug/blender"))
import kinematik  # noqa: E402

argv = sys.argv[1:]
PITCH = float(argv[argv.index("--pitch") + 1]) if "--pitch" in argv else 0.4
BERICHT = Path(argv[argv.index("--bericht") + 1]) if "--bericht" in argv else None


def voxel(mesh, T):
    m = mesh.copy()
    T = np.array(T, dtype=float).copy()
    T[:3, 3] *= 1000.0                      # Lagen in m, Netze in mm
    m.apply_transform(T)
    v = m.voxelized(PITCH)
    try:
        v = v.fill()
    except Exception:
        pass
    pts = np.round(v.points / PITCH).astype(np.int64)
    return set(map(tuple, pts)), m.bounds


def bein(name):
    return name.split("_")[1] if name.startswith("leg_") else "körper"


def main():
    d = json.load(open(HIER / "modell/teile.json"))
    kin = kinematik.laden(HIER / "modell/kinematik.json")
    lagen = kinematik.link_lagen(kin)
    for t in d["teile"]:
        t["T"] = (lagen[t["link"]] @ np.asarray(t["T"])).tolist()
    from servo_qy3240 import servo
    from build123d import export_stl
    qy_pfad = HIER / "modell/teile/qy3240mg.stl"
    qy_pfad.parent.mkdir(exist_ok=True)
    export_stl(servo(), str(qy_pfad))
    netze = {}

    def netz(p):
        if p not in netze:
            netze[p] = trimesh.load(p, force="mesh")
        return netze[p]

    teile = [t for t in d["teile"] if "riss" not in t["name"] and "linse" not in t["name"]]
    andere, servos = [], []
    for t in teile:
        (servos if t["datei"].endswith("MG996R.stl") else andere).append(t)
    vox_andere = {}
    for t in andere:
        vox_andere[t["name"]] = voxel(netz(t["datei"]), t["T"])
    ergebnis = []
    for s in servos:
        for art, pfad in (("MG996R", s["datei"]), ("QY3240MG", str(qy_pfad))):
            vs, bs = voxel(netz(pfad), s["T"])
            for n, (va, ba) in vox_andere.items():
                if (bs[1] < ba[0] - 1).any() or (ba[1] < bs[0] - 1).any():
                    continue
                k = len(vs & va)
                if k:
                    ergebnis.append({"servo": s["name"], "modell": art, "teil": n, "voxel": k,
                                     "mm3": round(k * PITCH ** 3, 1)})
    # Vergleich je Paar
    paare = defaultdict(dict)
    for e in ergebnis:
        paare[(e["servo"], e["teil"])][e["modell"]] = e["mm3"]
    funde = []
    for (s, n), w in sorted(paare.items()):
        mg, qy = w.get("MG996R", 0.0), w.get("QY3240MG", 0.0)
        funde.append({"servo": s, "teil": n, "mg996r_mm3": mg, "qy3240mg_mm3": qy, "neu": qy > mg + 2 * PITCH ** 3 * 10})
    neu = [f for f in funde if f["neu"]]
    print(f"Paare mit Berührung: {len(funde)}, davon NEU mit QY3240MG: {len(neu)} (Pitch {PITCH} mm)")
    zus = defaultdict(list)
    for f in funde:
        teil = f["teil"].split("__")[-1]
        rolle = f["servo"].split("_")[2] if f["servo"].startswith("leg_") else f["servo"]
        zus[(rolle, teil)].append((f["mg996r_mm3"], f["qy3240mg_mm3"]))
    print(f"{'Servo':8} {'Teil':28} {'n':>3} {'MG996R mm³':>11} {'QY3240MG mm³':>13}")
    for (rolle, teil), w in sorted(zus.items()):
        mg = np.mean([a for a, _ in w]); qy = np.mean([b for _, b in w])
        print(f"{rolle:8} {teil:28} {len(w):3d} {mg:11.1f} {qy:13.1f}")
    if BERICHT:
        BERICHT.parent.mkdir(parents=True, exist_ok=True)
        BERICHT.write_text(json.dumps({"pitch_mm": PITCH, "funde": funde}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
