"""Setzt Material und Farbe eines AMS-Fachs (nur die Anzeige/Zuordnung, das Filament selbst wechselt Nelson).
Aufruf: python ams_fach.py <fach 0-3> <PETG|PLA> <farbe hex, z.B. 000000> [filament_id] [tmin] [tmax]"""
import json, ssl, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import paho.mqtt.client as mqtt
from bambu import IP, CODE_DATEI, seriennummer
fach, typ, farbe = int(sys.argv[1]), sys.argv[2].upper(), sys.argv[3].upper()
std = {"PETG": ("GFG00", 230, 270), "PLA": ("GFA00", 190, 230)}[typ]
fid = sys.argv[4] if len(sys.argv) > 4 else std[0]
tmin = int(sys.argv[5]) if len(sys.argv) > 5 else std[1]; tmax = int(sys.argv[6]) if len(sys.argv) > 6 else std[2]
code = CODE_DATEI.read_text().strip(); sn = seriennummer(); ergebnis = {}
cmd = {"print": {"sequence_id": "1", "command": "ams_filament_setting", "ams_id": 0, "tray_id": fach, "slot_id": fach,
       "tray_info_idx": fid, "tray_color": farbe + "FF", "nozzle_temp_min": tmin, "nozzle_temp_max": tmax, "tray_type": typ}}
def oc(c, u, f, rc, p=None):
    c.subscribe(f"device/{sn}/report"); c.publish(f"device/{sn}/request", json.dumps(cmd))
    time.sleep(2); c.publish(f"device/{sn}/request", json.dumps({"pushing": {"sequence_id": "2", "command": "pushall"}}))
def om(c, u, m):
    p = json.loads(m.payload).get("print", {})
    if p.get("command") == "ams_filament_setting": ergebnis["antwort"] = p.get("result", p.get("reason"))
    for a in p.get("ams", {}).get("ams", []):
        for t in a.get("tray", []):
            if str(t.get("id")) == str(fach) and "tray_type" in t: ergebnis["fach"] = (t.get("tray_type"), t.get("tray_color"), t.get("tray_info_idx"))
c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); c.username_pw_set("bblp", code)
c.tls_set(cert_reqs=ssl.CERT_NONE); c.tls_insecure_set(True); c.on_connect = oc; c.on_message = om
c.connect(IP, 8883, 30); c.loop_start(); time.sleep(8); c.loop_stop(); c.disconnect()
print("Fach", fach + 1, "jetzt:", ergebnis)
