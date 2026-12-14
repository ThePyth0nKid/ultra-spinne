# Kabelplan Ultra-Spinne (lebend)

Stand 28.11.2026. Plan: `docs/plan_2026-11-28_kabel.md`. Was mit **offen** markiert ist, wartet auf Messungen (Phase A).
Entscheidungen Nelson 28.11.: Beine steckbar · Tischbetrieb mit Akku oder Netzteil · vorgesehen: Schwenkkopf, Licht, Radar/Sensoren, externe WLAN-Antennen, Lautsprecher + Mikrofon.

## 1 Stromlaufplan

```
 Akku 2S 7,4 V 6200 mAh (T-Plug → Adapter)          Labornetzteil (Bananenstecker → XT60-Adapter, Tischbetrieb)
              └──────────────┬──────────────────────────────┘
                      XT60-Buchse am Rumpf
                             │
                      Hauptschalter  →  Hauptsicherung (offen: 20–30 A, nach Messung)
                             │
                        Verteiler
     ┌───────────────────────┼──────────────────────────┬─────────────────────────────┐
 Servo-Zweig             Jetson-Zweig                5-V-Zweig                     Messung
 Variante 1: 2S direkt   Aufwärtswandler → 12 V ≥ 3 A  Abwärtswandler 5 V ≥ 5 A    Akkuspannung + Gesamtstrom
 Variante 2: 7,4 V/≥20 A Hohlstecker 5,5/2,5 mm        Servo2040-Logik, Kopfservos,   (Servo2040 oder INA228)
 (offen, Messung A2)                                   Nano + LEDs, Lautsprecher
   │
   ├─ ≤ 10 A: über die Schraubklemme der Servo2040 (Leiterbahn „Separate USB and Ext. Power“ trennen)
   └─ > 10 A: zwei Stromschienen links/rechts mit je eigener Sicherung, Servo2040 nur Signal + Masse
```

**Querschnitte (vorläufig):** Akku bis Verteiler 2,5 mm² (14 AWG) · Servo-Schienen 1,0–1,5 mm² · Jetson 0,75 mm² · 5 V 0,5 mm² · Signale und Fußschalter 0,14 mm² (26 AWG).
**Akku-Grenzen:** 2S voll 8,4 V, Warnung unter 6,4 V, aus unter 6,0 V. `voltage_min` und `current_max` in `config.yml` nach der Messung setzen.
**Massen:** Alle Zweige teilen eine gemeinsame Masse am Verteiler (Sternpunkt). UART Jetson ↔ Servo2040 braucht sie zwingend.

## 2 Signalplan

| Verbindung | Weg | Stecker | Status |
|---|---|---|---|
| Jetson ↔ Servo2040 | UART: Jetson-Header Pin 8 (TX) → GP21, Pin 10 (RX) ← GP20, Pin 6 GND, am Qwiic-Stecker der Servo2040, 921600 Bd | Qwiic auf Dupont 3-polig | Firmware so vorhanden |
| 18 Beinservos | Servo2040 Kanal 0–17 (Tabelle 3) | Servostecker 3-polig 2,54 mm | |
| 6 Fußschalter | Servo2040 Sensoreingang 0–5, Schalter (C, NO) mit Pull-Widerstand | 3-polig 2,54 mm | Firmware-Erweiterung nötig |
| Lagesensor GY-521 | I²C am Jetson (Pin 3 SDA, Pin 5 SCL, 3,3 V) | Dupont 4-polig | Qwiic ist durch UART belegt |
| Kopfservos 2 × MG90S | Jetson-PWM Pin 32/33, Strom aus 5 V | Servostecker | Servos noch kaufen/finden |
| Licht: Riss-WS2812 + Augen | Arduino Nano am Jetson-USB (5-V-Logik) | JST-XH 3-polig | Teile auf Bestellliste |
| Radar LD2450, Ultraschall | USB-UART am Jetson bzw. am Nano | JST/Dupont | kaufen |
| Osmo | USB-C am Jetson | USB-C-Kabel, abgewinkelt | |
| Lautsprecher + Mikrofon | USB-Soundkarte am Jetson, 3-W-Lautsprecher, Mikrofon | USB, Klinke | kaufen |
| WLAN | 2 × U.FL → SMA-Pigtail, Antennen außen | SMA | kaufen |

## 3 Kanäle und Beschriftung

Kabel-ID = Bein + Gelenk: **L1…L6** (Bein) und **C** Hüfte, **F** Femur, **T** Tibia, **S** Fußschalter. Beispiel: `L4-T` = Tibia-Servo hinten links.

| Bein | Lage | Servo2040-Kanäle C / F / T | Sensoreingang S |
|---|---|---|---|
| L1 | vorne rechts | 0 / 1 / 2 | 0 |
| L2 | Mitte rechts | 3 / 4 / 5 | 1 |
| L3 | hinten rechts | 6 / 7 / 8 | 2 |
| L4 | hinten links | 9 / 10 / 11 | 3 |
| L5 | Mitte links | 12 / 13 / 14 | 4 |
| L6 | vorne links | 15 / 16 / 17 | 5 |

Kanäle aus `vorlage/H-0996-Controller/hexapod/config/config.yml:119-125` (front_right … front_left).

## 4 Bein: Wege, Steckstelle, Längen

- **Steckstelle am Rumpf** je Bein, 20 mm innerhalb des Hüftgelenks, in einer gedruckten **Bein-Steckleiste**. Dort enden die 3 Servokabel und das Fußkabel, beschriftet.
- **Körperkabel:** kurze 3-polige Kabel von der Steckleiste zur Servo2040. 18 Servo-Kabel und 6 Fuß-Kabel, selbst gecrimpt.
- **Fußschalter:** 2 Adern 0,14 mm² an C und NO **angelötet**, mit Schrumpfschlauch. Flacher Kabelkanal im Fuß zur Tibia hin, kein Stecker im Fuß.
- **Clips** auf Femur und Tibia. **Schlaufen** an jedem Gelenk (Werte aus `werkzeug/kabellaengen.py`): Hüfte 18 mm, Femur 43 mm, Tibia 39 mm.

Kabellängen (berechnet, `docs/kabel_laengen.md`):

| Kabel | Steckleiste → Gerät | Körper: Steckleiste → Servo2040 |
|---|---|---|
| C Hüftservo | 51 mm | vorne 134–140 mm, Mitte 72–80 mm, hinten 71–72 mm |
| F Femurservo | 144 mm | wie oben |
| T Tibiaservo | 264 mm | wie oben |
| S Fußschalter | 408 mm | wie oben |

**Offen (Messung A3):** Länge des Original-Servokabels. Ist es ≥ 264 mm, reicht es bei jedem Servo bis zur Steckleiste ohne Verlängerung.

## 5 Stecker-Standard (Vorschlag, wird an die Crimpzangen angepasst)

| Wofür | Stecker | Warum |
|---|---|---|
| Hauptstrom Akku/Netzteil | XT60 | verpolsicher, 60 A, Standard bei LiPo |
| Wandler-Zweige | XT30 | klein, verpolsicher |
| Servos, Fußschalter, Sensoren | Dupont 2,54 mm 3-polig (Servo-Norm, Plus in der Mitte) | passt direkt auf Servo2040 und Servos |
| Licht | JST-XH 3-polig | rastet ein, kann nicht abvibrieren |
| Jetson-Strom | Hohlstecker 5,5/2,5 mm | Jetson-Buchse |

## 6 Rumpf-Platz (fließt in Deck V2 / Hinterleib)
Akku (Maße offen), Hauptschalter, Sicherung, Verteiler, 3 Wandler, Nano. Kabeldurchlässe im Deck je Bein, Hals-Durchführung für den Schwenkkopf (±90°), Platz für den Lautsprecher mit Schallöffnung, ein Mikrofon-Loch, 2 SMA-Bohrungen.

## 7 Offene Messungen (Phase A)
1. Servostrom bei 6,0 V (Lernbuch Kapitel 1, Servotester)
2. Servostrom bei 7,4 V und kurz 8,4 V (Arduino-Sketch `werkzeug/servo_puls/servo_puls.ino`)
3. Original-Servokabel: Länge ab Gehäuse
4. Akku Zeee: L × B × H, Kabelaustritt
5. Anzahl D2F-L-Schalter
6. Fotos: Crimpzangen mit Einsätzen, Litze, Stecker, LiPo-Ladegerät
