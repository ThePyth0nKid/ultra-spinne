"""Holt ein Einzelbild der Druckerkamera. P2S: RTSPS auf Port 322. Code nur aus Datei, nie als Argument oder Ausgabe.
Aufruf: python kamera.py <ziel.jpg>"""
import sys, pathlib, av
import os
def drucker_ip():
    """IP des Druckers im LAN: Umgebungsvariable BAMBU_IP oder Datei ~/.config/ultra-spinne/bambu_ip (nicht im Repo)."""
    ip = os.environ.get("BAMBU_IP") or (lambda f: f.read_text().strip() if f.exists() else "")(
        pathlib.Path.home() / ".config/ultra-spinne/bambu_ip")
    if not ip:
        raise SystemExit("Drucker-IP fehlt: BAMBU_IP setzen oder ~/.config/ultra-spinne/bambu_ip anlegen")
    return ip
IP = drucker_ip()
code = (pathlib.Path.home() / ".config/ultra-spinne/bambu_code").read_text().strip()
url = f"rtsps://bblp:{code}@{IP}:322/streaming/live/1"
try:
    with av.open(url, options={"rtsp_transport": "tcp", "tls_verify": "0", "timeout": "10000000"}, timeout=15) as c:
        for frame in c.decode(video=0):
            frame.to_image().save(sys.argv[1], quality=90); print("Bild gespeichert:", frame.width, "x", frame.height); break
except Exception as e:
    print("Kamera nicht erreichbar:", type(e).__name__, str(e).replace(code, "***")); sys.exit(1)
