"""README.md der Bauanleitung aus docs/bauanleitung/anleitung.json (+ schrauben.json) erzeugen.

Aufruf: python werkzeug/bauanleitung/seiten.py [docs/bauanleitung]
Die JSON ist die einzige Quelle: Texte nur dort ändern, dann dieses Skript (oder bauen.sh) laufen lassen.
"""
import fnmatch
import json
import sys
from collections import defaultdict
from pathlib import Path

BASIS = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "docs/bauanleitung")


def laden():
    anl = json.loads((BASIS / "anleitung.json").read_text(encoding="utf-8"))
    sp = BASIS / "schrauben.json"
    if not sp.exists():
        sys.exit(f"{sp} fehlt – erst werkzeug/bauanleitung/schrauben.py laufen lassen")
    schr = json.loads(sp.read_text(encoding="utf-8"))["verbindungen"]
    return anl, schr


def summen(anl):
    """Kleinteile gesamt = Σ Anzahl × mal über alle Schritte."""
    s = defaultdict(int)
    for ab in anl["abschnitte"]:
        for st in ab["schritte"]:
            for k, n in st.get("kleinteile", []):
                s[k] += n * st.get("mal", 1)
    return s


def status_text(x, leg):
    if x.get("wartet_auf"):
        return ("wartet auf " if x["status"] == "wartet" else leg.get(x["status"], x["status"]) + " – wartet auf ") + x["wartet_auf"]
    return leg.get(x["status"], x["status"])


def md_zelle(t):
    return str(t).replace("|", "\\|").replace("\n", " ")


def readme(anl, schr):
    teil = {t["id"]: t for t in anl["teile"]}
    klein = {k["id"]: k for k in anl["kleinteile"]}
    werk = {w["id"]: w for w in anl["werkzeug"]}
    leg = anl["status_legende"]
    alle = [s for a in anl["abschnitte"] for s in a["schritte"]]
    z = [f"# {anl['titel']}", "", f"_Stand {anl['stand']} · erzeugt aus `anleitung.json` – nicht von Hand ändern._", "",
         anl["untertitel"], "", f"**Lizenz:** {anl['lizenz']}", "",
         "## Inhalt", ""]
    for a in anl["abschnitte"]:
        z.append(f"- **{a['id']} {a['titel']}** – {a['kurz']}: " +
                 ", ".join(f"[{s['id']}](#{s['id'].lower()}-{_anker(s['titel'])})" for s in a["schritte"]))
    jetzt = [s for s in alle if s["status"] == "jetzt"]
    if jetzt:
        z += ["", "**Jetzt möglich:** " + ", ".join(f"{s['id']} {s['titel']}" for s in jetzt)]

    z += ["", "## Druckteile", "", "| Bild | Teil | Stück | gedruckt | Status | Muttern | Datei |", "|---|---|---|---|---|---|---|"]
    for t in anl["teile"]:
        if t["quelle"] == "kauf":
            continue
        bild = f"<img src=\"{t['bild']}\" width=\"140\">" if t.get("bild") and (BASIS / t["bild"]).exists() else ""
        status = status_text(t, leg)
        datei = f"[STL](../../{t['stl']})" if t.get("stl") else "–"
        z.append(f"| {bild} | **{md_zelle(t['name'])}**" + (f"<br>{md_zelle(t['hinweis'])}" if t.get("hinweis") else "") +
                 f" | {t['anzahl']} | {t['gedruckt']} | {md_zelle(status)} | {md_zelle(t.get('muttern', '–'))} | {datei} |")
    z += ["", "## Kaufteile", "", "| Teil | Stück | Status |", "|---|---|---|"]
    for t in anl["teile"]:
        if t["quelle"] == "kauf":
            z.append(f"| {md_zelle(t['name'])} | {t['anzahl']} | {leg.get(t['status'], t['status'])} |")

    s = summen(anl)
    z += ["", "## Kleinteile (Summe über alle Schritte)", "", "| Kleinteil | Stück | Status |", "|---|---|---|"]
    for k in anl["kleinteile"]:
        z.append(f"| {md_zelle(k['name'])}" + (f" – {md_zelle(k['hinweis'])}" if k.get("hinweis") else "") +
                 f" | {s.get(k['id'], '–')} | {leg.get(k['status'], k['status'])} |")
    fehlt = [k["name"] for k in anl["kleinteile"] if k["status"] == "fehlt"] + \
            [t["name"] for t in anl["teile"] if t["status"] == "fehlt"]
    if fehlt:
        z += ["", "**Einkaufsliste:** " + " · ".join(fehlt)]
    z += ["", "## Werkzeug", ""] + [f"- {w['name']}" for w in anl["werkzeug"]]

    for a in anl["abschnitte"]:
        z += ["", f"## {a['id']} {a['titel']}", "", f"_{a['kurz']}_"]
        for st in a["schritte"]:
            mal = f" · **{st['mal']}×**" if st.get("mal", 1) > 1 else ""
            stat = status_text(st, leg)
            z += ["", f"### {st['id']} {st['titel']}", "", f"Status: **{stat}**{mal}", ""]
            bild = st.get("bild") or f"bilder/schritte/{st['id']}.jpg"
            if (BASIS / bild).exists():
                z.append(f"<img src=\"{bild}\" width=\"720\">")
            nah = sorted((BASIS / "bilder/nah").glob(f"{st['id']}_*.jpg"))
            for n in nah:
                z.append(f"<img src=\"bilder/nah/{n.name}\" width=\"360\">")
            if (BASIS / f"3d/{st['id']}.glb").exists():
                z += ["", f"3D mit Zusammenbau-Animation: [`3d/{st['id']}.glb`](3d/{st['id']}.glb)"]
            brauch = [f"{n} × {teil[k]['name']}" for k, n in st.get("teile", []) if k in teil] + \
                     [f"{n} × {klein[k]['name']}" for k, n in st.get("kleinteile", []) if k in klein]
            if brauch or st.get("werkzeug"):
                z += ["", "**Du brauchst" + (f" (je Durchgang, {st['mal']}×)" if st.get("mal", 1) > 1 else "") + ":** " +
                      "; ".join(brauch) + (("; Werkzeug: " + ", ".join(werk[w]["name"] for w in st["werkzeug"] if w in werk))
                                          if st.get("werkzeug") else "")]
            z += ["", "**Was du tust:**", ""] + [f"{i}. {t}" for i, t in enumerate(st["tun"], 1)]
            z += ["", f"**Warum:** {st['warum']}"]
            if st.get("fallen"):
                z += ["", "**Fallen:**", ""] + [f"- ⚠️ {f}" for f in st["fallen"]]
            if st.get("pruefen"):
                z += ["", "**Prüfen:**", ""] + [f"- [ ] {p}" for p in st["pruefen"]]
            sl = _schraubenliste(st, schr)
            if sl:
                z += ["", "<details><summary>Schrauben aus dem CAD berechnet</summary>", "",
                      "| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |", "|---|---|---|---|---|---|"] + sl + ["", "</details>"]
    z += ["", "## Wie diese Anleitung entsteht", "",
          "1. Inhalte nur in `anleitung.json` pflegen (Status, Texte, Teile).",
          "2. `werkzeug/bauanleitung/bauen.sh` – berechnet `schrauben.json` aus dem 3D-Zwilling, rendert Bilder und 3D je "
          "Schritt (Blender) und schreibt dieses README.",
          "3. Die Werkstatt (Reiter „Bauen“) liest dieselbe JSON; Haken, Notizen und echte Fotos liegen dort.", ""]
    return "\n".join(z)


def _anker(t):
    return "".join(c for c in t.lower().replace(" ", "-") if c.isalnum() or c in "-äöüß")


def trifft(v, m):
    """Muster "mutter_in", "mutter_in>kette" ("x>" = ohne Kette), "…>kette!ausschluss" – gleiche Logik wie
    bauanleitung_render.py."""
    mu, _, ke = m.partition(">")
    ke, _, ohne = ke.partition("!")
    if not fnmatch.fnmatch(v["mutter_in"], mu):
        return False
    if ohne and any(fnmatch.fnmatch(k, ohne) for k in v["kette"]):
        return False
    if ">" not in m:
        return True
    return (not v["kette"]) if ke == "" else any(fnmatch.fnmatch(k, ke) for k in v["kette"])


def bilanz(anl, schr):
    """Welche berechnete Verbindung steht in keinem / mehreren Schritten, welches Muster trifft nichts?"""
    schritte = [s for a in anl["abschnitte"] for s in a["schritte"]]
    for v in schr:
        if not v["mutter_in"].startswith(("leg_1_", "base__", "rumpf__")):
            continue                                   # Beine 2–6 = Kopien von Bein 1
        wo = [s["id"] for s in schritte if any(trifft(v, m) for m in s.get("schrauben", []))]
        if not wo and any(trifft(v, m) for m in anl.get("schrauben_frei", [])):
            continue
        if len(wo) != 1:
            print(f"BILANZ: {v['anzahl']} × {v['mutter_in']} > {','.join(v['kette']) or '—'}:",
                  "in keinem Schritt" if not wo else f"in {len(wo)} Schritten ({', '.join(wo)})")
    for s in schritte:
        for m in s.get("schrauben", []):
            if not any(trifft(v, m) for v in schr):
                print(f"BILANZ: Muster {m!r} in {s['id']} trifft keine Verbindung")


def _schraubenliste(st, schr):
    z = []
    for v in schr:
        for m in st.get("schrauben", []):
            if not trifft(v, m):
                continue
            laenge = f"M3×{v['laenge_mm']}" if v.get("laenge_mm") else "M3×? (am Bau prüfen)"
            z.append(f"| {v['anzahl']} | {laenge} {v['kopf']} | {v['mutter_in'].split('__')[-1]} | "
                     f"{', '.join(k.split('__')[-1] for k in v['kette']) or ('Servolasche' if v.get('servolasche') else '–')} | "
                     f"{v['klemm_mm'] if v.get('klemm_mm') is not None else '–'} mm | {md_zelle(v['herkunft'])} |")
            break
    return z


if __name__ == "__main__":
    anl, schr = laden()
    bilanz(anl, schr)
    (BASIS / "README.md").write_text(readme(anl, schr), encoding="utf-8")
    print("README", BASIS / "README.md")
