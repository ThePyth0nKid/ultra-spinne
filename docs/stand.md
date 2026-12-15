# Ultra-Spinne: Stand, Maße, Entscheidungen

Lebendes Dokument. Jede Änderung an Maßen oder Entscheidungen kommt hierher und in einen Commit.
Koordinaten im Körperrahmen wie in der Simulation: Grundplatte `base.stl` z 0…14 mm, vorne = +y, rechts = +x.

## Gekaufte und gemessene Teile

| Teil | Maß | Quelle |
|---|---|---|
| Servo GXservo QY3240MG (18×) | 40 × 20 × 40,7 mm, 70 g, 36 kg·cm @ 6 V | gemessen / Datenblatt |
| Mikroschalter D2F-L (Fußsensor) | 12,86 × 6,44 mm (gemessen), Dicke 5,80, Lochabstand 6,5, Lochmitte 1,35 ab Beinchenkante | gemessen 25.11. + Datenblatt |
| Metallhebel des D2F-L | **5,95 mm breit** (breiter als das Gehäuse), Spitze schwingt über das Gehäuseende | gemessen 25.11. |
| Stahlstange | Ø 2 mm, 300 mm lang, wird gekürzt | Bestand |
| Jetson Orin Nano Super | 100 × 79 × 21 mm (inkl. Füße), Löcher ≈ 83 × 56,7 mm (±0,7), 9–20 V | Datenblatt + offenes Gehäuse v3.1a |
| Servo2040 | 62 × 42 mm, Löcher 2,7 mm (M2,5) | Datenblatt |
| DJI Osmo Action 5 Pro | 70,5 × 44,2 × 32,8 mm, 146 g, GoPro-Finger am Schnellwechsel-Adapter | Datenblatt |
| Drucker | Bambu P2S + AMS 2, Fach 1 PETG schwarz, Fach 2 PLA rot, Fach 3 PLA weiß | Status |

**Noch nachmessen:** Höhe des Osmo-Schnellwechsel-Adapters (Lochmitte Finger → Kameraauflage, angenommen 24 mm, `OSMO_UEBER_ACHSE`), Lage der 4 Gewindelöcher der oberen Versteifung (aus URDF: ±34,3 | 56,6 und ±34,3 | −59,4), Jetson-Löcher am echten Board, freie Hebelstellung des D2F-L.

## Fuß (`cad/ultra_fuss_v2.py`), Spiderbot-Prinzip mit Stahlstange

- Halter aus zwei Halbschalen über der Tibia-Spitze, Filament-Stift 1,75 mm quer (Bohrung 2,0).
- Schalter klipst auf zwei gedruckte Zapfen, Hebel nach unten.
- Rahmen (Fußspitze) mit Stange (Bohrung 2,4 in Steg und Polster, mit Sekundenkleber fixiert), Stange gleitet leicht in der Brücke (Bohrung 2,8).
- **Änderung 25.11. nach Passtest:** Hebel blieb dauerhaft gedrückt und klemmte seitlich.
  - Hebelraum 6,75 mm breit (vorher 5,6), an beiden Enden 2,8 mm Platz für die Hebelspitze, Halter 22 statt 17 mm breit.
  - Steg in Ruhe tiefer: Varianten 4,4 / 5,0 / 5,6 mm unter dem Schalter (vorher 3,2), Anschlag g = Ruhe − 1,5 → 2,9 / 3,5 / 4,1 mm.
  - Stangen 15,9 / 16,5 / 17,1 mm; Fuß sitzt 35,2 / 36,4 / 37,6 mm unter der Tibia-Spitze.
  - Oberer Steg 6,15 mm dick (vorher 5), trifft den Hebel auf ganzer Breite.
- Ausgabe: `druck/fuss3/` (je Variante halter_links, halter_rechts, rahmen).
- **Änderung 25.11. abends:** Stange ging nirgends durch (2,05 / 2,3 gedruckt zu eng) → Steg + Polstersitz 2,4, Gleitbohrung Brücke 2,8 („muss ganz leicht gehen“).
- **Passtest V3 (28.11.): Variante Ruhe 4,4 mm / Anschlag 2,9 reicht** (kleinste) → Serienfuß = `druck/fuss3/*_v4_4.stl`, Stange 15,9 mm, Fuß 35,2 mm unter der Tibia-Spitze.
- Firmware: Tibia um ≈ 35 mm verlängern.

## Rumpf (`cad/ultra_rumpf.py`), Richtung „B Jäger mit dem Riss von A“

| Teil | Druckmaß | ≈ g PETG | Druck |
|---|---|---|---|
| Jetson-Deck (Platte z 34–38, Kopfplattform vorn, Stiel hinten) | 144 × 225 × 12 | 109 | 1 |
| 4 Hülsen Ø 6,4 auf der oberen Versteifung, M3 × 25 | je 19,4 hoch | 2 | 1 |
| Kinn mit GoPro-Gegenstück (3 Finger, M5, Achse y 92 / z 30), 45°-Flansch | 76 × 48 × 18 | 25 | 1 |
| Kopfhaube um die Osmo, offenes Visier, 4 Spinnenaugen (2 × 5 mm, 2 × 3 mm LED) | 94 × 54 × 74 | 52 | 2 |
| Vorderkörper (z 38–80), Lüftungsgitter über dem Jetson, Riss | 144 × 133 × 42 | 78 | 2 |
| Hinterleib (flacher Bauch auf z 38), Riss | 120 × 118 × 60 | 45 | 3 |
| Bauchplatte (Elektronik, M3-Einsätze zum Stiel) | 54 × 113 × 8 | 15 | 3 |

- Alle Facetten eben: Schalen sind „ruled“ gelofted aus gleichförmig skalierten Querschnitten.
- Riss: 5-mm-Schlitz durch die Wand, innen Tasche 11 × 1 mm für COB-Streifen (WS2812, 5 V) und optional weißen Diffusor.
- Magnete 6 × 3 mm: Vorderkörper 4, Kopfhaube 4, Hinterleib 4 (je Gegenstück im Deck bzw. in der Bauchplatte, Pole beachten).
- Jetson auf 8-mm-Bolzen (Bohrung 3,6 für M2,5 + Mutter unten), Servo2040 unter dem Deck (Langlöcher), GY-521 auf Klebefeld bei (0, 14).
- Osmo-Neigung eingestellt 12° nach unten, Freiraum geprüft für 0–15°.

### Prüfung (`werkzeug/bein_sweep.py` → `freiraum.py` → `rumpf_pruefen.py`)
- Bein-Sweep: Coxa ±35°, Femur −90…+60°, Tibia −5/−60/−120°, 1.620 Stellungen.
- Ergebnis: jedes Teil ≥ 3 mm von allen Beinteilen; Deck-Unterseite exakt 3,0 mm über dem höchsten Coxa-Bügel (z 30,98).
- **Firmware-Grenzen deshalb Pflicht:** Coxa ±35°, Femur höchstens +60° nach oben.
- Hülsen stehen nur ≈ 1 mm neben den Ecken der Hüftservos (statisch, gewollt).

## Druckaufträge
| Auftrag | Datei | Zeit | Stand |
|---|---|---|---|
| Fuß V2 Passtest | `druck/fuss2/fuss2_passtest.gcode.3mf` | 47 min | gedruckt 25.11., Hebel klemmt → Fuß V3 |
| Fuß V3 Passtest (3 Varianten) | `druck/fuss3/fuss3_passtest.gcode.3mf` | 1:49 h | ersetzt durch Welle 1 |
| **Welle 1: Fuß V3 Passtest + Jetson-Lehre** | `druck/welle1/welle1_fuss3_lehre.gcode.3mf` | 2:00 h, 39 g | fertig 28.11. 14:50, alle Teile stehen (Kamerabild `druck/welle1/kamera/ende_FINISH.jpg`) |
| **Welle 2: Passtest Fuß A Kralle, 4 Kabelrohr-Clips, Steckleiste L1, Servohalter A+B** | `druck/welle2/welle2_passtest.gcode.3mf` | 2:00 h, 34,3 g | **gescheitert** 28.11. 21:17 bei 74 % (Spaghetti, von Nelson abgebrochen). Nutzbar nur bracket_B. Fotos Werkstatt Nr. 52–56 |
| **Welle 3 Probe: Fuß A (Schalen auf der Flanke, Rahmen), Tibia- und Femur-Clip** | `druck/welle3/welle3_probe.gcode.3mf` | 1:09 h, 16,4 g | Druck-Prüfung GELB (Rahmen: Brim), wartet auf Nelsons Freigabe |
| **Welle 4a: untere Versteifung (Vorlage, kopfüber)** | `druck/welle4a/welle4a_untere_versteifung.gcode.3mf` | 1:40 h, 34 g, Profil p_welle3 | fertig 13.12. 13:27, beide Schienen vollständig, leichte Fäden (Kamerabild `druck/welle4a/kamera/ende_FINISH.jpg`). Obere Versteifung ROT (12-mm-Brücke) → umbauen; Grundplatte + Halter warten auf Laschen-Lochbild (Vorlage 48,0 × 10,4) und ruthex-Löcher Ø 4,0 |
| **Welle 5a: Lochbild-Lehren 45,6 / 46,8 / 48,0 / 49,5** (zugleich Kalibrierrahmen, `cad/servo_lehre.py`) | `druck/welle5/a_lehren/welle5_a_lehren.gcode.3mf` | 1:22 h, ≈ 41 g, p_welle3, Prüfung grün | gestartet 13.12. ≈ 18:25 (Nelsons Ja, PETG Fach 1). Wache `druck/welle5/a_lehren/kamera/` |
| **Welle 5b: Kalibrier-Set** (2 Winkelscheiben −135…+135°, 2 Scheibenhalter, 2 Zeiger) | `druck/welle5/b_kalibrierset/welle5_b_kalibrierset.gcode.3mf` | 1:18 h, Prüfung grün | **gedruckt 14.12. 11:47** (FINISH, Endbild `kamera/ende_FINISH.jpg`: 2 Winkelscheiben, Halter und Zeiger vollständig). Gestartet 10:25 (Nelsons Auftrag „nächstes Teil, Servos kalibrieren“, Platte per Kamera leer, PETG Fach 1). Wache `druck/welle5/b_kalibrierset/kamera/` |
| **Welle 5c: obere Versteifung mit Opferrippen** (`cad/obere_versteifung.py`, Vorlage-STL kopfüber + 2 × 2 Rippen 0,6 mm quer in den Aussparungen 14 × 12,2) | `druck/welle5/c_obere_versteifung/welle5_c_obere_versteifung.gcode.3mf` | 53 min, 17,7 g, p_welle3 ohne Stützen, Prüfung gelb (wie 4a) | **gedruckt 14.12. 12:46** (FINISH, Endbild: beide Schienen vollständig, einzelne Fäden/Spitzen oben). Gestartet 11:50 (Nelson „weitermachen“, Platte per Kamera leer, PETG Fach 1), Wache `kamera/`. Nach dem Druck die 4 Rippen mit dem Seitenschneider herausknipsen |
| **Welle 7a: 2 Testfüße A „Kralle“ mit mehr Spiel + Federtasche** (Ruhe 4,4 / Anschlag 2,9 wie der gute Prototyp; Rahmen-Spiel je Seite **0,45 (1 Kerbe) / 0,60 (2 Kerben)** statt 0,30, Halter gleich + Federtasche Ø 3,6 × 2,5 unten in der Brücke) | `druck/welle7/fuss_a_test/welle7_fuss_a_test.gcode.3mf` | 1:48 h, 29,4 g, p_welle3, Prüfung gelb (Rahmen: 6,8-mm-Brücke, Brim) | **gedruckt 14.12. 15:37** (FINISH; 90-%-Bild: Halbschalen und Rahmen sauber, nichts abgelöst; Endbild zeigt das Bett ohne Platte, die Platte war schon entnommen). Gestartet 13:39 (Nelson „Drucker ist frei“, Plan freigegeben, Platte per Kamera leer, PETG Fach 1). Erster Start 13:05 (2 gleiche Füße, alte 0,30) bei 0 % gestoppt. **Stange je Fuß 15,9 mm**. Passtest mit Nelson offen |
| **Welle 8: Grundplatte ruthex (Laschen 48,0) + ruthex-Probeklotz** | `druck/welle8/grundplatte/welle8_grundplatte.gcode.3mf` | 3:05 h, 75 g, p_welle3, Prüfung GRÜN | **gedruckt 14.12. 18:46** (FINISH, Endbild: alle 6 Servorahmen vollständig, nichts abgelöst, feine PETG-Fäden in den Rahmen; ruthex-Probeklotz vorn links). Gestartet 15:44 (Nelsons Ja, Platte per Kamera leer, PETG Fach 1). Test der Einsätze im Probeklotz offen |
| **Welle 9: Probefuß A mit Zapfen** ❌ Opferrippen blockieren den Einbau (15.12.) (Halbschalen + Rahmen 0,45 [1 Kerbe] und 0,60 [2 Kerben], Federtasche, Opferrippen) | `druck/welle9/fuss_a_probe/welle9_fuss_a_probe.gcode.3mf` | 1:08 h, 16,4 g, p_welle3, Prüfung gelb (Rahmen schlank, Brim) | **gestartet 14.12. 19:09**, erster Druck mit Drucker-Zeitraffer (`drucken.py` timelapse=True) und Minutenbildern der neuen Wache (`kamera/minute/`). Platte per Kamera leer, PETG Fach 1. Stange 15,9 mm |
| **Welle 11: Fuß A geteilt** (Halbschalen wie Welle 9 + Rahmen flach 0,30 [1 Kerbe] / 0,45 [2 Kerben] + Kralle) | `druck/welle11/fuss_geteilt/welle11_fuss_geteilt.gcode.3mf` | 57 min, 15,6 g, p_welle3, Prüfung gelb (Taschendecke Kralle 6,3 mm, Stangenloch) | **gedruckt 15.12. 16:12** (FINISH, Endbild: Halbschalen, 2 flache Rahmen, Kralle vollständig, nichts abgelöst). **gestartet 15.12. 15:11** (Nelson: „Drucker ist leer und sauber“, Kamera bestätigt, PETG Fach 0), Wache `kamera/`. Stange 18,9 mm |
| **Welle 10: Deck V3** (Befestigung ±32,62, sonst wie V2) | `druck/welle10/deck_v3/welle10_deck_v3.gcode.3mf` | 2:35 h, 69,5 g, p_welle3, Prüfung gelb (Muttern-Brücken wie V2) | **gedruckt 15.12. 14:40** (FINISH, Endbild `kamera/ende_FINISH.jpg`: vollständig, 4 Jetson-Bolzen stehen, nichts abgelöst). Gestartet 11:59 (Platte per Kamera leer, PETG Fach 0). Zeitraffer `zeitraffer.mp4` |
| **Welle 7b: Ersatzbein Femur + Tibia mit ruthex-Löchern** (`teile/ruthex/`) | `druck/welle7/bein_ersatz/welle7_bein_ersatz.gcode.3mf` | 2:10 h, 41 g, p_welle3_stuetzen | **ROT**: Vorlage-Tibia hat steile Überhänge (969 mm² in 9,8 mm Höhe) – dieselbe Form lief am 25.11. ohne Stützen durch (nacht1 ist nach heutiger Prüfung ebenfalls rot). Prüfung verlangt Formänderung, Stützen helfen nicht. Femur allein grün. Entscheidung Nelson |
| **Welle 6: Jetson-Deck V2** (Lochbild 86 × 58 aus `cad/ultra_rumpf.py`, altes `druck/rumpf/deck.stl` vom 25.11. hatte noch 83 × 56,7) | `druck/welle6/deck_v2/welle6_deck_v2.gcode.3mf` | 2:35 h, 69,5 g, p_welle3, Prüfung gelb (Mutterntaschen/Senkungen als 5–6-mm-Brücken). Einbauprüfung: Deck frei; Jetson-Platine 90,8 × 103 schneidet weiter den Vorderkörper (55 mm³) → Vorderkörper weiten | **gedruckt 13.12. 23:33** (FINISH, Endbild `kamera/ende_FINISH.jpg`: Platte vollständig, Bolzen stehen, kein Ablösen sichtbar; Unterseite/Brücken noch nicht angesehen). Gestartet ≈ 21:00 (Nelsons Auftrag „druck das Nächste“, Platte per Kamera leer, PETG Fach 1). Wache `druck/welle6/deck_v2/kamera/`. Obere Versteifung passt nicht mit auf die Platte; Hülsen stehend wären rot (A 32 mm², H 19,4) |
| Rumpf 1: Deck, Kinn, Hülsen | `druck/rumpf/d1/rumpf_d1.gcode.3mf` | 3:15 h | läuft seit 25.11. 14:20 |
| Rumpf 2: Vorderkörper, Kopfhaube | `druck/rumpf/d2/rumpf_d2.gcode.3mf` | 3:07 h | bereit |
| Rumpf 3: Hinterleib (Baumstützen), Bauchplatte | `druck/rumpf/d3/rumpf_d3.gcode.3mf` | 2:30 h | bereit |

Profile: `druck/profile/` (m = Maschine, p_stark = 4 Wände 25 %, p_schale = 3 Wände 15 % + Baumstützen, f_petg,
**p_welle3 = p_stark + Leerfahrten über Wände vermeiden + Brim 4 mm**, Standard für PETG-Funktionsteile).

### Druck-Prüfung: Pflicht vor jedem Druck (seit 29.11.2026, Lehre aus Welle 2)
`.cad/bin/python werkzeug/drucker/druck_pruefen.py <datei.gcode.3mf>` prüft jedes Teil (STL neben der .3mf) und die Slicer-Einstellungen,
schreibt `<name>.pruefung.png` (rote Flächen = in der Luft) und `.pruefung.json`. **`drucken.py` startet nur bei GRÜN oder GELB
und nur, wenn die Prüfsumme der Datei passt.** Die Rumpf-Dateien d2/d3 von vor dem 29.11. müssen erst noch durch die Prüfung.
Wandstärke über Taschen: `werkzeug/boden_dicke.py <teil.stl>`.

Was Welle 2 gelehrt hat (gemessen, nicht geschätzt):
1. Stützen waren aus, 7 von 10 Teilen hatten Flächen in der Luft. Fußschalen auf der Schnittfläche: Taschen- und Kanaldecken
   12–16 mm breit frei gedruckt → raue, durchhängende Taschen. Seit Welle 3 liegen sie auf der ebenen Außenflanke (Keil 9,1 → 5,2 mm),
   alle Taschen oben offen, keine Brücke.
2. Clips standen hochkant auf 43–63 mm², 16–18 mm hoch, Steg und Rohrdecke in der Luft → Spaghetti. Seit Welle 3 stehen sie auf
   ihrem Profil (8 mm hoch, Rohrbohrung senkrecht).
3. „Leerfahrten über Wände vermeiden“ war aus, 10 Inseln → PETG-Fäden auf allen Teilen. Jetzt an, höchstens 6 Teile je Platte.
4. Erst eine kleine Probeplatte, dann die Serie.
5. (13.12., Welle 5c) Opferrippen gegen eine Brücke: QUER zur langen Seite legen und 0,5 mm in die Wände führen. Längs gelegt oder mit Luft an den Enden bleibt die Dachfläche eine Region (gemeinsame Kanten) bzw. zählt als langer Streifen – die Prüfung bleibt rot. Stützen machen ein rotes Teil NICHT grün; die Prüfung verlangt eine Formänderung. Vorlage-STEP der oberen Versteifung weicht vom STL ab (146,8 statt 132 mm) – immer das STL der URDF nehmen. PETG vor dem Druck im AMS trocknen (AMS 29.11.: 36 % Feuchte).
Slicen: STLs in den Zielordner kopieren, dort `BambuStudio --slice 0 --arrange 1 --load-settings "m.json;p.json" --load-filaments f_petg.json --export-3mf $PWD/name.gcode.3mf *.stl` (ohne `--outputdir`).

## Ansicht
Artefakt „Ultra-Spinne“: (private Vorschau-Seite, nicht öffentlich)
Bauen: `werkzeug/spinne_gesamt.py … --nur-beine`, `werkzeug/rumpf_glb.py`, `werkzeug/fuss_explosion.py`, dann `werkzeug/ansicht_bauen.py <ordner> <ziel.html>`.

## Bestellliste (Nelson kauft)
**Stand 15.12. abends (Seite XC6r5GLdUU2pmtgkGqUtT6 #bestellen): JETZT Kugellager F686ZZ 20 Stück (noch nicht bestellt, blockiert die Gelenke), M3 × 35 (4), Unterlegscheiben M3, Druckfedern, Kaptonband, M2,5-Satz; bald 2 × MG90S (Kamera-Kopf).**
COB-Streifen WS2812 5 V (~1 m), 5-V-Wandler 3–5 A, Magnete 6 × 3 (≥ 12), Elkos 1000 µF, Widerstände 330 Ω, 3S-LiPo + Ladegerät, 2 Wandler à 20 A, Hauptschalter, Sicherungen 30 A / 5 A, Kabel, JST-XH, LD2450, Schrauben M3 × 35 (4, Deck), M2,5 × 16 (4, Jetson), M2,5 × 14 (4) + Abstandshülsen M2,5 × 5 (4) + Muttern M2,5 (8), M5, **ruthex GE-M3X5.7 (400 Stück, Nelson bestellt 14.12.)**, Druckfedern ≈ 3 × 0,2 × 7 mm (Fuß-Rückfeder, ≥ 8 Stück), 5-mm- und 3-mm-LEDs (adressierbar) für die Spinnenaugen.

## Labornetzteil Kiprim DC310S (28.11.2026)
- Am Mac per USB: CH340-Wandler, Port `/dev/cu.usbserial-1120`, **SCPI-Textbefehle mit 115200 Baud** (kein Modbus). Antwort `KIPRIM,DC310S,<Seriennummer>,FV:V5.2.0`.
- Funktionierende Abfragen: `VOLT?`, `CURR?`, `OUTP?`, `MEAS:VOLT?`, `MEAS:CURR?`, `MEAS:POW?`, `SYST:ERR?`. `VOLT:PROT?`/`CURR:PROT?` gibt es nicht (ERR).
- Werkzeug `werkzeug/netzteil/abfrage.py` (nur lesen). Schreiben/Einschalten per Programm erst nach Absprache mit Nelson.
- Stand beim Anschluss: Soll 5,000 V, Begrenzung 2,000 A, Ausgang AUS.

## Servo QY3240MG vermessen (13.12.2026 abends, Werkstatt-Fotos 166–195, Messbogen im Drive)
Messschieber Nelson, Deutungen von Nelson bestätigt; Backen bei Lochmaßen in den U-Schlitzen.
- Zahnkranz Ø 5,99 · Sockel Ø 15,88/15,95, innen 11,06 · Gehäusebreite 20,2 · Höhe Boden–Oberseite 41,16 ·
  Laschendicke 2,57 · Boden bis Laschen-Oberseite 29,19 → **Laschen-Unterseite 26,62** · Kabelabgang 11,08 × 5,15.
- Laschen je Ende mit 2 offenen U-Schlitzen + Kabelkerbe. Quer über beide Schlitze 14,05 (außen–außen) → Schlitz ≈ 4,05
  bei Standard 10,0. Längs über die Schlitze beider Laschen 49,67 → **Mitte–Mitte ≈ 45,6 (hergeleitet)**, Vorlage 48,0 × 10,4.
  → Welle 5a prüft 45,6 / 46,8 / 48,0 / 49,5 am echten Servo, bevor Grundplatte und Halter gebaut werden.
- **Lehren-Ergebnis 14.12. (Nelson): die 48,0er sitzt am besten** (zweitgrößte). Die U-Schlitze sind nach außen offen,
  die Schraube sitzt bei 48,0 etwas weiter außen im Schlitz. → **Laschenabstand bleibt 48,0 × 10,5 wie in der Vorlage**;
  Grundplatte = `teile/ruthex/base_ruthex.stl` ohne Lochverschiebung, der gedruckte Femur (48,6) passt weiter.
- Restwand der ruthex-Löcher im Servorahmen der Grundplatte (`cad/vorlage_ruthex.py … base --lochbild L`, misst je Loch):
  45,6 → 0,3 mm (bricht ins Servofenster) · 46,8 → 0,8 · **48,0 → 1,1–1,5 (2 Löcher 0,45)** · 49,5 → bricht außen durch.
  Mit ruthex (Mindestwand 1,6) wäre nur 48,0 überhaupt baubar. Die Vorlage hatte mit Ø 4,5 noch 0,25 mm weniger Wand.
- **Halter A/B hängen nicht am Laschenmaß**, sondern an der Servohöhe (Joch: Lager über `servo_mod` unten, Horn oben;
  Vorlage MG996R ≈ 42, QY3240MG 41,16). → erst 1 Halter A als Joch-Probe mit dem Halter B aus Welle 2, dann Serie.
  Halter A ist in allen 6 Grundlagen ROT (Dächer der 2 waagrechten Einsatzlöcher Ø 4,0, Unterseite Zapfen Ø 5,6, 1-mm-Kante;
  alle < 17 mm²) → Tropfenlöcher + 45°-Fase, dann grün.
- Noch ohne Deutung: 35,56 (9072), 39,15 (9078), 37,75 (9080), ≈ 31,04 (9083), 14,39 (9086).
- Servotester zerlegt (Fotos 147–165): Oberseite ist eine bedruckte Deckplatte (eigenes Teil), Controller U1 = FMD-Mikrocontroller
  TSSOP-20, 5-polige Programmierleiste J1, Platine T = 1,6 mm, Datum 20200529 → Werkstatt-Modell `servotester.py` korrigieren.

## Servo GXservo QY3240MG HV (Etikett, Foto 25.11.)
500–2500 µs = 180° · 36 kg·cm @ 6 V, 40 kg·cm @ 7,4 V · 0,20 s/60° @ 6 V, 0,18 s/60° @ 7,4 V · Totband 3 µs · 2 Kugellager · bis 330 Hz · 40 × 20 × 40,7 mm · 70 g. Stromaufnahme nicht angegeben → Labor Lektion 5.

## Jetson-Board (Fotos 28.11.)
- Board-Kante (kurze Seite) 90,79 mm (Hersteller 90,5).
- **Lochbild 86 × 58 mm (Mitte–Mitte)**: Punktabdruck 28.11. (Fotos 16–19), Messschieber 86,43 / 58,05, Raster-Gegenprobe ≈ 85,8 / 57. Entspricht dem bekannten Dev-Kit-Lochbild. Altes Deck hatte 83 × 56,7 → passte deshalb nicht. Ein fünfter Punkt ≈ 6 mm neben dem Loch unten links (unklar, ignoriert).
- Platine 90,8 × 103 mm (nicht 79 × 100 wie bisher im CAD = Gehäusemaß). Mit echtem Umriss **berührt der Jetson den Vorderkörper** (0,06 cm³) → Vorderkörper in B4 weiten. `JETSON_PLATINE` in `cad/ultra_rumpf.py`, `rumpf_pruefen.py` nutzt es jetzt.
- **Lehre 28.11.: Löcher passen** (Board auf den 4 Stiften). Überstand der Platine je Seite am Rahmen noch ablesen (Foto) → Vorderkörper-Weitung.
- Die zwei dünnen Kabel am Boden sind WLAN/BT-Antennen (U.FL, Main/Aux der Karte AW-CB375NF) zu Flachantennen im Gehäuserahmen → in der Spinne Klebeflächen oder externe U.FL→SMA-Antennen einplanen.

## Kinn V1 (Foto 28.11.)
Schraubenbohrung im 45°-Flansch zu nah an der Kante → Wand ausgefranst/ausgebrochen. Kinn wird durch Schwenk-Neige-Kopf ersetzt (Wunsch 28.11.: Spinne soll sich umsehen).

## Servo-Unterseite (Foto 20, 28.11.)
Deckel mit 4 Kreuzschrauben. Messschieber über die zwei Schrauben der Schmalseite: 14,22 mm (Schnäbel an den Schraubenköpfen, Mitte–Mitte noch unklar). Fehlt: Abstand lange Seite, Deckeldicke → für `servo_mod`.

## Deck-Verschraubung (14.12.2026 abends, gemessen im Zwilling, `werkzeug/bauanleitung/deck_kette.py`)
- **Kette:** M3×35 Zylinderkopf von oben → Deck (Kopf in der Senkung Ø 9,5, Kopfauflage z 43,38 Welt) → Hülse Ø 6,4 × 19,4 →
  obere Versteifung (dort Senkung Ø 5,66 + Ø 3,25 durch, die vorher ihre eigene M3×10 aus C4 aufnimmt) → ruthex-Einsatz der
  Grundplatte (Loch Ø 4,0 × 8, Oberseite z 14,00). Klemmlänge 29,38 mm, 5,6 mm im Einsatz, an allen 4 Ecken nichts im Weg.
  Einbau: kurze M3×10 der Versteifung EINZELN gegen M3×35 tauschen (die Versteifung hält die Hüftservos).
- **Fund:** Die 4 Befestigungspunkte lagen im Rumpf-CAD bei x ±34,3 („aus URDF“), die Senkungen der Versteifung und die
  Einsätze der Grundplatte aber bei **x ±32,62** (Kreisausgleich durch den Taschenrand, alle 4 Ecken gleich). 1,7 mm daneben,
  die Hülse berührte den Hüftservo (0,0 mm). `BEIN_P` korrigiert → Abstand Hülse–Servo 0,85 mm (MG996R-Platzhalter).
  **Deck V2 passt deshalb nicht** → Deck V3 (Welle 10). Die Hülsen aus Rumpf d1 (25.11.) bleiben gültig (lose Röhrchen).
- Jetson: M2,5×16 von oben durch Platine (1,6) + Bolzen (8) in M2,5-Mutter (SW 5) in der Sechskant-Tasche unten im Deck.
  Servo2040: M2,5×14 + Abstandshülse M2,5 × 5 + Mutter, Bauteile zum Deck. Deck wird am Tisch vormontiert (Bauanleitung D1–D3).
- STEP der oberen Versteifung zeigt die Taschen bei ±35,4, das STL der URDF bei ±32,62 → immer das STL nehmen (wie Lehre 5).

## Fuß A: Spiel, Rückfeder, Verbindung (14.12.2026)
- Nelson: alter Prototyp klickt sehr gut, Rahmen reibt mit den Druckrillen leicht → `ultra_fuss_v2.RAHMEN_LUFT` (Spiel des Rahmens je Seite) getrennt vom Kanalmaß `LUFT`; größeres Spiel macht nur den Rahmen schlanker, der Halter bleibt gleich. CAD-Prüfung: über den ganzen Hub kein Schnitt, Abstand in der Mitte = Spiel; Anschläge oben (Steg auf Brücke) und unten (Sohle am Halter) wie bisher.
- Rückfeder (`halter(feder=True)`): Tasche Ø 3,6 × 2,5 unten in der Brücke, Feder auf der Stange bis zur Sohle. Federraum 5,4 mm in Ruhe, 2,5 mm voll gedrückt → **Druckfeder Außen-Ø ≈ 3 mm, Draht 0,2 mm, Länge ≈ 7 mm, Blocklänge ≤ 2,3 mm** (Bestellliste). Ohne Feder läuft der Fuß wie bisher.
- **Verschrauben geht in der Kralle nicht:** Raster über die ganze Halbschale – nirgends Platz für ruthex + 1,6 mm Wand (Halbschale nur 5,2–9,1 mm dick, dazu Tibia, Kabelraum, Kanal), auch nicht für eine durchgehende M3 mit Mutter. Deshalb bleiben die Filamentstifte (Tibia-Querloch, Brücke, Schalter). Schrauben bräuchten außen angesetzte Laschen.
- Falle: PETG-Gleitpaarung mit 0,30 mm Spiel reibt an den Druckrillen → ≥ 0,45 testen.
- **Befund Welle 7a (Nelson, Video + Fotos 14.12. 14:52, Werkstatt 228–232):** zu wenig Platz für den Schalter, die
  Filamentstifte („schwarze Stangen“) fehlten und passten nicht durch die Ø-2,0-Löcher, im Rahmenfenster Fäden und Klumpen.
  Ursache Rahmen: kopfüber hängt die Polster-Unterseite ≈ 10 mm frei zwischen den Seitenstegen (Prüfung meldete 6,8 mm gelb).
- **Umbau 14.12. abends (Nelsons Ja):**
  - Schalter wieder auf **angedruckten Zapfen** (Prototyp-Prinzip, `fuss_design.bauen(filament_stifte=False)`). Die Filamentstifte
    stammten aus der alten Drucklage auf der Schnittfläche; seit Welle 3 liegen die Schalen auf der Außenflanke, die Zapfen
    wachsen nach oben. Prüfung: beide Halbschalen grün.
  - Schaltertasche `SCHALTER_SPIEL` 0,5 (0,25 je Seite in Dicke und Länge, vorher 0,1). Höhe unverändert (Hebel-Geometrie).
  - Rahmen: 2 **Opferrippen** 0,6 mm quer im Fenster bei z = ZC ± 1,9 (`rahmen(opfer=True)`, nur in der Druckdatei) →
    Brücken-Fund weg, nur noch „schlank, Brim“. Nach dem Druck seitlich herausdrücken.
  - Einbauprüfung: Rahmen ∩ Halter über den ganzen Hub 0–2,9 mm = 0,000 mm³; Schalter ∩ Zapfen = 36,44 mm³ (2 × Ø 2 × 5,8).

## Kabel und Strom (28.11.2026)
Fußdruck (5 × Variante 4,4) bei 0 % gestoppt: kein Platz für Anschlüsse. Ganzer Kabelplan zuerst: `docs/kabelplan.md` (lebend), Längen `docs/kabel_laengen.md` aus `werkzeug/kabellaengen.py`, Plan `docs/plan_2026-11-28_kabel.md`. Servo2040: Schraubklemme max. 10 A, Servos > 5 V → Leiterbahn trennen. Firmware: Host-UART auf dem Qwiic-Stecker, Sensoreingänge ungenutzt. Arduino-Sketch für 7,4/8,4-V-Test: `werkzeug/servo_puls/servo_puls.ino` (noch nicht kompiliert).

- **Befund Welle 9 (Nelson, Video 15.12. 03:50, Drive „Ultra-Spinne 2026-12-15 Probefuss Befund“): Katastrophe.**
  Die „Opferrippen“ waren keine Rippen, sondern zwei 0,6-mm-Wände über die volle Fensterhöhe (oben am Steg, unten am Polster
  fest) und standen genau im Weg der Brücke → Fuß lässt sich nicht zusammenbauen. Halbschalen mit Zapfen: gut.
  **Falle:** Hilfsgeometrie nie in den Bewegungsraum eines Gegenstücks legen; vor jedem Druck die Einbauprüfung MIT der
  Druckdatei-Geometrie fahren (Rahmen mit `opfer=True` ∩ Halter), nicht nur mit dem Serienteil.
  Grundursache: Die Kralle ist 11,2 mm breit, der Rahmen 5,9 mm → einteilig gibt es keine saubere Drucklage
  (kopfüber: 6,8-mm-Brücke; auf der Seite: Kralle hängt über, rot). Gerechnet 15.12.: **Rahmen flach (gelb) + Kralle
  getrennt, Schnittfläche unten (grün)**, verbunden über die Stahlstange. **Nelsons Ja 15.12.**
- **Fuß A geteilt (15.12.):** `fuss_design.geteilt()` / `python cad/fuss_design.py geteilt <ziel> [spiel…]`. Rahmen behält
  1,5 mm Unterholm und steckt 1,0 mm tief in einer Tasche der Kralle (0,10 Spiel je Seite, Kleber), Stange 3 mm tiefer in die
  Kralle → **Stange 18,9 mm**. Halbschalen unverändert (Zapfen, Federtasche). Einbauprüfung mit Druckgeometrie über den Hub
  0–2,85 mm: Rahmen ∩ Halter = 0, Kralle ∩ Halter = 0, Rahmen ∩ Kralle = 0, Anschlag greift bei 2,9; Schalter ∩ Zapfen 36,44 mm³.
  Bild `druck/welle11/fuss_geteilt/explosion.png`.

## Fuß-Design und Kabelwege (28.11.2026 abends)
- **Kabelraum** über dem Schalter 4,2 → **6,0 mm** (Beinchen ≈ 3 mm + Lötstelle + Schrumpfschlauch, Foto 13). Fuß damit 1,8 mm länger.
- **Verdeckter Kanal** (2,2 × 2,2 mm) in der +z-Wand statt offener Rille: gerade bis y −80, dann parallel zur Tibia-Vorderkante (gemessen: z = −20,83 + 0,195·(y + 76)). Je Halbschale eine halbe Rinne.
- **Auswahlbogen Fuß** (Blender-Renders): (private Vorschau-Seite, nicht öffentlich) — A Kralle, B Panzer, C Klinge (`cad/fuss_design.py`, Render `werkzeug/fuss_render.py`). **Nelson: A Kralle**, B/C bleiben im Code.
- A Kralle: Manschette bis 36 mm über die Tibia-Spitze (Oberkante y −56), Zickzack-Riss 0,9 mm tief, Sohle als Kralle (später TPU-/PEBA-Kappe), Fuß 41,5 mm unter der Tibia-Spitze, 18 g voll.
- Druck: Halbschalen **auf der Schnittfläche** (560 mm² Auflage; auf der Facette nur 26 mm²), dafür Schalter-Zapfen ersetzt durch **2 Stifte aus 1,75-mm-Filament** (`filament_stifte=True`). Rahmen kopfüber (`rahmen_kopf`), Sohle mit 45°-Übergang.
- **Kabelrohre** (`cad/kabel.py`): Tibia = zwei 4-mm-Platten mit Spalt (geknicktes Fachwerk); Clip um die vordere Platte bei y −46 / −28, Rohr vorn mit Seitennut (2 Adern). Femur = Rahmen mit Holmen 4 × 14; Clip am Holm (x 10 / 50), Rohr Ø 6,2 für Servokabel + Fußadern. **Servokabel-Querschnitt angenommen 3,8 × 1,4 mm, nachmessen.**
- **Steckleiste** je Bein: 4 Dupont-Schächte C/F/T/S (7,9 × 2,75), Rastnase, Kennung oben, Flansch mit 2 × M3.
- Material später (Wunsch, Werkstatt-Teile 51/52): TPU/PEBA 85–95A für Sohlenkappen (nicht durchs AMS, externer Halter), PLA-HR für federnde Clips. P2S hat ab Werk 0,4-mm-Düse aus gehärtetem Stahl, keine Spezialdüse nötig.

## 3D-Zwilling für die Shorts (12.12.2026)
Blender-Modell mit Rig aus CAD + URDF, Bewegungen aus der echten Firmware. Anleitung und Funde: `docs/3d_zwilling.md`.
Nach jeder CAD-Änderung: `werkzeug/blender/aktualisieren.sh`. Baustand (gedruckt/gekauft/geplant) in
`werkzeug/blender/teile_exportieren.py` (`STATUS_*`) nachtragen.
- **Körperrahmen-Versatz:** Rumpf-CAD-Rahmen (alte `pose.json`) = URDF-Grundplatte + (0 | 1,42 | 6,58) mm. Am Druck
  ändert sich nichts, aber „Grundplatte z 0…14“ heißt dort in Wahrheit z −6,58…7,42.
- **Sim mit Fuß A:** Tibia 138,9 mm, trim Tibia −170,52 (statt 99,6 / −163). Hüfthöhe im Stand 79,9 mm (Soll 80), alle 6 Füße ±0,2 mm am Boden.
- **Achtung Firmware-Hinsetzen:** Coxa ≈ 90° fährt die Beine in Hinterleib und Kinn. Vor dem ersten echten Hinsetzen anpassen.
- **Hülsen × Ecken der Hüftservos** im Modell überschnitten → am echten Servo nachmessen, bevor Deck V2 gedruckt wird.

## Bauanleitung im Repo (13.12.2026 abends)
- Quelle: `docs/bauanleitung/anleitung.json` (Teile, Kleinteile, Werkzeug, Abschnitte A–F, 23 Schritte, Status). Daraus
  `README.md`, Bilder/Nahaufnahmen und `3d/<Schritt>.glb` (Animation „Zusammenbau“) per `sh werkzeug/bauanleitung/bauen.sh`.
  Die Werkstatt liest dieselbe JSON (Reiter „Bauen“, Haken/Notizen/Fotos in der Werkstatt-DB).
- Schrauben werden aus dem Zwilling berechnet (`werkzeug/bauanleitung/schrauben.py` → `schrauben.json`): Lochketten in
  Weltlage, offenes Lochende per Ringprobe, Servolasche nur, wenn an der Mündung ein Servo sitzt. Ergebnis je Bein:
  Femur 8 × M3×12 (Laschen), Halter A↔A 4 × M3×12, Halter B→A je 2 × M3×8 Senkkopf, Tibia↔Halter A 4 × M3×12;
  Grundplatte 4 × M3×10 + 8 × M3×8 (Laschen), untere Versteifung 12 × M3×12 Senkkopf (2 davon nur 3,3 mm Gewinde),
  obere Versteifung 4 × M3×10, Akkuhalter 4 × M3×6. Unklar: 3 Löcher an der Tibia-Spitze (bleiben frei, Fuß A).
- Lehre 6: Bei Sacklöchern ist die Mündung das offene Ende, nicht „das Ende, an dem nichts weitergeht“ – sonst landen
  die Schrauben auf der falschen Seite (Femur).
- `teile/vorlage-h0996/` (STL + STEP + LICENSE + QUELLE.md, Commit 5d695c1) und `teile/eigen/` machen die Druckteile
  unabhängig vom ignorierten Ordner `vorlage/`. Offen: der Zwilling (`modell/teile.json`) nutzt absolute Pfade nach
  `vorlage/` und liegt in `.gitignore` – für ein vollständiges Open-Source-Repo relativ machen und einchecken.

## Entscheidung Gewindeeinsätze (14.12.2026, Nelson: „die von ruthex nehmen“)
- **Alle neuen Teile (Grundplatte 32, Halter A je 6) bekommen ruthex GE-M3X5.7, Loch Ø 4,0** (`cad/einsatz.py` RUTHEX_M3). Inventur: ≈ 100 Stück.
- **Schon gedruckte Femur (8 je Bein) und Tibia (4 je Bein) haben Vorlage-Löcher Ø 4,5** → dort die 5-mm-M3-Einsätze aus dem „300 PCS Hot Melt Nut Kit“ (M3×4×5 30, M3×6×5 30, M3×8×5 20 = 80 ≥ 72 nötig).
- Bedarf ruthex: Grundplatte 32 + Halter A 18 × 6 = 140 > 100 → Nelson bestellt 14.12. **400 Stück nach**. ruthex GE-M3X5.7 ist ab jetzt **Standard-Einsatz für alle neuen Teile** (Loch Ø 4,0, Mindestwand 1,6 mm, `cad/einsatz.py`).
- **Femur und Tibia: Set-Einsätze am 14.12. von Nelson eingesetzt** (A2/A3 erledigt), Qualität wird beobachtet.
- Probeklotz `cad/einsatz.py` (3,9/4,0/4,1/4,5) ist nie gedruckt → beim nächsten Druck mit auf die Platte legen.
- **Vorlage-Teile auf ruthex umgestellt (14.12.):** `cad/vorlage_ruthex.py` liest die Original-STEP, füllt die Einsatzlöcher (Ø 4,5 bzw. 4,3) und bohrt sie auf Ø 4,0 neu – gleiche Achse, Lage, Tiefe. Ausgabe `teile/ruthex/<teil>_ruthex.stl/json`. Alle 4 Teile gültig, Volumenzuwachs = Ringvolumen (±1 %), keine alten Löcher übrig.
  - femur 8 Löcher à 12 mm ✓ · base 28 × 8 mm ✓, 4 × 6,0 mm (oben, reicht knapp: 0,3 mm Luft) · motor_bracket (Halter A) 2 × 7,0 ✓, **4 × 5,47 mm** (Fußfläche) · tibia 3 × 6,0 (Spitze, bleiben frei), **4 × 5,37 mm** (Querlöcher von innen, außen Ø 3,2).
  - Dort ist das Loch 0,2–0,35 mm kürzer als der Einsatz (5,7): Einsatz steht innen so weit über bzw. muss 0,3 mm unter die Oberfläche. Alternative: ruthex M3 × 4,0 (GE-M3X4) für genau diese 8 Stellen je Bein. Ab sofort nur noch diese STLs nachdrucken, nie mehr die Vorlage-STL.
  - Lochbild der Servolaschen im Femur/Halter ist weiter das der Vorlage → nach dem Lehren-Ergebnis ggf. anpassen.
