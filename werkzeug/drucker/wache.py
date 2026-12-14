"""Beobachtet einen laufenden Druck: alle 60 s Status UND ein Kamerabild (kamera/minute/), Bilder bei 10/50/90 %,
am Ende Endbild und – seit 14.12.2026 – den Zeitraffer des Druckers (drucken.py startet mit timelapse=True) als
<ordner>/../zeitraffer.mp4. Beendet sich bei FINISH/FAILED/PAUSE/IDLE.
Aufruf: python wache.py <druckordner>/kamera"""
import subprocess, sys, time, re, pathlib
ziel = pathlib.Path(sys.argv[1]); ziel.mkdir(parents=True, exist_ok=True)
minute = ziel / "minute"; minute.mkdir(exist_ok=True)
py = sys.executable; d = pathlib.Path(__file__).parent; fotos = set(); start = time.time(); n = 0
while True:
    out = subprocess.run([py, str(d / "bambu.py"), "status"], capture_output=True, text=True).stdout.splitlines()
    zeile = out[0] if out else "kein Status"
    m = re.search(r"Zustand: (\w+) \| Fortschritt: (\d+)", zeile)
    zust, proz = (m.group(1), int(m.group(2))) if m else ("?", 0)
    print(time.strftime("%H:%M"), zeile, flush=True)
    if zust == "RUNNING":
        subprocess.run([py, str(d / "kamera.py"), str(minute / f"{n:04d}.jpg")], capture_output=True); n += 1
    for marke in (10, 50, 90):
        if proz >= marke and marke not in fotos and zust == "RUNNING":
            subprocess.run([py, str(d / "kamera.py"), str(ziel / f"bei_{marke}.jpg")], capture_output=True); fotos.add(marke)
    if zust in ("FINISH", "FAILED", "PAUSE", "IDLE"):
        subprocess.run([py, str(d / "kamera.py"), str(ziel / f"ende_{zust}.jpg")], capture_output=True)
        break
    time.sleep(60)
# Zeitraffer vom Drucker holen (er schreibt ihn nach dem Druck noch einige Sekunden fertig)
sys.path.insert(0, str(d))
try:
    import ftps
    for versuch in range(6):
        time.sleep(20)
        ftp = ftps.verbinden()
        neu = [z for z in ftps.zeitraffer_liste(ftp) if z[1] >= start - 120]
        if neu:
            name = neu[-1][0]
            zr = ziel.parent / "zeitraffer.mp4"
            ftps.holen(ftp, name, zr); ftp.quit()
            print("Zeitraffer:", zr, zr.stat().st_size, "Bytes", flush=True); break
        ftp.quit()
    else:
        print("Kein Zeitraffer auf dem Drucker gefunden – Ersatz aus kamera/minute/", flush=True)
except Exception as e:
    print("Zeitraffer holen fehlgeschlagen:", type(e).__name__, flush=True)
