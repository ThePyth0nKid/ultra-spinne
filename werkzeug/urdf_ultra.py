"""Erzeugt eine URDF-Variante der H-0996 mit Ultra-Spinnen-Massen (Servos, PETG, Jetson, Osmo, Akku).
Massen ändern skaliert die Trägheit mit. Mesh-Pfade werden absolut gesetzt.
Aufruf: python werkzeug/urdf_ultra.py <vorlage.urdf> <ziel.urdf>
"""
import sys, pathlib, xml.etree.ElementTree as ET
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SERVO = 0.070                 # QY3240MG laut Etikett
PETG_FAKTOR = 1.27 / 1.04     # Dichte PETG / ABS (Vorlage rechnet mit ABS)
ELEKTRONIK = 0.0757 + 0.180 + 0.145   # Pi-Platz + Jetson Orin Nano (geschätzt) + Osmo Action 5 Pro (geschätzt)
AKKU = 0.250                  # 2S LiPo ~5000 mAh (geschätzt)
r = ET.parse(src).getroot()
def setze(link, neu):
    m = link.find("inertial/mass"); alt = float(m.get("value")); m.set("value", f"{neu:.6f}")
    i = link.find("inertial/inertia")
    if i is not None:
        for k in ("ixx", "ixy", "ixz", "iyy", "iyz", "izz"): i.set(k, f"{float(i.get(k)) * neu / alt:.9e}")
gesamt = 0
for l in r.findall("link"):
    m = l.find("inertial/mass")
    if m is None: continue
    n, alt = l.get("name"), float(m.get("value"))
    if n.endswith("_motor"): neu = SERVO
    elif n == "electronics": neu = ELEKTRONIK
    elif n == "battery": neu = AKKU
    else: neu = alt * PETG_FAKTOR
    setze(l, neu); gesamt += neu
for mesh in r.iter("mesh"):
    f = mesh.get("filename")
    if not f.startswith("/"): mesh.set("filename", str((src.parent / f).resolve()))
ET.ElementTree(r).write(dst)
print(f"{dst.name}: Gesamtmasse {gesamt*1000:.0f} g")
