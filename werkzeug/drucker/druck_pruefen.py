"""Druck-Prüfung: Pflicht vor jedem Druck (Lehre aus Welle 2, 28.11.2026).

Welle 2 ist gescheitert, weil Teile frei schwebende Flächen hatten und die Stützen aus waren:
Fußschalen mit 12–16 mm breiten Taschendecken in der Luft, Clips hochkant auf 43 mm² mit Stegen in der Luft.
Dieses Skript findet genau das, bevor ein Gramm Filament fließt.

  python werkzeug/drucker/druck_pruefen.py <datei.gcode.3mf>   # Teile AUS der Druckdatei (so, wie gedruckt wird) + Einstellungen
  python werkzeug/drucker/druck_pruefen.py <ordner mit STL>     # Vorab: nur die Teile, z = oben

Je Teil:
  Netz       muss geschlossen sein (wasserdicht, Volumen > 0), sonst rot: kaputte Normalen verstecken Überhänge.
  Überhang   Flächen steiler als 45° nach unten, nicht am Bett (Fasen, die unter 1 mm Höhe enden, zählen nicht).
             Waagrechte Stücke sind Brücken. Spannweite = kurze Seite; bei langen Streifen (Seiten > 1 : 3) die lange Seite,
             weil ein Steg, der nur an den Enden aufliegt, über die volle Länge frei ist (lieber zu streng).
             grün ≤ 5 mm · gelb ≤ 10 mm (geht, Unterseite rau) · rot breiter, oder Überhang > 60° und > 15 mm²
  Stand      Auflage A und Höhe H. rot: A < 10 mm², oder A < 60 mm² und H > 12 mm · gelb (Brim nötig): H / √A > 2
Mit .gcode.3mf zusätzlich: nur Drehung um z (keine Kippung/Skalierung im Slicer) · Stützen an, wenn ein Teil rot ist,
und nicht nur vom Bett, wenn Decken über Teilmaterial liegen · Leerfahrten über Wände vermeiden an · echter Brim, wenn ein
Teil gelb steht · höchstens 6 Teile je Platte.

Ergebnis: Tabelle, Bild <name>.pruefung.png (rot = Problemflächen), <name>.pruefung.json mit Prüfsumme der Druckdatei.
drucken.py startet nur bei GRÜN oder GELB und nur, wenn die Prüfsumme passt. Exit 1 bei rot.
"""
import hashlib
import json
import math
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

try:                        # drucken.py braucht nur freigegeben(): läuft auch ohne numpy/trimesh
    import numpy as np
    import trimesh
except ImportError:
    np = trimesh = None

UEBERHANG_NZ = -0.72        # Normale steiler als 45° nach unten (exakt 45° = −0,707 ist erlaubt)
STEIL_NZ = -0.87            # mehr als 60° aus der Senkrechten: braucht Stütze (Bambu-Standard 30° über waagrecht)
BETT_NAH = 1.0              # Fasen, die unter 1 mm Höhe enden, druckt die erste Schicht mit
WAAGRECHT_NZ = -0.98
BETT_TOL = 0.3
MIN_FLAECHE = 4.0           # kleinere Stücke (Lochdecken, Facetten) zählen nicht
BRUECKE_GRUEN, BRUECKE_GELB = 5.0, 10.0
STREIFEN = 3.0              # Seitenverhältnis, ab dem die lange Seite als Spannweite gilt
SCHRAEG_ROT = 15.0
MIN_AUFLAGE = 10.0
STAND_A_ROT, STAND_H_ROT, STAND_SCHLANK = 60.0, 12.0, 2.0
MAX_TEILE = 6
BRIM_ARTEN = {"auto_brim", "outer_only", "inner_only", "outer_and_inner"}
STUFE = {"gruen": 0, "gelb": 1, "rot": 2}
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
      "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"}


def schlimmer(a, b):
    return a if STUFE[a] >= STUFE[b] else b


def regionen(m, maske):
    """Zusammenhängende Flächenstücke (über gemeinsame Kanten) unter den markierten Dreiecken."""
    idx = np.nonzero(maske)[0]
    if len(idx) == 0:
        return []
    erlaubt = set(idx.tolist())
    kanten = [(a, b) for a, b in m.face_adjacency if a in erlaubt and b in erlaubt]
    gruppen = trimesh.graph.connected_components(kanten, nodes=idx, min_len=1)
    return [np.asarray(g) for g in gruppen]


def spannweite(m, faces):
    """Freie Spannweite einer waagrechten Fläche (Draufsicht), im Zweifel zu groß."""
    pts = m.vertices[np.unique(m.faces[faces])][:, :2]
    if len(pts) < 3:
        return 0.0
    try:
        _, ext = trimesh.bounds.oriented_bounds_2D(pts)
    except Exception:
        ext = pts.max(0) - pts.min(0)
    kurz, lang = float(min(ext)), float(max(ext))
    return lang if kurz > 0 and lang / kurz > STREIFEN else kurz


def teil_pruefen(m, name):
    funde, stufe, rote_faces = [], "gruen", []
    if not m.is_watertight or m.volume <= 0:
        funde.append({"stufe": "rot", "text": f"Netz nicht geschlossen oder umgedreht (wasserdicht: {m.is_watertight}, "
                                               f"Volumen {m.volume:.0f}) – Prüfung nicht verlässlich"})
        stufe = "rot"
    zmin = m.bounds[0][2]
    n, a, c = m.face_normals, m.area_faces, m.triangles_center
    am_bett = c[:, 2] < zmin + BETT_TOL
    bett = (n[:, 2] < WAAGRECHT_NZ) & am_bett
    ueber = (n[:, 2] < UEBERHANG_NZ) & ~am_bett
    hoehe = float(m.extents[2])
    auflage = float(a[bett].sum())
    for g in regionen(m, ueber):
        fl = float(a[g].sum())
        if fl < MIN_FLAECHE or float(c[g, 2].max() - zmin) < BETT_NAH:
            continue
        z = float(c[g, 2].mean() - zmin)
        nz = float(np.average(n[g, 2], weights=a[g]))
        if nz < WAAGRECHT_NZ:
            sp = spannweite(m, g)
            s = "gruen" if sp <= BRUECKE_GRUEN else "gelb" if sp <= BRUECKE_GELB else "rot"
            text = f"Brücke {sp:.1f} mm frei, {fl:.0f} mm² in {z:.1f} mm Höhe"
        else:
            steil = nz < STEIL_NZ
            s = ("rot" if steil else "gelb") if fl > SCHRAEG_ROT else ("gelb" if steil else "gruen")
            text = f"{'steiler' if steil else 'schräger'} Überhang {fl:.0f} mm² in {z:.1f} mm Höhe"
        if s != "gruen":
            funde.append({"stufe": s, "text": text})
            if s == "rot":
                rote_faces.extend(g.tolist())
        stufe = schlimmer(stufe, s)
    stand = "gruen"
    if auflage < MIN_AUFLAGE or (auflage < STAND_A_ROT and hoehe > STAND_H_ROT):
        stand = "rot"
        funde.append({"stufe": "rot", "text": f"steht kipplig: {auflage:.0f} mm² Auflage, {hoehe:.1f} mm hoch – flach legen"})
    elif hoehe / math.sqrt(auflage) > STAND_SCHLANK:
        stand = "gelb"
        funde.append({"stufe": "gelb", "text": f"schlank: {auflage:.0f} mm² Auflage, {hoehe:.1f} mm hoch – Brim nötig"})
    return {"teil": name, "stufe": schlimmer(stufe, stand), "stand": stand, "auflage_mm2": round(auflage),
            "hoehe_mm": round(hoehe, 1), "funde": funde}, m, rote_faces


# ---------- .3mf lesen ----------
def matrix(text):
    """3MF-Transform (12 Zahlen, Zeilenvektoren) -> 4×4 für Spaltenvektoren."""
    v = [float(x) for x in (text or "1 0 0 0 1 0 0 0 1 0 0 0").split()]
    M = np.eye(4)
    M[:3, :3] = np.array(v[:9]).reshape(3, 3).T
    M[:3, 3] = v[9:12]
    return M


def netz(z, pfad, oid):
    wurzel = ET.fromstring(z.read(pfad.lstrip("/")))
    for o in wurzel.iterfind(".//m:object", NS):
        if o.get("id") == oid:
            mesh = o.find("m:mesh", NS)
            if mesh is None:
                break
            v = np.array([[float(e.get(k)) for k in "xyz"] for e in mesh.iterfind("m:vertices/m:vertex", NS)])
            f = np.array([[int(e.get(k)) for k in ("v1", "v2", "v3")] for e in mesh.iterfind("m:triangles/m:triangle", NS)])
            return v, f
    raise SystemExit(f"Netz {oid} in {pfad} nicht gefunden")


def teile_aus_3mf(z):
    """Jedes gedruckte Objekt mit allen Transformationen, so wie es auf der Platte liegt. Meldet Kippung/Skalierung."""
    haupt = ET.fromstring(z.read("3D/3dmodel.model"))
    objekte = {o.get("id"): o for o in haupt.iterfind(".//m:resources/m:object", NS)}
    namen = {}
    ms = ET.fromstring(z.read("Metadata/model_settings.config"))
    for o in ms.iterfind("object"):
        for md in o.iterfind("metadata"):
            if md.get("key") == "name":
                namen[o.get("id")] = Path(md.get("value")).stem
    teile, warnungen = [], []
    for item in haupt.iterfind(".//m:build/m:item", NS):
        if item.get("printable", "1") == "0":
            continue
        oid = item.get("objectid")
        T = matrix(item.get("transform"))
        R = T[:3, :3]
        if abs(R[2, 2] - 1) > 1e-4 or np.abs(R[:2, 2]).max() > 1e-4 or abs(abs(np.linalg.det(R)) - 1) > 1e-3:
            warnungen.append(f"{namen.get(oid, oid)}: im Slicer gekippt oder skaliert – Lage weicht vom CAD ab")
        o = objekte[oid]
        stuecke = []
        mesh = o.find("m:mesh", NS)
        if mesh is not None:
            v, f = netz(z, "3D/3dmodel.model", oid)
            stuecke.append(trimesh.Trimesh(v, f, process=True).apply_transform(T))
        for k in o.iterfind("m:components/m:component", NS):
            pfad = k.get(f"{{{NS['p']}}}path") or "3D/3dmodel.model"
            v, f = netz(z, pfad, k.get("objectid"))
            stuecke.append(trimesh.Trimesh(v, f, process=True).apply_transform(T @ matrix(k.get("transform"))))
        if not stuecke:
            raise SystemExit(f"Objekt {oid} ohne Netz")
        teile.append((namen.get(oid, f"objekt_{oid}"), trimesh.util.concatenate(stuecke)))
    return teile, warnungen


def wert(s, k, standard="0"):
    v = s.get(k, standard)
    if isinstance(v, list):
        v = v[0] if v else standard
    return str(v)


def an(s, k):
    try:
        return float(wert(s, k)) != 0
    except ValueError:
        return wert(s, k).lower() in ("true", "yes")


# ---------- Bild ----------
def bild(teile, ziel):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.colors as mc
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    farbe = {"gruen": "#2e9d5b", "gelb": "#d9a400", "rot": "#d33"}
    n = len(teile)
    sp = min(n, 4)
    fig = plt.figure(figsize=(4 * sp, 4.2 * math.ceil(n / sp)), facecolor="#111")
    for i, (bericht, m, rot) in enumerate(teile):
        ax = fig.add_subplot(math.ceil(n / sp), sp, i + 1, projection="3d", facecolor="#111")
        f = np.full(len(m.faces), "#9aa3ad", dtype=object)
        f[rot] = "#ff3030"
        licht = 0.55 + 0.45 * np.clip(m.face_normals @ np.array([0.3, -0.5, 0.8]), 0, 1)
        rgb = np.array([mc.to_rgb(x) for x in f]) * licht[:, None]
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=np.clip(rgb, 0, 1), edgecolor="none"))
        lo, hi = m.bounds
        r = (hi - lo).max() / 2
        mid = (hi + lo) / 2
        ax.set_xlim(mid[0] - r, mid[0] + r); ax.set_ylim(mid[1] - r, mid[1] + r); ax.set_zlim(lo[2], lo[2] + 2 * r)
        ax.view_init(elev=-25 if rot else 25, azim=-60)   # rote Flächen liegen unten: von unten schauen
        ax.set_axis_off()
        ax.set_title(f"{bericht['teil']}\n{bericht['stufe'].upper()}  ·  {bericht['auflage_mm2']} mm² Auflage, {bericht['hoehe_mm']} mm hoch",
                     color=farbe[bericht["stufe"]], fontsize=9)
    fig.tight_layout()
    fig.savefig(ziel, dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)


def bericht_pfad(p, endung):
    p = Path(p)
    return p.with_name(p.name.replace(".gcode.3mf", "").replace(".3mf", "") + endung)


def pruefen(ziel):
    ziel = Path(ziel)
    gesamt, hinweise, s = "gruen", [], None
    if ziel.suffix == ".3mf":
        with zipfile.ZipFile(ziel) as z:
            s = json.loads(z.read("Metadata/project_settings.config"))
            netze, warn = teile_aus_3mf(z)
        hinweise += [("rot", w) for w in warn]
        basis_png, basis_json = bericht_pfad(ziel, ".pruefung.png"), bericht_pfad(ziel, ".pruefung.json")
    else:
        netze = [(p.stem, trimesh.load(p, force="mesh")) for p in sorted(ziel.glob("*.stl"))]
        basis_png, basis_json = ziel / "teile.pruefung.png", ziel / "teile.pruefung.json"
    if not netze:
        raise SystemExit(f"Keine Teile in {ziel} gefunden – nichts geprüft, nicht drucken.")
    teile = [teil_pruefen(m, name) for name, m in netze]
    for b, _, _ in teile:
        gesamt = schlimmer(gesamt, b["stufe"])
    if s is not None:
        stuetzen = an(s, "enable_support")
        nur_bett = an(s, "support_on_build_plate_only")
        rot_luft = [b["teil"] for b, _, _ in teile
                    if any(f["stufe"] == "rot" and ("Überhang" in f["text"] or "Brücke" in f["text"]) for f in b["funde"])]
        gelb_luft = [b["teil"] for b, _, _ in teile
                     if any(f["stufe"] == "gelb" and "Brücke" in f["text"] for f in b["funde"])]
        if rot_luft and not stuetzen:
            hinweise.append(("rot", f"Stützen sind AUS, aber {', '.join(rot_luft)} haben Flächen in der Luft"))
        elif rot_luft and nur_bett:
            hinweise.append(("rot", f"Stützen nur vom Bett: Decken über Teilmaterial bei {', '.join(rot_luft)} bleiben ungestützt"))
        elif rot_luft:
            hinweise.append(("gelb", f"Stützen an (Schwelle {wert(s, 'support_threshold_angle')}°) für {', '.join(rot_luft)}: "
                                     "Vorschau im Slicer ansehen, ob sie dort wirklich entstehen"))
        if gelb_luft and not stuetzen:
            hinweise.append(("gelb", f"Brücken 5–10 mm ohne Stützen ({', '.join(gelb_luft)}): Unterseite wird rau, Funktion prüfen"))
        if not an(s, "reduce_crossing_wall"):
            hinweise.append(("rot", "„Leerfahrten über Wände vermeiden“ (reduce_crossing_wall) ist aus – PETG tropft auf fertige Teile"))
        gelb_stand = [b["teil"] for b, _, _ in teile if b["stand"] == "gelb"]
        try:
            brim_breit = float(wert(s, "brim_width"))
        except ValueError:
            brim_breit = 0.0
        brim = wert(s, "brim_type", "no_brim") in BRIM_ARTEN and brim_breit > 0
        if gelb_stand and not brim:
            hinweise.append(("rot", f"kein Brim (Art {wert(s, 'brim_type', 'no_brim')}, {brim_breit} mm), aber schlank: {', '.join(gelb_stand)}"))
        if len(teile) > MAX_TEILE:
            hinweise.append(("gelb", f"{len(teile)} Teile auf einer Platte (höchstens {MAX_TEILE}): viele Inseln = viele Fäden"))
        hinweise.append(("info", f"Material {wert(s, 'filament_settings_id', '?')}, Düse {wert(s, 'nozzle_temperature', '?')} °C, "
                                 f"Stützen {'an' if stuetzen else 'aus'}, Brim {wert(s, 'brim_type', '?')} {brim_breit} mm"))
        for st, _ in hinweise:
            if st in STUFE:
                gesamt = schlimmer(gesamt, st)
    zeichen = {"gruen": "🟢", "gelb": "🟡", "rot": "🔴", "info": "  "}
    for b, _, _ in teile:
        print(f"{zeichen[b['stufe']]} {b['teil']:26s} {b['auflage_mm2']:5d} mm² Auflage  {b['hoehe_mm']:5.1f} mm hoch")
        for f in b["funde"]:
            print(f"      {zeichen[f['stufe']]} {f['text']}")
    for st, t in hinweise:
        print(f"{zeichen[st]} {t}")
    print(f"\nERGEBNIS: {gesamt.upper()}" + ("  → nicht drucken" if gesamt == "rot" else ""))
    bild(teile, basis_png)
    bericht = {"ziel": ziel.name, "ergebnis": gesamt, "teile": [b for b, _, _ in teile],
               "hinweise": [{"stufe": st, "text": t} for st, t in hinweise], "bild": basis_png.name}
    if ziel.suffix == ".3mf":
        bericht["sha256"] = hashlib.sha256(ziel.read_bytes()).hexdigest()
    basis_json.write_text(json.dumps(bericht, ensure_ascii=False, indent=1))
    print("Bild:", basis_png)
    return gesamt


def freigegeben(drei_mf):
    """Für drucken.py: (ok, grund). Lässt nur einen vollständigen, passenden, grünen oder gelben Bericht durch."""
    p = Path(drei_mf)
    j = bericht_pfad(p, ".pruefung.json")
    if not j.exists():
        return False, f"keine Druck-Prüfung. Erst: .cad/bin/python werkzeug/drucker/druck_pruefen.py {p}"
    try:
        b = json.loads(j.read_text())
    except (OSError, ValueError) as e:
        return False, f"Prüfbericht unlesbar: {e}"
    if b.get("ziel") != p.name:
        return False, "Prüfbericht gehört zu einer anderen Datei."
    if b.get("sha256") != hashlib.sha256(p.read_bytes()).hexdigest():
        return False, "Druckdatei hat sich nach der Prüfung geändert. Neu prüfen."
    if not b.get("teile"):
        return False, "Prüfbericht ohne Teile."
    if b.get("ergebnis") not in ("gruen", "gelb"):
        return False, f"Druck-Prüfung ist {str(b.get('ergebnis')).upper()}."
    return True, b["ergebnis"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(1 if pruefen(sys.argv[1]) == "rot" else 0)
