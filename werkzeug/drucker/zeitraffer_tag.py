"""Zeitraffer aller Drucke eines Tages (oder aller bisher) zu Videos in bester Qualität (Nelson, 14.12.2026).

  python werkzeug/drucker/zeitraffer_tag.py 2026-12-14        Drucke, die an diesem Tag fertig wurden
  python werkzeug/drucker/zeitraffer_tag.py --alle            Rückblick über alle Drucke

Je Druck (Ordner mit kamera/ende_*.jpg) die beste vorhandene Quelle:
  1. zeitraffer.mp4 vom Drucker (seit 14.12. abends, wache.py holt ihn)  → unverändert übernommen
  2. kamera/minute/*.jpg (ein Bild je Minute, neue Wache)                → 1080p, 12 Bilder/s
  3. nur Standbilder vorher / 10 / 50 / 90 % / Ende (alle älteren Drucke) → je 1,2 s, beschriftet „Standbilder“
Dazu ein Tagesvideo 16:9 (Titelkarte je Druck, Musikbett leise) und eine 9:16-Fassung (Bild mittig, Hintergrund
unscharf). Ablage: <SPINNE_DRIVE>/Ultra-Spinne <Datum> Zeitraffer und <SPINNE_VIDEOS>/<Datum>/Zeitraffer (Pfade in ~/.config/ultra-spinne/).
"""
import datetime
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parents[2]
def _einstellung(env, datei):
    """Ablageort aus Umgebungsvariable oder ~/.config/ultra-spinne/<datei> (nicht im Repo); leer = überspringen."""
    import os
    wert = os.environ.get(env) or ((Path.home() / ".config/ultra-spinne" / datei).read_text().rstrip("\n")
                                   if (Path.home() / ".config/ultra-spinne" / datei).exists() else "")
    return Path(wert) if wert else None


DRIVE = _einstellung("SPINNE_DRIVE", "drive")        # Projektordner im Google Drive
NAS = _einstellung("SPINNE_VIDEOS", "videos")        # Video-Ablage auf dem NAS
SCHRIFT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
MUSIK = Path.home() / "projects/lernvideos/faceless/musik/bett_a.mp3"
GOLD = "0xFF8F1A"


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *map(str, a)], check=True)


def drucke():
    """[(fertig_datum, ordner)] je Druck mit Endbild."""
    aus = []
    for ende in sorted(HIER.glob("druck/**/kamera/ende_*.jpg")):
        t = datetime.date.fromtimestamp(ende.stat().st_mtime)
        aus.append((t, ende.parent.parent, ende))
    return aus


def name(ordner):
    rel = ordner.relative_to(HIER / "druck")
    return " · ".join(p.replace("_", " ") for p in rel.parts)


def einzelvideo(ordner, ende, tmp):
    """Gibt (pfad, art) zurück; schreibt 1920×1080, 30 fps, ohne Ton."""
    ziel = tmp / f"{ordner.name}_{abs(hash(str(ordner))) % 10000}.mp4"
    norm = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p"
    zr = ordner / "zeitraffer.mp4"
    minute = sorted((ordner / "kamera/minute").glob("*.jpg"))
    if zr.exists():
        ff("-i", zr, "-vf", norm, "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-an", ziel); return ziel, "Zeitraffer"
    if len(minute) >= 10:
        ff("-framerate", "12", "-pattern_type", "glob", "-i", f"{ordner / 'kamera/minute'}/*.jpg", "-vf", norm,
           "-c:v", "libx264", "-crf", "16", "-preset", "slow", ziel); return ziel, "Zeitraffer (1 Bild/Minute)"
    bilder = [p for p in [ordner / "kamera/vorher.jpg", *[ordner / f"kamera/bei_{n}.jpg" for n in (10, 50, 90)], ende] if p.exists()]
    liste = tmp / f"{ziel.stem}.txt"
    liste.write_text("".join(f"file '{b}'\nduration 1.2\n" for b in bilder) + f"file '{bilder[-1]}'\n")
    ff("-f", "concat", "-safe", "0", "-i", liste, "-vf", norm, "-c:v", "libx264", "-crf", "16", "-preset", "slow", ziel)
    return ziel, "Standbilder"


def titel(text, unter, tmp, nr):
    ziel = tmp / f"titel_{nr:02d}.mp4"
    t = text.replace(":", "\\:").replace("'", "")
    u = unter.replace(":", "\\:").replace("'", "")
    ff("-f", "lavfi", "-i", "color=c=0x0B0B0C:s=1920x1080:d=1.6:r=30",
       "-vf", f"drawtext=fontfile='{SCHRIFT}':text='{t}':fontcolor=white:fontsize=72:x=(w-tw)/2:y=h/2-70,"
              f"drawtext=fontfile='{SCHRIFT}':text='{u}':fontcolor={GOLD}:fontsize=44:x=(w-tw)/2:y=h/2+30,format=yuv420p",
       "-c:v", "libx264", "-crf", "16", ziel)
    return ziel


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    alle = arg == "--alle"
    tag = None if alle else datetime.date.fromisoformat(arg)
    auswahl = [(t, o, e) for t, o, e in drucke() if alle or t == tag]
    if not auswahl:
        raise SystemExit(f"Keine fertigen Drucke für {arg}")
    etikett = "Rueckblick bis " + datetime.date.today().isoformat() if alle else tag.isoformat()
    ablage_drive = DRIVE / (f"Ultra-Spinne {etikett} Zeitraffer") if DRIVE else None
    ablage_nas = None if NAS is None else NAS / (datetime.date.today().isoformat() if alle else tag.isoformat()) / ("Zeitraffer Rueckblick" if alle else "Zeitraffer")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        teile, einzel = [], []
        for nr, (t, ordner, ende) in enumerate(auswahl):
            v, art = einzelvideo(ordner, ende, tmp)
            einzel.append((ordner, v, art))
            teile += [titel(name(ordner), f"{t:%d.%m.%Y} · {art}", tmp, nr), v]
        liste = tmp / "alle.txt"
        liste.write_text("".join(f"file '{p}'\n" for p in teile))
        roh = tmp / "tag_roh.mp4"
        ff("-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", roh)
        dauer = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", roh],
                                     capture_output=True, text=True).stdout)
        quer = tmp / f"Zeitraffer {etikett} 16x9.mp4"
        ff("-i", roh, "-stream_loop", "-1", "-i", MUSIK, "-filter_complex",
           f"[1:a]volume=-14dB,atrim=0:{dauer},afade=t=in:d=1,afade=t=out:st={max(dauer - 2, 0)}:d=2[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", quer)
        hoch = tmp / f"Zeitraffer {etikett} 9x16.mp4"
        ff("-i", quer, "-filter_complex",
           "[0:v]split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.15[bg];"
           "[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,format=yuv420p[v]",
           "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-c:a", "copy", "-movflags", "+faststart", hoch)
        for ablage in (ablage_drive, ablage_nas):
            if ablage is None or not ablage.parent.exists():
                print("übersprungen (nicht erreichbar):", ablage); continue
            (ablage / "einzeln").mkdir(parents=True, exist_ok=True)
            shutil.copy2(quer, ablage); shutil.copy2(hoch, ablage)
            for ordner, v, art in einzel:
                q = ordner / "zeitraffer.mp4"
                shutil.copy2(q if q.exists() else v, ablage / "einzeln" / f"{name(ordner).replace(' · ', ' - ')}.mp4")
            print("abgelegt:", ablage)
    print(f"{len(einzel)} Drucke, {dauer:.0f} s Tagesvideo")


if __name__ == "__main__":
    main()
