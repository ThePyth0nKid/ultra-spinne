# Ultra-Spinne: Gesamtplan (Hardware, Software, Lernstufen)

## Context
Nelson will Hardware, Software, Strom und Energie verstehen, indem wir zusammen einen eigenen Spinnenroboter bauen, im IGOULTRA-Universum, Schritt für Schritt. Am Ende soll das Projekt richtig stark sein. Er hat 18 Servos (GXservo QY3240MG, 36 kg·cm bei 6 V, 70 g, 40 × 20 × 40,7 mm), eine Servo2040, einen Jetson Orin Nano mit DJI Osmo Action 5 Pro als Kamera, einen Bambu P2S mit AMS 2 (im LAN-Modus erreichbar, MQTT-Status geht), schwarzes PETG, einen Sortierkasten voller Sensoren und ein Multimeter. Das Labornetzteil Kiprim DC310S ist bestellt.
Als Vorlage dient H-0996 (ggldnl): STEP-Dateien, die Firmware für die Servo2040 übernimmt Gangarten und Beinrechnung, der Kopf ist in Python geschrieben, die Simulation läuft schon am Mac. Die Vorlage ist für MG996R gebaut (Schraubenbild unten 35,5 × 15 mm, Breite 19,5 mm) und passt deshalb nicht genau. Wünsche von Nelson: millimetergenau, wenig Verzögerung, stabil, neueste Sensoren wie Radar.

## Architektur (geringste Verzögerung, stabil)
Drei Ebenen. Jede Ebene läuft weiter, auch wenn die Ebene darüber ausfällt.
1. **Reflexe: Servo2040**, Firmware aus der Vorlage. Sie rechnet die Gangarten, die Beinstellungen und die Zustände Stehen, Gehen, Sitzen mit 50 Hz. Dazu kommen ein Watchdog (ohne Herzschlag bleibt sie stehen), Strom- und Spannungsabschaltung, Messwerte und die eingebauten LEDs.
2. **Gehirn: Jetson** auf der Spinne, per USB-Seriell mit der Servo2040 verbunden. Hier läuft der Dienst `spinne-gehirn` in Python und nutzt den vorhandenen `HexapodClient` (`vorlage/H-0996-Controller/hexapod/client.py`). Er bündelt Steuerbefehle, Kamera, Erkennung und Sensoren.
3. **Zentrale: Web-Seite**, ausgeliefert vom Jetson. Du öffnest sie im WLAN auf Handy, iPad oder Mac, installieren musst du nichts.
   - Steuerung und Messwerte laufen über WebSocket (Strom, Spannung, Lage, Akku, Zustand).
   - Das Bild der Osmo kommt über **WebRTC**, mit der geringsten Verzögerung im Browser, etwa 100–200 ms. Die H.264-Hardware des Jetson übernimmt die Kodierung.
   - **Steuerung mit der geringsten Verzögerung: ein Gamepad per Bluetooth direkt am Jetson.** Das läuft auch ohne WLAN. Die Seite ist dann Anzeige und Zweitsteuerung.
   - Totmannschalter am Gamepad: R1 halten, sonst stoppt die Spinne. Dazu ein Not-Aus-Knopf auf der Seite.
4. **Später: ROS2 Humble** auf dem Jetson (L4T 36 = Ubuntu 22.04) für Karten und Navigation, wenn Lidar und Selbst-Erkunden kommen. Der Erbauer hat ROS2-Pakete vorbereitet. Bis dahin reicht schlankes Python.
5. **Cluster mit externer Grafikkarte:** Simulation und Lernen in der Simulation (Gangarten, Nachtraining der Erkennung), nicht auf der Spinne selbst.

## Sensoren: Bestand und Ausbau
**Schon vorhanden:**
- Osmo als Sehen (YOLOE läuft am Jetson schon mit 30 FPS)
- GY-521 (MPU6050) für Lage und Sturz
- Ultraschall für Abstand nach vorn
- Bewegungsmelder (PIR)
- DHT11 für Temperatur und Luftfeuchte
- RFID für „Ausweis-Karten“, die eine Aktion auslösen
- Servo2040 mit 6 Sensor-Eingängen und eigener Strommessung
- 2× ESP32-S3: WLAN-Sensing wie im Projekt RuView, sozusagen ein „Radar“ über WLAN

**Ausbaustufen** (Nelson kauft, Reihenfolge nach Nutzen):
1. **Radar mit 24 GHz, LD2450:** verfolgt bis zu 3 Menschen mit Richtung und Abstand, auch im Dunkeln und durch dünne Wände. Günstig, hängt per UART am Jetson.
2. **2D-Lidar** (zum Beispiel LD19 oder RPLIDAR C1): eine Karte vom Raum, damit die Spinne selbst erkunden kann (SLAM mit ROS2).
3. **ToF-Sensor mit 8×8 Zonen, VL53L5CX:** ein kleines Tiefenbild nach vorn gegen Stolperkanten und Treppen.
4. **Fußkontakt-Sensoren** (Mikroschalter oder Drucksensor in den Füßen): Die Spinne spürt den Boden und passt sich unebenem Gelände an.
5. **Wärmekamera MLX90640:** „Wärmeblick“ als IGOULTRA-Fähigkeit.
6. **Mikrofon-Array:** Sprachbefehle und hören, aus welcher Richtung ein Geräusch kommt.

Preise und genaue Modelle prüfe ich vor jeder Kaufempfehlung aktuell.

## Strom und Energie (Lernfaden durch das ganze Projekt)
- **Servos:** am Labornetzteil einzeln vermessen: Ruhestrom, Laststrom, Blockierstrom bei 6,0 / 6,8 / 7,4 V. Ich zeichne live über USB auf. Daraus wird der Strombedarf der ganzen Spinne berechnet.
- **Akku:** voraussichtlich 2S LiPo (vollgeladen 8,4 V, über dem Maximum der Servos) mit Spannungsregler ≥ 20 A für die Servos. Der Jetson bekommt einen eigenen Wandler. Seinen genauen Eingangsbereich prüfe ich am Datenblatt, bevor wir etwas bestellen.
- **Messen:** Die Servo2040 meldet Spannung und Strom. Die Zentrale zeigt Watt, Wattstunden und „Energie pro Meter“.
- **Einstellungen:** `current_max` (heute 12 A) und `voltage_min` in `config.yml` passen wir auf gemessene Werte an.

## Phase 0: jetzt, ohne neue Hardware
1. **Projekt anlegen:** `~/projects/experiments/ultra-spinne` wird ein Git-Repo mit `README.md` (Ziel, Stand, Entscheidungen), `vorlage/` als Klone, `cad/`, `druck/`, `werkzeug/`, `gehirn/`, `docs/messungen/`. Lizenz-Hinweis CERN-OHL-W mit Nennung des Erbauers. Hochladen auf GitHub erst nach Nelsons Ja.
2. **CAD per Code (build123d, `.cad`-Umgebung steht):**
   - `cad/servo_masse.py`: alle Servo-Maße als einstellbare Werte, aus Etikett und Fotos vorbelegt und mit „geschätzt“ markiert.
   - `cad/teile.py`: lädt die STEP-Dateien der Vorlage (`vorlage/H-0996-Hardware/CAD/step/parts/*.step`), ersetzt die Servo-Tasche und das Schraubenbild unten (`servo_mod`) und baut daraus STL und 3MF.
   - **Passtest-Streifen:** 3 Servo-Taschen mit +0,1 / +0,2 / +0,3 mm Spiel, dazu eine Lochplatte für das Schraubenbild unten.
   - Werkzeug zum Messen vorhanden: `werkzeug/step_analyse.py`.
3. **Maße aus Fotos:** Nelson legt den Servo auf Karopapier und fotografiert senkrecht von oben und von unten. Ich lese die Maße heraus, Genauigkeit etwa 0,3 mm. Die endgültigen Maße kommen mit dem Messschieber.
4. **Drucker:** `werkzeug/drucker/bambu.py` (Status geht) bekommt dazu:
   - `hochladen` per FTPS auf Port 990
   - `drucken` per MQTT-Befehl `project_file`
   - `kamera` für ein Bild der Druckerkamera, damit ich den ersten Layer prüfen kann

   Falls die Firmware das ablehnt, schaltet Nelson am Display den Entwicklermodus ein. Sonst bleibt es beim Druckknopf in Bambu Studio, das ich dann über Homebrew installiere. Jeder Druckstart nur nach Nelsons Ja.
5. **Simulation mit unseren Werten:**
   - in einer Kopie der URDF die Servomasse auf 70 g setzen
   - in einer Kopie von `interface.py` die Kraft auf 3,5 Nm setzen
   - Gewicht für Jetson (etwa 180 g), Osmo (etwa 145 g) und Akku (etwa 250 g) dazurechnen

   Danach mit `werkzeug/sim_fotos.py` prüfen: Steht sie stabil, und wie tief sinkt der Körper?

## Phase 1–6: Ausblick (je eigener Plan, wenn wir dort sind)
1. **Netzteil und Messschieber da:**
   - genaue Maße nehmen und den Passtest drucken (Test in PLA)
   - erster Servo am Kiprim mit Live-Kurve: **Lektion Strom**
   - Firmware der Servo2040 am Mac bauen und aufspielen (Pico SDK)
   - Servo kalibrieren (500–2500 µs)
2. **Ein Bein in PETG:** drei Servos, Steuerung vom Mac per USB, Strom je Gelenk messen. **Lektion Leistung.**
3. **Ganze Spinne:**
   - alle Teile in schwarzem PETG, Füße und Akzente farbig, eventuell Füße aus TPU für mehr Halt
   - Stromversorgung bauen, mit Akku laufen. **Lektion Energie.**
4. **Gehirn und Zentrale:** Dienst auf dem Jetson, Gamepad per Bluetooth, Web-Zentrale mit WebRTC-Bild und Messwerten, Osmo und YOLO, Kopf schaut zu erkannten Menschen. **Lektion Software.**
5. **Sinne und Selbst-Erkunden:**
   - Lagesensor (Sturz erkennen, Körper waagerecht halten), Ultraschall und ToF zum Ausweichen
   - dann Radar (Menschen verfolgen) und Lidar mit ROS2 (Karte, selbst erkunden)
   - WLAN-Sensing mit den ESP32-S3
6. **IGOULTRA-Look und Auftritt:** Haube mit Logo, leuchtende Augen (LEDs der Servo2040 und ein LED-Streifen), Töne, Stream-Overlay, Name und Figur im Universum.

Die **Labor-Seite** wächst mit: Jede Phase bekommt ein Experiment mit echten Messwerten aus Netzteil und Servo2040.

## Wichtige Dateien
- Vorlage: `vorlage/H-0996-Hardware/CAD/step/parts/{motor_bracket,servo_mod,base,femur,tibia}.step`, `vorlage/H-0996-Controller/hexapod/{client.py,config/config.yml}`, `vorlage/H-0996-Firmware/src/`, `vorlage/H-0996-Simulation/simulation/bullet/interface.py`
- Eigene, schon da: `werkzeug/sim_fotos.py`, `werkzeug/step_analyse.py`, `werkzeug/drucker/{bambu.py,code_setzen.sh}`
- Neu: `cad/servo_masse.py`, `cad/teile.py`, `druck/*.3mf`, `README.md`

## Grenzen
- Nur Kleinspannung anfassen, keine Arbeit an 230 V.
- Zugangsdaten nur über `code_setzen.sh` bzw. den Skill `zugangsdaten-sicher`, nie im Chat.
- Druckstart, Käufe, Hochladen auf GitHub und Einstellungen am Drucker nur mit Nelsons Ja; Kaufen macht Nelson selbst.
- Den Windows-PC nicht stören.

## Verifikation (Phase 0)
- `cad/teile.py` erzeugt STL und 3MF. Ich messe sie mit `step_analyse.py` nach (Taschenbreite = Servo + Spiel, Lochabstände = gemessene Werte) und rendere ein Vorschaubild, das ich mir ansehe.
- Der Drucker meldet nach dem Hochladen die Datei. Nach Nelsons Ja startet der Druck, `bambu.py status` zeigt RUNNING und den Fortschritt, das Kamerabild zeigt den ersten Layer.
- Die Simulation mit schwerem Aufbau: Die Spinne steht und läuft 20 s, ohne umzukippen. Die Bilder liegen in `bilder/sim-02/`.
