"""Bewegungsbogen: kurze 9:16-Probeclips der Ultra-Spinne zum Auswählen (Look, Kamera, Bewegung).

Aufruf (ein Clip je Blender-Lauf, Bilder als PNG in <arbeit>/<clip>_<look>/):
  Blender -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/clips_bogen.py -- \
      <clip> <look echt|igoultra> <arbeit-ordner> [--stufe probe|hoch] [--nur 1,60,120]
Den ganzen Bogen fährt werkzeug/blender/bogen_rendern.sh (mp4, Kontaktbogen, PNGs löschen).
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
BAUKASTEN = Path.home() / "projects/lernvideos/3d-baukasten"
sys.path[:0] = [str(HIER), str(BAUKASTEN), str(BAUKASTEN / "szenen")]
import steuer  # noqa: E402
import studio  # noqa: E402

FPS = 30
KOPF = Vector((0, 0.095, 0.075))          # Kopfmitte über dem Körperursprung (nur Kamera-Ziel)

# name: bewegung, ab (s), dauer (s), kamera [(t, azimut, höhe°, abstand m, linse)], ziel_versatz, extras
CLIPS = {
    "drehteller": dict(bew="riss_atmen", ab=0, dauer=4, kam=[(0, 150, 16, .85, 45), (4, 270, 20, .85, 45)]),
    "tripod": dict(bew="tripod_vor", ab=4.3, dauer=4, kam=[(0, 125, 12, .95, 45), (4, 150, 14, .85, 45)], folgen=True),
    "aufstehen": dict(bew="aufstehen", ab=0.4, dauer=4, kam=[(0, 205, 14, .95, 45), (4, 190, 16, .88, 45)]),
    "kopf_umsehen": dict(bew="kopf_umsehen", ab=0, dauer=5, kam=[(0, 180, 16, .55, 60), (5, 172, 18, .50, 60)],
                         ziel=KOPF),
    "explosion": dict(bew="riss_atmen", ab=0, dauer=4, kam=[(0, 160, 22, 1.05, 42), (4, 220, 26, 1.05, 42)],
                      explosion=[(0.6, 0), (1.8, 1), (2.8, 1), (3.8, 0)]),
    "roentgen": dict(bew="riss_atmen", ab=0, dauer=4, kam=[(0, 210, 30, .85, 45), (4, 150, 28, .85, 45)],
                     roentgen=True),
    "baustand": dict(bew="riss_atmen", ab=0, dauer=4, kam=[(0, 120, 24, .92, 42), (4, 240, 24, .92, 42)],
                     baustand="geist"),
    "winken": dict(bew="bein_winken", ab=0, dauer=4.8, kam=[(0, 185, 10, .95, 42), (4.8, 178, 10, .90, 42)]),
    "akku_leer": dict(bew="akku_leer", ab=3.5, dauer=4, kam=[(0, 150, 16, .85, 45), (4, 160, 12, .78, 45)],
                      licht=[(0, 22, 8), (1.45, 22, 8), (1.5, 2, 1), (1.6, 18, 6), (1.7, 0, 0)]),
}


def argumente():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = {a[i][2:]: a[i + 1] for i in range(len(a)) if a[i].startswith("--")}
    frei = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or not a[i - 1].startswith("--"))]
    return frei[0], frei[1], Path(frei[2]), opt


def glatt(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def kurve(t, punkte, i):
    if t <= punkte[0][0]:
        return punkte[0][i]
    for p0, p1 in zip(punkte, punkte[1:]):
        if t <= p1[0]:
            return p0[i] + (p1[i] - p0[i]) * glatt((t - p0[0]) / (p1[0] - p0[0]))
    return punkte[-1][i]


def look_echt(sz):
    """Helles Studio (virale Regel: mittlere Helligkeit ≥ 85): hellgrauer Grund, schwarze Spinne mit Kante."""
    studio.welt(sz, farbe=(0.30, 0.31, 0.33), staerke=1.0, hdri_staerke=0.5)
    b = studio.boden(12.0, farbe=(0.22, 0.23, 0.25), rauheit=0.38)
    return b


def look_igoultra(sz):
    """Düster 2037 (dk_look2037): Abendhimmel petrol/orange, harte Kante, Konturlinien, Riss und Augen glühen."""
    try:
        import dk_look2037
        dk_look2037.welt_2037(sz)
    except Exception as e:  # noqa: BLE001 – Baukasten-Modul fehlt oder ändert sich: eigener dunkler Himmel
        print("Hinweis: welt_2037 nicht nutzbar:", e)
        studio.welt(sz, farbe=(0.012, 0.02, 0.03), hdri_staerke=0.25)
    b = studio.boden(12.0, farbe=(0.02, 0.022, 0.026), rauheit=0.18)
    steuer.setze_look("igoultra", linie=2.2)
    arm = steuer.spinne()
    arm["augen_farbe"] = [0.65, 0.2, 1.0]          # IGOULTRA-Violett
    return b


def licht_setzen(mitte, look):
    for o in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    if look == "echt":
        studio.licht("Haupt", 22, mitte + Vector((-0.5, 0.6, 0.7)), mitte, (1.0, 0.98, 0.96), 0.9)
        studio.licht("Fuell", 5, mitte + Vector((0.7, 0.3, 0.35)), mitte, (0.85, 0.9, 1.0), 0.8)
        studio.licht("Kante", 30, mitte + Vector((0.1, -0.6, 0.5)), mitte, (0.75, 0.85, 1.0), 0.5)
        studio.licht("Gold", 3, mitte + Vector((0.4, 0.4, 0.05)), mitte, (1.0, 0.75, 0.3), 0.3)
    else:
        studio.licht("Kante_Orange", 70, mitte + Vector((0.3, -0.7, 0.35)), mitte, (1.0, 0.45, 0.12), 0.4)
        studio.licht("Kante_Violett", 50, mitte + Vector((-0.6, -0.2, 0.4)), mitte, (0.55, 0.25, 1.0), 0.4)
        studio.licht("Petrol", 10, mitte + Vector((0.0, 0.7, 0.5)), mitte, (0.2, 0.6, 0.7), 0.8)


def roentgen_an():
    """Schalen werden zum Bauplan-Glas, alles darunter (Servos, Jetson, Servo2040, Kabel) bleibt sichtbar."""
    geist = bpy.data.materials["Geist"]
    for o in bpy.data.collections["Ultra-Spinne"].objects:
        if o.type == "MESH" and o["gruppe"] in ("rumpf", "kopf") and o["rolle"] == "petg":
            o.material_slots[0].material = geist


def main():
    clip, look, arbeit, opt = argumente()
    c = CLIPS[clip]
    sz = bpy.context.scene
    studio.qualitaet(sz, opt.get("stufe", "hoch"), "9:16")
    sz.view_settings.look = "AgX - Medium High Contrast" if look == "echt" else "AgX - Punchy"
    arm = steuer.spinne()
    look_echt(sz) if look == "echt" else look_igoultra(sz)
    if c.get("baustand"):
        steuer.setze_baustand(c["baustand"])
    if c.get("roentgen"):
        roentgen_an()

    bew = steuer.bewegung_laden(REPO / "bewegungen" / f"{c['bew']}.json")
    fps = bew.get("fps", FPS)
    assert fps == FPS, f"Bewegung hat {fps} fps, Bogen rendert {FPS}"
    i0 = int(round(c["ab"] * FPS))
    n = int(round(c["dauer"] * FPS))
    assert i0 < len(bew["bilder"]), f"{c['bew']}: Start {c['ab']} s liegt hinter dem Ende"
    bilder = bew["bilder"][i0:i0 + n]
    if len(bilder) < n:                          # zu kurze Bewegung: letztes Bild halten
        bilder += [bilder[-1]] * (n - len(bilder))
    bew = dict(bew, bilder=bilder)
    steuer.bewegung_anwenden(bew, start=1)
    if look == "igoultra":                       # Licht in der Bewegung ist für den echten Look gesetzt
        for b, bild in enumerate(bilder, start=1):   # je Bild aus dem Grundwert, nie aufmultiplizieren
            arm["riss_licht"] = bild.get("p", {}).get("riss_licht", 8.0) * 2.2
            arm.keyframe_insert('["riss_licht"]', frame=b)
    for t, augen, riss in c.get("licht", []):
        f = 1 + int(round(t * FPS))
        arm["augen_licht"], arm["riss_licht"] = augen, riss
        arm.keyframe_insert('["augen_licht"]', frame=f)
        arm.keyframe_insert('["riss_licht"]', frame=f)
    for t, e in c.get("explosion", []):
        arm["explosion"] = e
        arm.keyframe_insert('["explosion"]', frame=1 + int(round(t * FPS)))

    # Kamera: Ziel folgt dem Körper (geglättet), Bahn auf einer Kugel um das Ziel
    cam, ziel = studio.kamera("Kamera", linse=45, blende=4.0)
    sz.camera = cam
    koerper = [Vector(b["k"][:3]) for b in bilder]
    if not c.get("folgen"):
        koerper = [sum(koerper, Vector()) / len(koerper)] * len(koerper)
    versatz = c.get("ziel", Vector((0, 0.01, 0.03)))
    for f in range(n):
        lo, hi = max(0, f - 12), min(n, f + 13)
        mitte = sum(koerper[lo:hi], Vector()) / (hi - lo) + versatz
        t = f / FPS
        az, h, ab, linse = (kurve(t, c["kam"], i) for i in (1, 2, 3, 4))
        cam.location = studio.kugel(mitte, ab, az, h)
        ziel.location = mitte
        cam.data.lens = linse
        cam.keyframe_insert("location", frame=f + 1)
        ziel.keyframe_insert("location", frame=f + 1)
        cam.data.keyframe_insert("lens", frame=f + 1)
        if f == n // 2:                          # Licht auf die Mitte des Weges (Tripod wandert ≈ 0,5 m)
            licht_setzen(mitte, look)
    sz.frame_start, sz.frame_end = 1, n

    ordner = arbeit / f"{clip}_{look}"
    ordner.mkdir(parents=True, exist_ok=True)
    nur = [int(x) for x in opt["nur"].split(",")] if "nur" in opt else range(1, n + 1)
    sig = studio.signatur(clip, look, opt.get("stufe", "hoch"), Path(bpy.data.filepath).stat().st_mtime,
                          Path(__file__).stat().st_mtime)
    sig_datei = ordner / "folge.sig"
    if sig_datei.exists() and sig_datei.read_text() != sig:
        for alt in ordner.glob("*.png"):              # andere Stufe/Look/Modell: alte Bilder nie mischen
            alt.unlink()
    sig_datei.write_text(sig)
    studio.kaputte_entfernen(ordner)                  # halb geschriebene PNGs (ohne IEND) weg
    for f in nur:
        datei = ordner / f"{f:04d}.png"
        if datei.exists():
            continue
        sz.frame_set(f)
        sz.render.filepath = str(datei)
        bpy.ops.render.render(write_still=True)
    print(f"CLIP {clip} {look}: n={n} Bilder -> {ordner}")


main()
