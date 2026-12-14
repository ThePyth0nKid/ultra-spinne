"""Ultra-Fuß Version 2: Spiderbot-Prinzip mit 2-mm-Stahlstange, symmetrisch unter der H-0996-Tibia.

Halter (2 Halbschalen, Schnitt x=0):
  Hülse über der Tibia-Spitze, Filament-Stift 1,75 mm durch das Querloch (y=-82)
  Kabelraum, darunter der Schalter (D2F-L) auf zwei gedruckten Zapfen (einklipsen), Hebel nach unten
  Hebelraum, darunter eine Brücke mit Bohrung Ø2,8 für die Stange
Rahmen (Fußspitze, ein Teil):
  oberer Steg (drückt den Hebel), zwei Seitenstege um die Brücke, unten das Polster
  Stange Ø2 eingepresst: durch den oberen Steg, gleitet in der Brücke, sitzt im Polster
Ruhe (Bein in der Luft): oberer Steg liegt auf der Brücke (Schwerkraft + Hebelfeder).
Bodenkontakt: Rahmen steigt, Hebel schaltet, nach g stößt das Polster hart an den Halter.

Aufruf: python cad/ultra_fuss_v2.py   (schreibt die drei VARIANTEN nach druck/fuss3)
"""
import sys
from pathlib import Path
from build123d import Box, Cylinder, Pos, Rot, import_step, export_stl, chamfer, Axis

HIER = Path(__file__).resolve().parent.parent
TIBIA = HIER / "vorlage/H-0996-Hardware/CAD/step/parts/tibia.step"
AUS = HIER / "druck/fuss3"

# Schalter: gemessen 25.11. (L, H), Rest Datenblatt D2F-L
S_L, S_H, S_D = 12.86, 6.44, 5.80
S_LOCH_ABST, S_LOCH_KANTE = 6.5, 1.35
HEBEL_FREI = 4.4        # Ruhe: GEWÄHLT 28.11. nach Passtest V3 (Variante 4,4 / Anschlag 2,9 reicht; 3,2 war zu knapp)
GEWAEHLT = (4.4, 2.9)   # (Ruhe, Anschlag) für die 6 Serienfüße
HEBEL_BREIT = 5.95      # gemessen 25.11.: Metallhebel breiter als das Gehäuse (5,80)
HEBEL_LUFT = 0.4        # je Seite
HEBEL_SPITZE = 2.8      # Hebelspitze schwingt über das Gehäuseende hinaus -> Raum an beiden Enden
REST_HUB = 1.5          # Steg darf den Hebel bis 1,5 mm unter das Gehäuse schieben, dann Anschlag
# Varianten (Ruhe-Abstand, Anschlag g): g = frei - REST_HUB
VARIANTEN = [(4.4, 2.9), (5.0, 3.5), (5.6, 4.1)]
SPIEL = 0.20
# Schaltertasche (14.12. abends, Nelson: „zu wenig Platz für den Schalter“): eigene Luft in Dicke (x) und Länge (z),
# vorher SPIEL 0,2 = 0,1 je Seite. Die Höhe (y) bleibt bei SPIEL, an ihr hängt die Hebel-Geometrie.
SCHALTER_SPIEL = 0.50
LUFT = 0.30             # Spiel Rahmen <-> Halter: Maß des KANALS im Halter (bleibt fest, Halter unverändert)
# Spiel des RAHMENS je Seite (14.12.: bei 0,30 reiben die Druckrillen leicht → Test 0,45 / 0,60). Größeres Spiel macht nur
# den Rahmen schlanker (Seitenstege SEITE + 2·LUFT − 2·luft), der Halter bleibt gleich.
RAHMEN_LUFT = 0.30
# Rückfeder (14.12.): Druckfeder auf der Stange zwischen Brücke (Tasche unten) und Sohle, drückt den Rahmen nach unten.
FEDER_TASCHE_D, FEDER_TASCHE_T = 3.6, 2.5   # Tiefe 2,5: 0,5 mm Abstand zu den Brücken-Stiften (z = ZC ± 3, Ø 2)

T_SPITZE, ZC = -91.75, -27.1
STIFT = 2.0             # Bohrung für 1,75-mm-Filament
STANGE_GLEIT = 2.8      # Stange gleitet in der Brücke, muss ganz leicht gehen (2,3 zu eng, 25.11.)
STANGE_PRESS = 2.4      # Steg + Sitz im Polster: Stange geht leicht rein, mit Sekundenkleber fixieren (2,05 ging nicht, 25.11.)

AX, AZ = 7.6, 11.0      # halbe Außenmaße Halter (z breiter für die Hebelspitze)
Y_OBEN = -76.0
BODEN_A, KABEL = 1.4, 6.0   # Kabelraum: 4,2 war zu knapp für angelötete Adern + Schrumpfschlauch (28.11.), Beinchen ≈ 3 mm
KANAL_B, KANAL_T, KANAL_Z = 2.2, 2.2, -18.6   # verdeckter Kanal: 2 Adern nebeneinander (x), Mitte zwischen Tibia (z ≤ −20,93) und Außenwand
RILLE_B, RILLE_T = 2.6, 1.6   # flache Rille außen am Halter (+z) für 2 Adern 0,14 mm² bis hinauf zur Tibia
STEG_O = 2.5            # oberer Steg
BRUECKE_H, BRUECKE_Z = 8.0, 4.5
RAHMEN_X = 5.95 / 2 + 0.4 - 0.3   # halbe Dicke Rahmen = Hebelraum - LUFT (Steg trifft den ganzen Hebel)
SEITE = 2.0             # Seitenstege
POLSTER_H, POLSTER_X, POLSTER_Z, POLSTER_FASE = 5.0, 6.0, 7.5, 2.0
SITZ_UNTEN = 2.5        # Tiefe der Stangenbohrung im Polster
OPFER_D, OPFER_Z, OPFER_X = 0.6, 1.9, 3.4   # Opferrippen im Rahmenfenster: Dicke, Abstand zur Mitte, halbe Länge (x)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def zyl_x(y, z, d, x0=-20, x1=20):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0)


def zyl_y(y0, y1, d, z=ZC, x=0):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0))


def masse(g, frei=None):
    frei = HEBEL_FREI if frei is None else frei
    """Alle Höhen als y-Werte (Tibia-Koordinaten), von oben nach unten."""
    m = {}
    m["kabel_o"] = T_SPITZE - SPIEL - BODEN_A
    m["schalter_o"] = m["kabel_o"] - KABEL
    m["schalter_u"] = m["schalter_o"] - (S_H + SPIEL)
    m["loch_y"] = m["schalter_o"] - SPIEL / 2 - S_LOCH_KANTE
    m["steg_o"] = m["schalter_u"] - frei                # Oberkante oberer Steg in Ruhe
    m["bruecke_o"] = m["steg_o"] - STEG_O
    m["bruecke_u"] = m["bruecke_o"] - BRUECKE_H          # = Unterkante Halter
    m["polster_o"] = m["bruecke_u"] - g
    m["polster_u"] = m["polster_o"] - POLSTER_H
    m["stange"] = round(STEG_O + BRUECKE_H + g + SITZ_UNTEN, 1)
    return m


def halter(g=3.5, frei=None, aussen=None, kanal=False, filament_stifte=False, feder=False):
    """aussen: Außenform (Solid) statt des Quaders, z. B. aus cad/fuss_design.py.
    kanal: Kabel im verdeckten Kanal in der Wand statt in der offenen Rille."""
    m = masse(g, frei)
    h = aussen(m) if aussen else box(-AX, AX, m["bruecke_u"], Y_OBEN, ZC - AZ, ZC + AZ)
    tib = import_step(str(TIBIA))
    for dx, dz in [(0, 0), (SPIEL, 0), (-SPIEL, 0), (0, SPIEL), (0, -SPIEL)]:
        h -= Pos(dx, -SPIEL, dz) * tib
        h -= Pos(dx, 0, dz) * tib

    sx, sz = (S_D + SCHALTER_SPIEL) / 2, (S_L + SCHALTER_SPIEL) / 2
    h -= box(-sx, sx, m["schalter_o"], m["kabel_o"], ZC - sz, ZC + sz)          # Kabelraum
    h -= box(-sx, sx, m["schalter_u"], m["schalter_o"], ZC - sz, ZC + sz)       # Schalter
    ende = KANAL_Z + KANAL_T / 2 if kanal else ZC + AZ + 1
    h -= box(-2.0, 2.0, m["schalter_o"], m["kabel_o"] + 0.01, ZC + sz - 0.5, ende)  # Kabelausgang
    if callable(kanal):
        h -= kanal(m)       # eigener Kanalverlauf aus cad/fuss_design.py (folgt z. B. der Tibia-Vorderkante)
    elif kanal:
        # verdeckter Kanal: vom Kabelraum in der +z-Wand hinauf bis oben, je Halbschale eine halbe Rinne
        h -= box(-KANAL_B / 2, KANAL_B / 2, m["schalter_o"], Y_OBEN + 1, KANAL_Z - KANAL_T / 2, KANAL_Z + KANAL_T / 2)
    else:
        # Rille vom Kabelausgang außen hinauf bis zur Oberkante (dort weiter mit Clips an der Tibia)
        h -= box(-RILLE_B / 2, RILLE_B / 2, m["schalter_o"], Y_OBEN + 1, ZC + AZ - RILLE_T, ZC + AZ + 1)
    # Raum für den Rahmen (Hebelraum + Seitenstege), unten offen
    fx, fz = HEBEL_BREIT / 2 + HEBEL_LUFT, BRUECKE_Z + LUFT + SEITE + LUFT
    h -= box(-fx, fx, m["bruecke_u"] - 1, m["schalter_u"] + 0.01, ZC - fz, ZC + fz)
    # Hebelraum: so breit wie der Hebel + Luft, an beiden Enden Platz für die schwingende Spitze
    hz = (S_L + SPIEL) / 2 + HEBEL_SPITZE
    h -= box(-fx, fx, m["steg_o"] - 0.5, m["schalter_u"] + 0.01, ZC - hz, ZC + hz)
    h -= box(-fx, fx, m["schalter_u"] - 0.01, m["schalter_u"] + 1.0, ZC - sz, ZC + sz)   # Hebelgelenk am Gehäuseboden
    # Brücke wieder einsetzen, mit Gleitbohrung
    br = box(-fx - 0.01, fx + 0.01, m["bruecke_u"], m["bruecke_o"], ZC - BRUECKE_Z, ZC + BRUECKE_Z)
    br -= zyl_y(m["bruecke_u"] - 1, m["bruecke_o"] + 1, STANGE_GLEIT)
    if feder:
        br -= zyl_y(m["bruecke_u"] - 1, m["bruecke_u"] + FEDER_TASCHE_T, FEDER_TASCHE_D)
    for z in (ZC - 3.0, ZC + 3.0):
        br -= zyl_x((m["bruecke_o"] + m["bruecke_u"]) / 2, z, STIFT)
    h += br
    # Querstifte: Tibia + Brücke
    h -= zyl_x(-82.0, ZC, STIFT)
    for z in (ZC - 3.0, ZC + 3.0):
        h -= zyl_x((m["bruecke_o"] + m["bruecke_u"]) / 2, z, STIFT)

    links = h & box(-AX - 1, 0, -200, 0, -60, 10)
    rechts = h & box(0, AX + 1, -200, 0, -60, 10)
    # Zapfen zum Einklipsen des Schalters: an der linken Schale, gehen durch den Schalter in die rechte
    for z in (ZC - S_LOCH_ABST / 2, ZC + S_LOCH_ABST / 2):
        if filament_stifte:
            # statt angedruckter Zapfen: durchgehende Bohrung, Stift aus 1,75-mm-Filament (beide Schalen liegen flach)
            loch = zyl_x(m["loch_y"], z, STIFT, x0=-AX - 3, x1=AX + 3)
            links -= loch
            rechts -= loch
        else:
            links += zyl_x(m["loch_y"], z, 2.0, x0=-sx - 0.5, x1=sx + 1.5)
            rechts -= zyl_x(m["loch_y"], z, 2.3, x0=0, x1=sx + 1.9)
    return links, rechts, m


def rahmen(g=3.5, frei=None, sohle=None, luft=None, kennung=0, opfer=False):
    """sohle: eigene Fußsohle (Solid aus m), sonst das gefaste Polster.
    opfer: zwei Opferrippen im Fenster NUR für die Druckdatei (14.12.: kopfüber hing die Polster-Unterseite über ≈ 10 mm
    zwischen den Seitenstegen durch, Fäden und Klumpen im Fenster). Nach dem Druck seitlich herausdrücken."""
    m = masse(g, frei)
    luft = RAHMEN_LUFT if luft is None else luft
    rx = HEBEL_BREIT / 2 + HEBEL_LUFT - luft            # halbe Dicke (x): Kanal fx minus Spiel
    fz_aussen = BRUECKE_Z + 2 * LUFT + SEITE - luft      # Kanal fz minus Spiel
    r = box(-rx, rx, m["bruecke_o"], m["steg_o"], ZC - fz_aussen, ZC + fz_aussen)   # oberer Steg
    for s in (-1, 1):
        z0, z1 = sorted((ZC + s * (BRUECKE_Z + luft), ZC + s * fz_aussen))
        r += box(-rx, rx, m["polster_o"] - 0.01, m["bruecke_o"], z0, z1)
    if sohle:
        p = sohle(m)
    else:
        p = box(-POLSTER_X, POLSTER_X, m["polster_u"], m["polster_o"], ZC - POLSTER_Z, ZC + POLSTER_Z)
        p = chamfer(p.edges().group_by(Axis.Y)[0], POLSTER_FASE)
    r += p
    r -= zyl_y(m["bruecke_o"] - 0.5, m["steg_o"] + 1, STANGE_PRESS)                 # durch den oberen Steg
    r -= zyl_y(m["polster_o"] - SITZ_UNTEN, m["polster_o"] + 0.5, STANGE_PRESS)     # Sitz im Polster
    if opfer:
        # quer (x), neben dem Stangenloch (Ø 2,4 bei z = ZC): teilt die Spannweite in drei Stücke ≈ 3 mm
        for dz in (-OPFER_Z, OPFER_Z):
            r += box(-OPFER_X, OPFER_X, m["polster_o"] - 0.3, m["bruecke_o"] + 0.3, ZC + dz - OPFER_D / 2, ZC + dz + OPFER_D / 2)
    # Kennung für Testreihen: 1, 2, … Kerben (0,8 breit, 0,5 tief) außen am hinteren Seitensteg
    ym = (m["polster_o"] + m["bruecke_o"]) / 2
    for i in range(kennung):
        y = ym + (i - (kennung - 1) / 2) * 2.0
        r -= box(-rx - 1, rx + 1, y - 0.4, y + 0.4, ZC - fz_aussen - 1, ZC - fz_aussen + 0.5)
    return r, m


def stange(g=3.5, frei=None):
    m = masse(g, frei)
    return zyl_y(m["polster_o"] - SITZ_UNTEN, m["steg_o"], 2.0)


def schalter_platzhalter(g=3.5, frei=None):
    m = masse(g, frei)
    return box(-S_D / 2, S_D / 2, m["schalter_u"] + SPIEL / 2, m["schalter_o"] - SPIEL / 2,
               ZC - S_L / 2, ZC + S_L / 2)


def fuer_druck(teil, art):
    if art == "rechts":
        teil = Rot(0, 90, 0) * teil
    elif art == "links":
        teil = Rot(0, -90, 0) * teil
    elif art == "rahmen":
        teil = Rot(90, 0, 0) * teil      # Polster nach unten
    elif art == "rechts_schnitt":
        teil = Rot(0, -90, 0) * teil     # Schnittfläche (x = 0) nach unten
    elif art == "links_schnitt":
        teil = Rot(0, 90, 0) * teil
    elif art == "rahmen_kopf":
        teil = Rot(-90, 0, 0) * teil     # oberer Steg auf dem Bett, Sohle/Kralle zeigt nach oben
    bb = teil.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * teil


if __name__ == "__main__":
    AUS.mkdir(parents=True, exist_ok=True)
    for frei, g in VARIANTEN:
        tag = f"v{frei:.1f}".replace(".", "_")
        links, rechts, m = halter(g, frei)
        r, _ = rahmen(g, frei)
        for name, teil, art in (("halter_links", links, "links"), ("halter_rechts", rechts, "rechts"), ("rahmen", r, "rahmen")):
            t = fuer_druck(teil, art); export_stl(t, str(AUS / f"{name}_{tag}.stl"))
        print(f"{tag}: Ruhe {frei} mm unter dem Schalter, Anschlag g {g} mm | Stange {m['stange']} mm | "
              f"Fuß unter Tibia-Spitze {T_SPITZE - m['polster_u']:.1f} mm")
