"""Füllt werkzeug/ansicht_vorlage.html mit Modellen und Maßen -> fertige Seite.
Aufruf: python werkzeug/ansicht_bauen.py <ordner_mit_glbs> <ziel.html>
erwartet: spinne3.glb (nur Beine), rumpf.glb, fuss.glb, rumpf/rumpf_teile.json, rumpf/druckzeiten.json (optional)
"""
import base64, json, sys, trimesh
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))
import ultra_fuss_v2 as f
d = Path(sys.argv[1]); ziel = sys.argv[2]
b64 = lambda p: base64.b64encode(open(d / p, "rb").read()).decode()
m = f.masse(3.5); s = trimesh.load(d / "spinne3.glb"); b = s.bounds
expl = {"tibia": [0, 34, 0], "halter_links": [-26, 0, 0], "halter_rechts": [26, 0, 0], "schalter": [-13, 6, 0],
        "rahmen": [0, -30, 0], "stange": [0, -12, 26], "stift_tibia": [-46, 6, 0],
        "stift_bruecke_1": [46, -6, 0], "stift_bruecke_2": [46, -6, 0]}
h = open(Path(__file__).parent / "ansicht_vorlage.html").read()
h = h.replace("__FUSS__ mm", f"{f.T_SPITZE - m['polster_u']:.1f}".replace(".", ",") + " mm")
for k, v in {"__SPANNE__": f"{b[1][0]-b[0][0]:.0f} × {b[1][1]-b[0][1]:.0f} mm", "__HOEHE__": f"{b[1][2]:.0f}",
             "__BODEN__": "115", "__STANGE__": f"{m['stange']}".replace(".", ","), "__GTEXT__": "3,5", "__GJS__": "3.5", "__FREI__": "5,0",
             "__EXPLOSION__": json.dumps(expl)}.items():
    h = h.replace(k, v)
h = h.replace('"__FUSS__"', f'"{b64("fuss.glb")}"').replace('"__GLB__"', f'"{b64("spinne3.glb")}"')
h = h.replace('"__RUMPF__"', f'"{b64("rumpf.glb")}"')
info = json.load(open(d / "rumpf/rumpf_teile.json"))
zeiten = json.load(open(d / "rumpf/druckzeiten.json")) if (d / "rumpf/druckzeiten.json").exists() else {}
NAMEN = {"deck": "Jetson-Deck", "huelsen": "4 Hülsen", "kinn": "Kinn (GoPro)", "kopfhaube": "Kopfhaube",
         "vorderkoerper": "Vorderkörper", "hinterleib": "Hinterleib", "bauchplatte": "Bauchplatte"}
zeilen = []
for n, t in NAMEN.items():
    i = info[n]; mm = " × ".join(f"{v:.0f}" for v in i["druck_mm"])
    z = f" · {zeiten[n]}" if n in zeiten else ""
    zeilen.append(f'<li style="justify-content:space-between"><span>{t}</span><span style="font:12px var(--f-mono);color:var(--muted);text-align:right">{mm} mm · {i["gramm_petg"]:.0f} g{z}</span></li>')
gesamt = sum(info[n]["gramm_petg"] for n in NAMEN)
zeilen.append(f'<li style="justify-content:space-between;border-top:1px solid var(--line);padding-top:6px"><b>Summe</b><span style="font:12px var(--f-mono)">≈ {gesamt:.0f} g PETG</span></li>')
h = h.replace("__RUMPF_LISTE__", "\n".join(zeilen))
rest = [t for t in ("__GLB__", "__FUSS__", "__RUMPF__", "__RUMPF_LISTE__", "__STANGE__", "__EXPLOSION__") if t in h]
assert not rest, rest
open(ziel, "w").write(h); print(len(h) // 1024, "KB ->", ziel)
