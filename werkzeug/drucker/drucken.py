"""Lädt eine gesliceten .gcode.3mf per FTPS (implizites TLS, Port 990) auf den Drucker und startet sie per MQTT.
Code nur aus Datei. Aufruf: python drucken.py <datei.gcode.3mf> <ams_fach (0-3)>"""
import ftplib, hashlib, json, pathlib, ssl, sys, time, zipfile
import paho.mqtt.client as mqtt
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bambu import IP, CODE_DATEI, seriennummer

class ImplicitFTP_TLS(ftplib.FTP_TLS):
    def __init__(self, *a, **k): super().__init__(*a, **k); self._sock = None
    @property
    def sock(self): return self._sock
    @sock.setter
    def sock(self, v):
        if v is not None and not isinstance(v, ssl.SSLSocket): v = self.context.wrap_socket(v)
        self._sock = v
    def ntransfercmd(self, cmd, rest=None):
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        conn = self.context.wrap_socket(conn, session=self.sock.session)
        return conn, size

datei = pathlib.Path(sys.argv[1]); fach = int(sys.argv[2])
from druck_pruefen import freigegeben   # Pflicht seit Welle 2 (28.11.2026): ohne grüne/gelbe Prüfung kein Start
ok, grund = freigegeben(datei)
if not ok:
    raise SystemExit(f"NICHT GESTARTET: {grund}")
print("Druck-Prüfung:", grund)
code = CODE_DATEI.read_text().strip()
with zipfile.ZipFile(datei) as z:
    md5 = hashlib.md5(z.read("Metadata/plate_1.gcode")).hexdigest()
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
ftp = ImplicitFTP_TLS(context=ctx); ftp.connect(IP, 990, timeout=30); ftp.login("bblp", code); ftp.prot_p()
with open(datei, "rb") as f: ftp.storbinary(f"STOR {datei.name}", f)
print("Hochgeladen:", datei.name, "| auf dem Drucker:", datei.name in ftp.nlst()); ftp.quit()
sn = seriennummer()
befehl = {"print": {"sequence_id": "1", "command": "project_file", "param": "Metadata/plate_1.gcode",
          "url": f"ftp:///{datei.name}", "file": datei.name, "md5": md5, "subtask_name": datei.stem.replace(".gcode", ""),
          "project_id": "0", "profile_id": "0", "task_id": "0", "subtask_id": "0",
          "use_ams": True, "ams_mapping": [fach], "timelapse": False, "bed_type": "auto",
          "bed_levelling": True, "bed_leveling": True, "flow_cali": True, "vibration_cali": False, "layer_inspect": True}}
antwort = {}
def on_connect(c, u, f, rc, props=None):
    c.subscribe(f"device/{sn}/report"); c.publish(f"device/{sn}/request", json.dumps(befehl))
def on_message(c, u, m):
    p = json.loads(m.payload).get("print", {})
    for k in ("command", "result", "reason", "gcode_state", "print_error", "mc_print_stage"):
        if k in p: antwort[k] = p[k]
c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); c.username_pw_set("bblp", code)
c.tls_set(cert_reqs=ssl.CERT_NONE); c.tls_insecure_set(True); c.on_connect = on_connect; c.on_message = on_message
c.connect(IP, 8883, 30); c.loop_start(); time.sleep(12); c.loop_stop(); c.disconnect()
print("Antwort des Druckers:", antwort)
