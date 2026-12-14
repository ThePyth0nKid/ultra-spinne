"""Werkstatt-Fotos der Spinne für das öffentliche Repo aufbereiten (docs/fotos/).

Quelle: Werkstatt-Datenbank (`~/werkstatt-daten/werkstatt.db`, Fotos auf dem NAS). Ausgewählt werden alle Fotos, deren Teil
zum Projekt „Ultra-Spinne“ gehört, plus die Zusatzliste ZUSATZ (Spinnen-Fotos ohne Projekt-Teil). AUSSCHLUSS nimmt Fotos
heraus, die bei der Sichtung als privat aufgefallen sind.

Je Foto: lange Kante 1600 px, JPEG q 85, **ohne EXIF/GPS** (Bild wird neu aufgebaut, keine Metadaten übernommen),
Name <datum>_<id>_<kurz>.jpg. Dazu docs/fotos/README.md (Tabelle mit Beschreibung, Teil, Text auf dem Bild) und
docs/fotos/kontakt_<n>.jpg (Kontaktbögen zur Sichtung, nicht eingecheckt).

Aufruf: python werkzeug/fotos_export.py [--kontakt]
"""
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

HIER = Path(__file__).resolve().parent.parent
ZIEL = HIER / "docs/fotos"
DB = Path(os.environ.get("WERKSTATT_DATEN", Path.home() / "werkstatt-daten")) / "werkstatt.db"
ZUSATZ = {14, 16, 21, 39, 40, 41, 42, 119, 120, 121, 122, 128, 129, 130, 134, 140, 141}
# Sichtung 14.12.2026 (Kontaktbögen): nicht veröffentlichen
AUSSCHLUSS: set[int] = {
    13, 15, 17, 18, 19, 20, 22, 23,      # Karopapier mit handschriftlichen Konto-/Mailnotizen (20: Rand mit privatem Text, 14.12. abends)
    39, 40, 41, 42, 43, 44,              # Karopapier mit privatem handschriftlichem Text (Jetson-Punktabdruck)
    134, 140, 141,                       # Laptop-Bildschirm mit lesbarem Text
    29, 32, 33,                          # Jetson-Unterseite: MAC-Adressen/Seriennummer der WLAN-Karte lesbar
    # Sichtung Drive-Upload 14.12.2026 abends
    198,                                 # Netzteil Rückseite: Aufkleber an der Buchse (mögliche Seriennummer)
    199,                                 # Arbeitstisch-Übersicht mit Laptop-Bildschirm
    206, 227,                            # Hand mit Tattoo (Osmo-Adapter, Osmo-Rahmen)
}
KANTE = 1600


def kurz(text, n=40):
    t = re.sub(r"[^a-z0-9äöüß]+", "-", text.lower()).strip("-")
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        t = t.replace(a, b)
    return t[:n].rstrip("-") or "foto"


def auswahl():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = con.execute("""
        select f.id, f.pfad, substr(f.datum,1,10), f.beschreibung, f.text_auf_bild, coalesce(t.name,''),
               coalesce(t.projekt_id, 0)
        from foto f left join teil t on t.id = f.teil_id order by f.datum, f.id""").fetchall()
    spinne = con.execute("select id from projekt where name = 'Ultra-Spinne'").fetchone()[0]
    con.close()
    return [r for r in rows if (r[6] == spinne or r[0] in ZUSATZ) and r[0] not in AUSSCHLUSS]


def export():
    ZIEL.mkdir(parents=True, exist_ok=True)
    zeilen, dateien = [], []
    for fid, pfad, datum, beschr, text, teil, _ in auswahl():
        quelle = Path(pfad)
        if not quelle.exists():
            print("fehlt (NAS eingehängt?):", quelle, file=sys.stderr)
            continue
        name = f"{datum}_{fid:03d}_{kurz(beschr)}.jpg"
        ziel = ZIEL / datum / name
        ziel.parent.mkdir(exist_ok=True)
        if not ziel.exists():
            if quelle.suffix.lower() in (".heic", ".heif"):        # Pillow kann HEIC nicht: macOS-sips wandelt um
                tmp = Path(tempfile.mkdtemp()) / "x.jpg"
                subprocess.run(["sips", "-s", "format", "jpeg", str(quelle), "--out", str(tmp)],
                               check=True, capture_output=True)
                quelle = tmp
            with Image.open(quelle) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((KANTE, KANTE))
                sauber = Image.new("RGB", im.size)
                sauber.paste(im)                      # neues Bild: keine EXIF-, GPS- oder ICC-Daten
                sauber.save(ziel, "JPEG", quality=85, optimize=True)
        dateien.append((fid, ziel))
        rel = ziel.relative_to(ZIEL)
        zeilen.append(f"| {datum} | [{fid}]({rel.as_posix()}) | {beschr.replace('|', '/')} | {teil.replace('|', '/')} | "
                      f"{(text or '').replace('|', '/')} |")
    kopf = ["# Fotos der Ultra-Spinne", "",
            "Werkstatt-Fotos aus dem Bau: Teile, Messungen, Druckergebnisse und Laboraufbauten. Jedes Foto ist in der",
            "IGOULTRA Werkstatt beschrieben; diese Tabelle wird von `werkzeug/fotos_export.py` erzeugt (nicht von Hand ändern).",
            "Bilder auf 1600 px verkleinert, ohne EXIF/GPS. Lizenz wie die Doku: CC BY-SA 4.0 (siehe `LIZENZ.md`).", "",
            f"{len(zeilen)} Fotos.", "",
            "| Datum | Nr. | Beschreibung | Teil | Text auf dem Bild |", "|---|---|---|---|---|"]
    (ZIEL / "README.md").write_text("\n".join(kopf + zeilen) + "\n", encoding="utf-8")
    return dateien


def kontakt(dateien, je=20):
    for n in range(0, len(dateien), je):
        teil = dateien[n:n + je]
        bogen = Image.new("RGB", (5 * 320, 4 * 260), "white")
        d = ImageDraw.Draw(bogen)
        for i, (fid, p) in enumerate(teil):
            with Image.open(p) as im:
                im.thumbnail((310, 235))
                x, y = (i % 5) * 320 + 5, (i // 5) * 260 + 5
                bogen.paste(im, (x, y))
                d.text((x, y + 238), str(fid), fill="black")
        bogen.save(HIER / f"docs/fotos/kontakt_{n // je + 1}.jpg", quality=80)


if __name__ == "__main__":
    d = export()
    print(len(d), "Fotos exportiert nach", ZIEL)
    if "--kontakt" in sys.argv:
        kontakt(d)
