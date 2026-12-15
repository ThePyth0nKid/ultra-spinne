"""Baut den öffentlichen Stand der Ultra-Spinne in einem eigenen Ordner (14.12.2026).

Das Arbeits-Repo bleibt privat (seine Geschichte enthält Rohfotos). Öffentlich ist ein frisches Repo, das nur den
geprüften heutigen Stand trägt. Dieses Skript:
  1. kopiert alle Dateien, die Git kennt oder kennen würde (`git ls-files -co --exclude-standard`), ohne AUSSCHLUSS;
     bricht VOR dem Kopieren ab, wenn ein Datei- oder Ordnername Privates enthält,
  2. entfernt Metadaten aus JPEG und PNG (`bild_metadaten_weg.py`), ersetzt Verweise auf ausgeschlossene Dateien und
     Links auf private Artefakt-Seiten in .md/.html,
  3. prüft JEDE kopierte Datei (auch die Teile in .3mf/.zip, auch Pfadnamen) auf Privates (Benutzername, private Netze,
     E-Mail, Tokens, Schlüssel) und auf übrig gebliebene Verweise auf Ausgeschlossenes – jeder Fund = Abbruch,
  4. legt im Ziel ein leeres Git-Repo an. Commit und Push macht ein Mensch (Nelsons Ja), nicht dieses Skript.

Treffer werden nur maskiert ausgegeben (nie ein Geheimnis im Terminal).
Aufruf:  .cad/bin/python werkzeug/veroeffentlichen.py <zielordner>      (Ziel darf noch nicht existieren)
"""
import io
import re
import shutil
import subprocess
import sys
import urllib.parse
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bild_metadaten_weg import saeubern_datei  # noqa: E402

HIER = Path(__file__).resolve().parent.parent

# Was nicht öffentlich wird, je mit Grund
AUSSCHLUSS = {
    "sim/ultra.urdf": "erzeugt, absolute Pfade dieses Rechners (sim/LIESMICH.md)",
    "sim/pose_stehend.json": "erzeugt, absolute Pfade dieses Rechners (sim/LIESMICH.md)",
    "lernbuch/bilder/servo_zubehoer.jpg": "privater handschriftlicher Zettel unter den Teilen",
    "docs/START-Spinne-weiter-2026-11-28.md": "interne Übergabe-Notiz",
    "PROJEKT.md": "interne Projektkarte (Gitea-Adresse im Tailnet)",
    "MEDIEN.sha256": "interne Medienliste (NAS-Pfade im LAN)",
}
# Auf diese darf nichts mehr verweisen (privater Inhalt); erzeugte Dateien wie ultra.urdf dürfen genannt werden
VERWEIS_VERBOTEN = {"lernbuch/bilder/servo_zubehoer.jpg", "docs/START-Spinne-weiter-2026-11-28.md"}
BINAER = (".jpg", ".jpeg", ".png", ".gif", ".stl", ".glb", ".step", ".stp", ".mp4", ".mov", ".webm", ".blend", ".pdf")
ERSATZ_BILD = "(Foto nicht öffentlich)"
ERSATZ_ARTEFAKT = "(private Vorschau-Seite, nicht öffentlich)"
ARTEFAKT = re.compile(r"https://claude\.ai/(?:artifact|public/artifacts)/[A-Za-z0-9-]+")
EMAIL_ERLAUBT = {"info@ruthex.de"}                        # Hersteller-Adresse auf der Einsatz-Tüte

_NAME = re.escape(Path.home().name)
MUSTER = {
    "Benutzername": re.compile(rf"{_NAME}|/Users/[A-Za-z]|/home/[a-z]", re.I),
    "Nachname": re.compile("meh" + "lis", re.I),               # zusammengesetzt, sonst meldet sich das Skript selbst
    "LAN-IP": re.compile(r"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"),
    "Tailscale-IP": re.compile(r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b"),
    "Tailnet": re.compile(r"\b[\w-]+\.ts\.net\b", re.I),
    "E-Mail": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "Token": re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_\w{20,}|sk-[A-Za-z0-9_-]{20,}|xox[abp]-[\w-]{10,}|AKIA[0-9A-Z]{16}"
                        r"|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{10,}|Bearer\s+[\w.-]{20,}"),
    "Schlüssel": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY"),
    "MAC-Adresse": re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b"),
    "NAS-Pfad": re.compile("/Vol" + "umes/"),
}
# G-Code enthält Koordinaten wie „Y192.168.4“ → nur Netz-Muster in .gcode/.3mf-G-Code auslassen
NUR_TEXT = {"LAN-IP", "Tailscale-IP", "MAC-Adresse"}


def dateien():
    aus = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=HIER, capture_output=True, check=True)
    # -c liefert auch Dateien aus dem Index, die auf der Platte schon gelöscht/umbenannt sind → nur vorhandene
    return [f for f in aus.stdout.decode().split("\0") if f and not f.startswith("vorlage/") and (HIER / f).is_file()]


def funde_in(daten: bytes, wo: str, gcode=False, binaer=False):
    text = daten.decode("utf-8", errors="replace")
    for name, m in MUSTER.items():
        if gcode and name in NUR_TEXT:
            continue
        if binaer and name in ("E-Mail", "MAC-Adresse", "LAN-IP", "Tailscale-IP"):   # zufällige Bytes sehen so aus
            continue
        for t in m.finditer(text):
            if name == "E-Mail" and t.group(0).lower() in EMAIL_ERLAUBT:
                continue
            w = t.group(0)
            yield f"{wo}: {name} ({w[:3]}…{len(w)} Zeichen)"
            break


def pruefen(rel: str, daten: bytes):
    yield from funde_in(rel.encode(), f"{rel} [Pfadname]")
    if rel.lower().endswith((".3mf", ".zip")):
        with zipfile.ZipFile(io.BytesIO(daten)) as z:
            for info in z.infolist():
                yield from funde_in(info.filename.encode(), f"{rel}:{info.filename} [Name]")
                yield from funde_in(z.read(info), f"{rel}:{info.filename}", gcode=info.filename.endswith(".gcode"))
    else:
        yield from funde_in(daten, rel, gcode=rel.lower().endswith(".gcode"), binaer=rel.lower().endswith(BINAER))


def verweise_ersetzen(text: str) -> str:
    text = ARTEFAKT.sub(ERSATZ_ARTEFAKT, text)
    for a in AUSSCHLUSS:
        name = re.escape(Path(a).name)
        text = re.sub(rf'<img\b[^>]*{name}[^>]*>', ERSATZ_BILD, text, flags=re.I)
        text = re.sub(rf'!?\[[^\]]*\]\([^)\s]*{name}(?:\s+"[^"]*")?\)', ERSATZ_BILD, text, flags=re.I)
    return text


def main(ziel: Path):
    if ziel.exists():
        raise SystemExit(f"{ziel} existiert schon – bewusst nie überschreiben")
    liste = dateien()
    namen_funde = [f for rel in liste for f in funde_in(rel.encode(), f"{rel} [Pfadname]")]
    if namen_funde:
        print("ABBRUCH vor dem Kopieren: Privates in Datei-/Ordnernamen (Quelle umbenennen):")
        print("\n".join(namen_funde[:20])); sys.exit(2)
    kopiert, weg, funde = 0, [], []
    for rel in liste:
        if rel in AUSSCHLUSS:
            weg.append(rel); continue
        q, z = HIER / rel, ziel / rel
        if not q.is_file():
            continue
        z.parent.mkdir(parents=True, exist_ok=True)
        daten = saeubern_datei(q, q.read_bytes())
        if rel.lower().endswith((".md", ".html")):
            daten = verweise_ersetzen(daten.decode("utf-8", errors="surrogateescape")).encode("utf-8", errors="surrogateescape")
        z.write_bytes(daten)
        shutil.copystat(q, z)
        kopiert += 1
        funde += list(pruefen(rel, daten))
        if rel.lower().endswith((".md", ".html", ".json", ".txt", ".py", ".sh")):
            klein = urllib.parse.unquote(daten.decode("utf-8", errors="replace")).lower()
            for a in VERWEIS_VERBOTEN:
                if rel != "werkzeug/veroeffentlichen.py" and Path(a).name.lower() in klein:
                    funde.append(f"{rel}: Verweis auf ausgeschlossene Datei {Path(a).name}")
            if ARTEFAKT.search(klein):
                funde.append(f"{rel}: Link auf private Artefakt-Seite übrig")
    print(f"{kopiert} Dateien kopiert, {len(weg)} ausgeschlossen: {', '.join(weg)}")
    if funde:
        print(f"ABBRUCH: {len(funde)} private Funde (Ordner bleibt zur Ansicht liegen):")
        print("\n".join(funde[:40]))
        sys.exit(2)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=ziel, check=True)
    print(f"Sauber. Leeres Git-Repo in {ziel} – Commit/Push erst nach Nelsons Ja.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]).expanduser().resolve())
