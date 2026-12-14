"""Spricht mit dem Bambu P2S im LAN-Modus (MQTT über TLS). Der Zugangscode wird nur aus der Datei gelesen, nie ausgegeben.
Aufruf:  .cad/bin/python werkzeug/drucker/bambu.py status
"""
import json, socket, ssl, sys, time, pathlib
import paho.mqtt.client as mqtt

import os
def drucker_ip():
    """IP des Druckers im LAN: Umgebungsvariable BAMBU_IP oder Datei ~/.config/ultra-spinne/bambu_ip (nicht im Repo)."""
    ip = os.environ.get("BAMBU_IP") or (lambda f: f.read_text().strip() if f.exists() else "")(
        pathlib.Path.home() / ".config/ultra-spinne/bambu_ip")
    if not ip:
        raise SystemExit("Drucker-IP fehlt: BAMBU_IP setzen oder ~/.config/ultra-spinne/bambu_ip anlegen")
    return ip
IP = drucker_ip()
CODE_DATEI = pathlib.Path.home() / ".config/ultra-spinne/bambu_code"

def seriennummer(timeout=15):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("", 2021)); s.settimeout(1)
    ende = time.time() + timeout
    while time.time() < ende:
        try: d, a = s.recvfrom(4096)
        except socket.timeout: continue
        if a[0] != IP: continue
        for l in d.decode(errors="ignore").splitlines():
            if l.lower().startswith("usn:"): return l.split(":", 1)[1].strip()
    raise SystemExit("Seriennummer nicht empfangen")

def status():
    if not CODE_DATEI.exists(): raise SystemExit("Kein Zugangscode gespeichert. Erst code_setzen.sh ausführen.")
    code = CODE_DATEI.read_text().strip(); sn = seriennummer()
    daten = {}
    def on_connect(c, u, f, rc, props=None):
        if rc != 0: print("Verbindung abgelehnt, Code:", rc); return
        c.subscribe(f"device/{sn}/report")
        c.publish(f"device/{sn}/request", json.dumps({"pushing": {"sequence_id": "1", "command": "pushall"}}))
    def on_message(c, u, m):
        p = json.loads(m.payload).get("print", {}); daten.update(p)
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    c.username_pw_set("bblp", code)
    c.tls_set(cert_reqs=ssl.CERT_NONE); c.tls_insecure_set(True)
    c.on_connect = on_connect; c.on_message = on_message
    c.connect(IP, 8883, 30); c.loop_start(); time.sleep(6); c.loop_stop(); c.disconnect()
    if not daten: raise SystemExit("Keine Daten bekommen (evtl. Entwicklermodus am Drucker nötig).")
    print("Zustand:", daten.get("gcode_state"), "| Fortschritt:", daten.get("mc_percent"), "%")
    print("Düse:", daten.get("nozzle_temper"), "°C | Bett:", daten.get("bed_temper"), "°C | Kammer:", daten.get("chamber_temper"))
    print("Düsendurchmesser:", daten.get("nozzle_diameter"), "| Typ:", daten.get("nozzle_type"))
    for ams in daten.get("ams", {}).get("ams", []):
        for t in ams.get("tray", []):
            print(f"  AMS {ams.get('id')} Fach {t.get('id')}: {t.get('tray_type','leer')} Farbe #{t.get('tray_color','')[:6]} {t.get('tray_sub_brands','')}")
    print("Firmware-Teile:", len(daten.get("upgrade_state", {}) or {}), "| Felder gesamt:", len(daten))



def befehl(cmd):
    """Schickt einen einfachen Druck-Befehl (stop, pause, resume) und gibt den neuen Zustand aus."""
    code = CODE_DATEI.read_text().strip(); sn = seriennummer(); zustand = {}
    def oc(c, u, f, rc, props=None):
        c.subscribe(f"device/{sn}/report")
        c.publish(f"device/{sn}/request", json.dumps({"print": {"sequence_id": "1", "command": cmd, "param": ""}}))
    def om(c, u, m):
        p = json.loads(m.payload).get("print", {})
        if "gcode_state" in p: zustand["gcode_state"] = p["gcode_state"]
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); c.username_pw_set("bblp", code)
    c.tls_set(cert_reqs=ssl.CERT_NONE); c.tls_insecure_set(True); c.on_connect = oc; c.on_message = om
    c.connect(IP, 8883, 30); c.loop_start(); time.sleep(6); c.loop_stop(); c.disconnect()
    print(cmd, "->", zustand.get("gcode_state"))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "status"
    status() if arg == "status" else befehl(arg)
