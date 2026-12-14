"""Beobachtet einen laufenden Druck: alle 60 s Status, Kamerabild bei 10/50/90 %, beendet sich bei FINISH/FAILED/PAUSE."""
import subprocess, sys, time, re, pathlib
ziel = pathlib.Path(sys.argv[1]); ziel.mkdir(parents=True, exist_ok=True)
py = sys.executable; d = pathlib.Path(__file__).parent; fotos = set()
while True:
    out = subprocess.run([py, str(d / "bambu.py"), "status"], capture_output=True, text=True).stdout.splitlines()
    zeile = out[0] if out else "kein Status"
    m = re.search(r"Zustand: (\w+) \| Fortschritt: (\d+)", zeile)
    zust, proz = (m.group(1), int(m.group(2))) if m else ("?", 0)
    print(time.strftime("%H:%M"), zeile, flush=True)
    for marke in (10, 50, 90):
        if proz >= marke and marke not in fotos and zust == "RUNNING":
            subprocess.run([py, str(d / "kamera.py"), str(ziel / f"bei_{marke}.jpg")], capture_output=True); fotos.add(marke)
    if zust in ("FINISH", "FAILED", "PAUSE", "IDLE"):
        subprocess.run([py, str(d / "kamera.py"), str(ziel / f"ende_{zust}.jpg")], capture_output=True); break
    time.sleep(60)
