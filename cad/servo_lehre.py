"""Servo-Lochbild-Lehre + Kalibrier-Set für den GXservo QY3240MG (Welle 5, 13.12.2026).

Maße (Messschieber Nelson 13.12. abends, Werkstatt-Fotos 166–184; Deutung von Nelson bestätigt):
- Gehäusebreite 20,2 (9087), Sockel Ø 15,88/15,95 (9071/9074), innen 11,06 (9070), Zahnkranz Ø 5,99 (9069),
  Laschendicke 2,57 (9079), Boden bis Laschen-Oberseite 29,19 (9081) → Laschen-Unterseite 26,62.
- Backen in den U-Schlitzen: quer über beide Schlitze einer Lasche 14,05 (9073), längs über die Schlitze beider Laschen
  49,67 (9077). Hergeleitet (Außenkante–Außenkante, Schlitz ≈ 4,05 bei Standard-Querabstand 10,0): längs Mitte–Mitte
  ≈ 45,6. Die Vorlage-Grundplatte hat 48,0 × 10,4 (MG996R). Deshalb vier Lehren mit 45,6 / 46,8 / 48,0 / 49,5.

Lehre = Platte mit Fenster auf zwei Beinen (der Servo steht darin, Abtrieb oben). M3-Schrauben von unten durch die
Platte greifen in die Rundungen der U-Schlitze: Bei der richtigen Lehre sitzen alle vier Schrauben am Schlitzgrund,
bei zu kleinem Abstand passt der Servo nicht hinein, bei zu großem bleibt sichtbar Luft am Schlitzgrund.
Die richtige Lehre ist zugleich der Kalibrierrahmen (Vorlage: calibrate.py, Pulse für −90° / +90° je Servo).

Winkelscheibe: liegt auf der Gehäuseoberseite, Loch über den Sockel, zwei Finger greifen die Gehäusebreite → zentriert
auf der Welle, verdreht sich nicht. Skala −135…+135°, Striche alle 5°, lang alle 15°, Zahlen alle 45°.
Zeiger: Nabe mit Senkung Ø 6,2 über dem Zahnkranz, M3-Schraube in die Welle klemmt ihn. Ein schief aufgesetzter Zeiger
stört nicht: Kalibriert wird der Unterschied −90° → +90°, die Mitte ist der Mittelwert der beiden Pulse.

Druck: Lehre mit der Platte aufs Bett (Oberseite im Gebrauch = Bettseite, glatt), Beine stehen nach oben.
Scheibe flach, Schrift oben. Zeiger flach.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, FontStyle, Pos, Rot, Text, export_stl, extrude

HIER = Path(__file__).resolve().parent.parent
BREITE, SOCKEL_D, ZAHN_D = 20.2, 15.95, 5.99
LASCHE_UNTEN = 29.19 - 2.57            # 26,62 über dem Boden
QUER = 10.0                            # Standard; Vorlage 10,4 → Schraube M3 (Loch 3,3) in Schlitz ≈ 4,05 verträgt beides
ABSTAENDE = [45.6, 46.8, 48.0, 49.5]

PLATTE_D, BEIN_H = 3.0, LASCHE_UNTEN + 3.0     # Beine: Servo hängt mit 26,6 mm unter der Platte, 3 mm Luft zum Tisch
FENSTER = (40.8, 20.8)                          # Gehäuse 40 × 20,2 + Spiel (Etikett 40); 45,6er-Lehre: 0,75 mm Wand zum Loch


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def zyl(x, y, z0, z1, d):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def schrift(t, x, y, z, g, dicke, drehung=0.0, rot_x=0.0):
    s = extrude(Text(t, font_size=g, font="Arial", font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER)), dicke)
    return Pos(x, y, z) * Rot(rot_x, 0, drehung) * s


def lehre(abstand):
    """Koordinaten im Druck: Platte z 0…3 auf dem Bett, Beine nach oben (im Gebrauch umgedreht)."""
    L = abstand + 18.0
    p = box(-L / 2, L / 2, -15, 15, 0, PLATTE_D)
    p -= box(-FENSTER[0] / 2, FENSTER[0] / 2, -FENSTER[1] / 2, FENSTER[1] / 2, -1, PLATTE_D + 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p -= zyl(sx * abstand / 2, sy * QUER / 2, -1, PLATTE_D + 1, 3.3)
    for sx in (-1, 1):                                   # Beine an den Schmalseiten, außen an der Platte
        p += box(sx * L / 2 - (3.0 if sx > 0 else 0), sx * L / 2 + (0 if sx > 0 else 3.0), -15, 15, 0, BEIN_H)
    # Beschriftung auf der Außenseite eines Beins (senkrecht, druckt sauber), 0,6 mm tief
    t = f"{abstand:.1f}".replace(".", ",")
    p -= Pos(L / 2 - 0.6, 0, BEIN_H / 2) * Rot(90, 0, 90) * extrude(
        Text(t, font_size=7, font="Arial", font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER)), 1.0)
    return p


def winkelscheibe():
    r_aus, d = 46.0, 2.0
    s = zyl(0, 0, 0, d, 2 * r_aus) - zyl(0, 0, -1, d + 1, SOCKEL_D + 0.4)
    # Finger nach unten (im Druck: Scheibe flach auf dem Bett, Finger wären in der Luft) → Finger als eigenes Teil
    for a in range(-135, 136, 5):
        lang = a % 15 == 0
        r0 = r_aus - (7.0 if lang else 4.0)
        w = math.radians(90 - a)                         # 0° zeigt nach +y (längs zum fernen Gehäuseende)
        s += Pos((r0 + r_aus - 1.0) / 2 * math.cos(w), (r0 + r_aus - 1.0) / 2 * math.sin(w), d) * Rot(0, 0, math.degrees(w)) * \
            Box(r_aus - 1.0 - r0, 0.8 if lang else 0.5, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if a % 45 == 0:
            s += schrift(f"{a:+d}" if a else "0", (r_aus - 13.0) * math.cos(w), (r_aus - 13.0) * math.sin(w), d, 4.2, 0.6,
                         drehung=math.degrees(w) - 90)
    return s


def scheibenhalter():
    """Klemmstück unter der Scheibe: zwei Finger fassen die Gehäusebreite (20,2 + 0,3 Spiel). Wird mit der Scheibe
    verklebt oder per Steg-Nut gesteckt; im Druck flach (Steg unten, Finger oben)."""
    innen = BREITE + 0.3
    h = box(-12, 12, -(innen / 2 + 2.4), innen / 2 + 2.4, 0, 2.0) - zyl(0, 0, -1, 3, SOCKEL_D + 0.4)
    for sy in (-1, 1):
        y0 = sy * innen / 2
        h += box(-8, 8, min(y0, y0 + sy * 2.4), max(y0, y0 + sy * 2.4), 0, 10.0)
    return h


def zeiger():
    """Druckt kopfüber: Arm flach auf dem Bett, Senkung für den Zahnkranz oben offen (keine Brücke).
    Im Gebrauch umgedreht: Senkung sitzt auf dem Zahnkranz, Arm liegt oben."""
    hub = zyl(0, 0, 0, 4.0, 12.0) - zyl(0, 0, -1, 5, 3.3) - zyl(0, 0, 2.0, 5, 6.2)
    arm = box(0, 40.0, -2.0, 2.0, 0, 1.6)
    spitze = box(40.0, 43.5, -0.5, 0.5, 0, 1.6)
    gegen = box(-14.0, 0, -2.5, 2.5, 0, 1.6)
    return hub + arm + spitze + gegen


if __name__ == "__main__":
    aus = Path(sys.argv[1]) if len(sys.argv) > 1 else HIER / "druck/welle5"
    aus.mkdir(parents=True, exist_ok=True)
    teile = {f"lehre_{str(a).replace('.', '_')}": lehre(a) for a in ABSTAENDE}
    teile.update({"winkelscheibe_1": winkelscheibe(), "winkelscheibe_2": winkelscheibe(),
                  "scheibenhalter_1": scheibenhalter(), "scheibenhalter_2": scheibenhalter(),
                  "zeiger_1": zeiger(), "zeiger_2": zeiger()})
    for n, t in teile.items():
        bb = t.bounding_box()
        t = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * t
        export_stl(t, str(aus / f"{n}.stl"))
        print(f"{n:22s} {t.volume / 1000 * 1.27:5.1f} g  {bb.size.X:.1f} × {bb.size.Y:.1f} × {bb.size.Z:.1f}  gültig={t.is_valid}")
