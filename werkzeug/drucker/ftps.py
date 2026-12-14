"""FTPS-Zugang zur Druckerkarte (Bambu: implizites TLS, Port 990, Benutzer bblp). Code nur aus Datei, nie ausgeben.
verbinden() → angemeldete Verbindung; neueste_zeitraffer(ftp, nach_unix) → Name des jüngsten Zeitraffers nach einem Zeitpunkt."""
import ftplib, ssl, time
from bambu import IP, CODE_DATEI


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
        return self.context.wrap_socket(conn, session=self.sock.session), size


def verbinden():
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    ftp = ImplicitFTP_TLS(context=ctx); ftp.connect(IP, 990, timeout=30)
    ftp.login("bblp", CODE_DATEI.read_text().strip()); ftp.prot_p()
    return ftp


def zeitraffer_liste(ftp):
    """[(name, unixzeit)] aller Zeitraffer-mp4 auf der Karte, Zeit aus dem Dateinamen video_JJJJ-MM-TT_hh-mm-ss.mp4."""
    aus = []
    for n in ftp.nlst("timelapse"):
        b = n.split("/")[-1]
        if b.startswith("video_") and b.endswith(".mp4"):
            try:
                aus.append((n, time.mktime(time.strptime(b[6:-4], "%Y-%m-%d_%H-%M-%S"))))
            except ValueError:
                pass
    return sorted(aus, key=lambda x: x[1])


def holen(ftp, name, ziel):
    with open(ziel, "wb") as f:
        ftp.retrbinary(f"RETR {name}", f.write)
