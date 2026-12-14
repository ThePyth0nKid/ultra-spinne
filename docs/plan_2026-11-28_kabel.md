# Ultra-Spinne: Kabel- und Stromplan (erst planen, dann drucken)

## Context
Beim Start der Serienfüße fiel auf, dass oben im Fuß kein Platz für Anschlüsse ist. Daran zeigte sich: Es gibt noch keinen durchdachten Kabelplan. Offen sind Stecker, Wege, Stromzweige und Platz im Rumpf. Der Fußdruck ist gestoppt (0 %, kein Material verbraucht). Nelson will erst die ganze Verkabelung durchplanen, dann wieder drucken.

Nelsons Entscheidungen vom 28.11.:
- Beine sind **steckbar** am Rumpf.
- **Tischbetrieb** mit Akku oder Labornetzteil über dieselbe Buchse.
- Vorgesehen werden **Schwenkkopf, Licht (Riss + Augen), Radar/Sensoren, externe WLAN-Antennen, Lautsprecher + Mikrofon**.

Fakten, die den Plan bestimmen:
- **Servo2040** (Händlertext): Schraubklemmen für Servostrom **max. 10 A Dauerstrom**, Verpolschutz, Servos bis 11 V. Über 5 V muss die Leiterbahn „Separate USB and Ext. Power“ getrennt werden, dann bekommt die Logik eigene 5 V (Header oder USB). Dazu 6 Analog-Eingänge und ein Qwiic-Anschluss.
- **Firmware der Vorlage:**
  - Kanäle: FR 0–2, MR 3–5, RR 6–8, RL 9–11, ML 12–14, FL 15–17 (je Coxa, Femur, Tibia) (`vorlage/H-0996-Controller/hexapod/config/config.yml:119-125`).
  - Host-Verbindung per **UART auf dem Qwiic-Stecker** (GP20/21, 921600 Bd) (`H-0996-Firmware/config.hpp:178-195`). Der Qwiic-Anschluss ist damit belegt.
  - Die 6 Sensoreingänge sind ungenutzt, Fußschalter brauchen eine Firmware-Erweiterung.
  - `CURRENT_MAX` liegt bei 12 A, der Hardware-Überstromschutz der Platine funktioniert laut Kommentar nicht.
- **Geometrie** (URDF, mm, vorne = +y):
  - Coxa-Gelenke bei (±56,9 | ±82,2) und (±70,7 | 0), z 31.
  - Servo2040 unter dem Deck bei (0, −32), Jetson auf dem Deck bei (0, 5).
  - Vorhandene Durchlässe im Deck: hinten x ±12, y −68…−60; links und rechts x ±48…56, y ±15.
  - Hinterleib: y −74…−192, bis 120 breit, unten offen.
- **Vorhanden:** LiPo Zeee 2S 7,4 V 6200 mAh 60C (T-Plug), Kiprim DC310S (10 A), Lötstation YIHUA 926, D2F-L-Schalter (Anzahl offen), Crimpzangen (Fotos offen).
- **Servo:** QY3240MG HV, 6–7,4 V laut Etikett, Stromaufnahme unbekannt.

## Phase A: Messen, bevor entschieden wird (Nelson, mit Labor-Seite)
1. **Servostrom bei 6,0 V** mit dem Servotester (Lernbuch Kapitel 1): Ruhe, Halten, Bewegung, Last bis CC.
2. **Servostrom bei 7,4 und 8,4 V:** Der Tester verträgt nur 6 V. Deshalb gibt hier ein **Arduino Uno R4** die Pulse: Servo direkt am Netzteil, gemeinsame Masse. Claude bereitet den Sketch und eine Lektion vor. Bei 8,4 V nur kurz und mit Strombegrenzung testen. Die Frage dahinter: Darf der 2S-Akku die Servos direkt versorgen?
3. **Maße:** Länge des Servokabels ab Gehäuse, Akku (L × B × H, Lage der Kabel), Anzahl der D2F-L-Schalter.
4. **Fotos:** Crimpzangen mit Einsätzen, vorhandene Litze und Stecker, LiPo-Ladegerät.

## Phase B: Der Plan (Claude), Ergebnis `docs/kabelplan.md` + Lernbuch Kapitel 2
### B1 Stromlaufplan
- **Einspeisung:** XT60-Buchse am Rumpf. Der Akku bekommt einen Adapter T-Plug → XT60 (oder umlöten). Für das Netzteil gibt es ein Adapterkabel Bananenstecker → XT60, für den Tischbetrieb. Danach folgen **Hauptschalter** und **Hauptsicherung**. Bemessung nach A1/A2.
- **Verteiler** (gedruckte Halterung, Hebelklemmen oder kleine Verteilerplatine). Von dort gehen die Zweige ab:
  1. **Servos:**
     - **Variante 1:** 2S direkt, falls A2 zeigt, dass die Servos 8,4 V vertragen.
     - **Variante 2:** Abwärtswandler auf 7,4 V, ≥ 20 A.
     - Ergibt A1/A2 mehr als 10 A, fließt der Servostrom **nicht durch die Servo2040**, sondern über zwei abgesicherte Stromschienen (links und rechts je 9 Servos). Die Servo2040 bekommt dann nur Signal und Masse. Die Strommessung übernimmt ein INA228-Modul am Jetson.
  2. **Jetson:** Aufwärtswandler 2S → 12 V, ≥ 3 A, Hohlstecker 5,5/2,5.
  3. **5 V:** Abwärtswandler ≥ 5 A für die Logik der Servo2040 (Leiterbahn getrennt), Kopfservos, LEDs und Lautsprecher-Verstärker.
- **Querschnitte:** Akku bis Verteiler 2,5 mm² (14 AWG), Servo-Zweige 1,0–1,5 mm², Jetson 0,75 mm², 5 V 0,5 mm², Signale 0,14 mm². Endgültig nach den Messwerten.
- **Überwachung:** Akkuspannung messen, unter 6,4 V Warnung, unter 6,0 V aus. `config.yml` `voltage_min` und `current_max` auf die Messwerte setzen.

### B2 Signalplan (wer spricht mit wem)
| Verbindung | Weg | Stecker |
|---|---|---|
| Jetson ↔ Servo2040 | UART: Jetson-Header Pin 8/10/6 → Qwiic (über Kreuz), 921600 Bd | Qwiic-Kabel auf Dupont |
| 18 Beinservos | Servo2040 Kanal 0–17 laut Tabelle | Servostecker 3-polig |
| 6 Fußschalter | Servo2040 Sensoreingang 0–5 (Schalter mit Pull-Widerstand, **Firmware-Erweiterung**) | 3-polig wie Servo |
| Lagesensor GY-521 | I²C am Jetson (Pin 3/5), weil Qwiic für UART belegt ist | Dupont 4-polig |
| Kopf-Servos (2 × MG90S) | Jetson-PWM Pin 32/33, Strom aus 5 V | Servostecker |
| Licht (Riss-WS2812, Augen) | Arduino Nano am Jetson-USB als Licht-Steuerung (5-V-Logik, kein Pegelwandler) | 3-polig JST |
| Radar LD2450, Ultraschall | USB-UART-Adapter am Jetson bzw. Nano | JST/Dupont |
| Osmo | USB-C am Jetson | USB-Kabel, abgewinkelt |
| Lautsprecher + Mikrofon | kleine USB-Soundkarte am Jetson + 3-W-Lautsprecher + Mikrofon (später I²S möglich) | USB, Klinke |
| WLAN | 2 × U.FL → SMA-Pigtail, Antennen außen am Kopf oder Rumpf | SMA |

### B3 Kabelwege und Stecker am Bein
- **Je Bein eine Steckstelle am Rumpf** neben dem Coxa-Halter: 3 Servostecker + 1 Fußstecker, in einer gedruckten **Bein-Steckleiste**, damit nichts herausrutscht und jedes Kabel beschriftet ist (L1…L6, C/F/T/S).
- **Fußschalter:** 2 Adern (C, NO) **angelötet** mit Schrumpfschlauch. Im Fuß nur ein flacher Kabelausgang, der Stecker sitzt an der Steckleiste am Rumpf. Der Fuß braucht also keinen Stecker-Raum, nur einen Kanal für 2 × 0,14 mm².
- **Wege:** Kabel laufen am Femur und an der Tibia in **gedruckten Clips**. An jedem Gelenk gibt es eine **Schlaufe**, ihre Länge folgt aus dem Bewegungsbereich (Coxa ±35°, Femur −90…+60°, Tibia −125…0°). Rechenwerkzeug: `werkzeug/kabellaengen.py` (neu). Es nutzt die URDF-Kette und die Gelenkgrenzen, auf Basis von `werkzeug/bein_sweep.py`, und ergibt die Längen je Kabel, die nötigen Verlängerungen und die Schlaufenlängen.
- **Kabelliste** (ID, von, nach, Länge, Querschnitt, Farbe, Stecker beidseitig) in `docs/kabelplan.md`, dazu Beschriftungsschema.
- **Stecker-Standard** abgestimmt auf Nelsons Crimpzangen (A4). Vorschlag: Dupont 2,54 für Servos und Sensoren, JST-XH für Licht, XT60 für den Hauptstrom, XT30 für die Wandler-Zweige.

### B4 Platz im Rumpf (fließt in Deck V2 / Hinterleib)
- Akku im Hinterleib (Maße aus A3) oder unter der Grundplatte wie in der Vorlage. Entscheidung nach Schwerpunkt in der Simulation.
- Plätze für Verteiler, Hauptschalter, Sicherung, 3 Wandler und Nano. XT60 und Schalter von außen erreichbar.
- Kabeldurchlässe im Deck je Bein statt nur links und rechts. Hals-Durchführung für den Schwenkkopf mit Schlaufe für ±90° Drehung.
- Ein Platz für den Lautsprecher mit Schallöffnungen in der Schale, ein Mikrofon-Loch, SMA-Bohrungen.

### B5 Lernbuch Kapitel 2 „Strom und Kabel“
Gleiche Bauart wie Kapitel 1 (`lernbuch/index.html`, Artefakt (private Vorschau-Seite, nicht öffentlich)):
- Stromlaufplan als Baum (Akku → Schalter → Sicherung → Zweige) mit Strömen
- Bein-Kabelweg mit Schlaufen
- Signalplan
- Stecker-Übersicht mit Crimp-Anleitung
- Bestellliste

## Phase C: Bauteile entwerfen und drucken (erst nach Abnahme von B)
1. Fuß-Halter mit neuem flachen Kabelkanal: `cad/ultra_fuss_v2.py` (Kabelausgang zur Tibia hin), dann Serienfüße neu slicen.
2. Kabelclips für Femur und Tibia, Bein-Steckleiste (neu, `cad/kabel.py`), dazu ein Passtest mit echten Steckern.
3. Deck V2 / Hinterleib mit Plätzen aus B4 (mit Rumpfprüfung `werkzeug/rumpf_pruefen.py`).
4. Bestellliste an Nelson. Kaufen macht er.

## Verifikation
- Die Kabelliste deckt alle 18 Servos, 6 Fußschalter und jeden Verbraucher aus B2 ab. Die Summe der Zweigströme ist kleiner als die Sicherungen, und die Sicherungen sind kleiner als die Belastbarkeit der Querschnitte.
- `kabellaengen.py`: Länge je Kabel bei ausgestrecktem und eingeklapptem Bein, Schlaufe ≥ nötiger Weg + 10 %.
- Ein Bein wird probehalber mit Netzteil und Servo2040 verdrahtet (Tischbetrieb), Strom bei Bewegung über die Labor-Seite gemessen, und das Bein lässt sich am Rumpf abstecken.
- Lernbuch Kapitel 2 ist veröffentlicht, Nelson nimmt es ab.
- Alles in `docs/stand.md`, der Stückliste und der Inventur nachgezogen, Commits nach Nelsons Ja.
