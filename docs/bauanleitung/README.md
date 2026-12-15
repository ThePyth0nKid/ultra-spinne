# Ultra-Spinne – Bauanleitung

_Stand 2026-12-13 · erzeugt aus `anleitung.json` – nicht von Hand ändern._

Hexapod nach H-0996 (ggldnl) mit 40-kg-Servos, Jetson-Kopf und eigenem Fuß. Jeder Schritt wie bei Lego: das Bild zeigt den Stand danach, orange ist neu.

**Lizenz:** Hardware, CAD und Anleitung: CERN-OHL-W-2.0 (wie die Vorlage H-0996). Eigene Werkzeug-Skripte: MIT. Siehe LIZENZ.md.

## Inhalt

- **A Vorbereitung** – Drucken, Muttern setzen, Servos kalibrieren: [A1](#a1-teile-drucken), [A2](#a2-muttern-in-den-femur), [A3](#a3-muttern-in-die-tibia), [A4](#a4-muttern-in-halter-a), [A5](#a5-muttern-in-die-grundplatte), [A6](#a6-servos-kalibrieren-und-beschriften), [A7](#a7-servo-deckel-mit-lager)
- **B Ein Bein bauen** – 6-mal: zwei Servos im Femur, drei Joche, Tibia, Fuß: [B1](#b1-femur--und-tibia-servo-vorbereiten), [B2](#b2-beide-servos-in-den-femur), [B3](#b3-tibia-joch-an-den-tibia-servo), [B4](#b4-tibia-an-das-tibia-joch), [B5](#b5-femur-joch-an-den-femur-servo), [B6](#b6-coxa-halter-an-das-femur-joch), [B7](#b7-fuß-a-an-die-tibia-spitze), [B8](#b8-bein-prüfen)
- **C Körper** – Hüftservos, Beine, Versteifungen: [C1](#c1-hüftservos-von-unten-in-die-grundplatte), [C2](#c2-beine-an-die-hüftservos), [C3](#c3-untere-versteifung-von-unten), [C4](#c4-obere-versteifung-von-oben), [C5](#c5-akkuhalter-nur-mit-vorlage-akku)
- **D Elektronik** – Deck, Jetson, Servo2040, Strom: [D1](#d1-deck-vormontieren-servo2040-darunter), [D2](#d2-deck-vormontieren-jetson-darauf), [D3](#d3-fertiges-deck-auf-die-spinne-4-lange-schrauben-bis-in-die-grundplatte), [D4](#d4-strom-und-erster-test)
- **E Hülle und Kopf** – Vorderkörper, Hinterleib, Schwenk-Neige-Kopf, Riss-Licht: [E1](#e1-rumpf-und-kopf)
- **F Inbetriebnahme** – Kalibrierwerte, Aufstehen, erster Schritt: [F1](#f1-kalibrierwerte-eintragen-und-aufstehen)

**Jetzt möglich:** A2 Muttern in den Femur, A3 Muttern in die Tibia, A5 Muttern in die Grundplatte, A6 Servos kalibrieren und beschriften

## Druckteile

| Bild | Teil | Stück | gedruckt | Status | Muttern | Datei |
|---|---|---|---|---|---|---|
| <img src="bilder/teile/femur.jpg" width="140"> | **Femur (Servohalter für 2 Servos)**<br>gedruckt 25.11. (Nachtdruck) | 6 | 6 | liegt bereit | 8 × Ø 4,5 von oben (je Servo 4 Laschen) | [STL](../../teile/vorlage-h0996/stl/femur.stl) |
| <img src="bilder/teile/tibia.jpg" width="140"> | **Tibia (Unterschenkel)**<br>gedruckt 25.11. | 6 | 6 | liegt bereit | 4 × Ø 4,5 von innen in die Querlöcher; 3 an der Spitze bleiben frei | [STL](../../teile/vorlage-h0996/stl/tibia.stl) |
| <img src="bilder/teile/bracket_A.jpg" width="140"> | **Halter A (L-Winkel, Lagerseite)**<br>Welle-2-Passtest gescheitert (für MG996R 42 mm, QY3240MG 40,7 mm) | 18 | 0 | wartet auf Lochbild-Lehre (Laschenabstand) | 6 × Ø 4,3 (4 von unten, 2 seitlich) | [STL](../../teile/vorlage-h0996/stl/bracket_A.stl) |
| <img src="bilder/teile/bracket_B.jpg" width="140"> | **Halter B (Platte, Hornseite)**<br>1 brauchbar aus Welle 2 | 18 | 1 | wartet auf Lochbild-Lehre | keine (2 Senkungen) | [STL](../../teile/vorlage-h0996/stl/bracket_B.stl) |
| <img src="bilder/teile/base.jpg" width="140"> | **Grundplatte** | 1 | 0 | wartet auf Lochbild-Lehre | 32 × Ø 4,5 (28 von unten, 4 von oben) | [STL](../../teile/vorlage-h0996/stl/base.stl) |
| <img src="bilder/teile/untere_versteifung.jpg" width="140"> | **Untere Versteifung**<br>gedruckt 13.12. (Welle 4a, kopfüber) | 1 | 1 | liegt bereit | keine (16 Durchgangslöcher, Senkungen) | [STL](../../teile/vorlage-h0996/stl/bottom_stiffeners.stl) |
| <img src="bilder/teile/obere_versteifung.jpg" width="140"> | **Obere Versteifung**<br>Vorlage-STL kopfüber + 4 Opferrippen gegen die 12-mm-Brücke (Welle 5c) | 1 | 0 | bereit zum Druck | keine (4 Durchgangslöcher) | [STL](../../teile/eigen/obere_versteifung.stl) |
|  | **Akkuhalter (Vorlage)**<br>bei uns wandert der Akku in den Hinterleib – nur drucken, wenn wir beim Vorlage-Akku bleiben | 1 | 0 | noch nicht konstruiert | keine | [STL](../../teile/vorlage-h0996/stl/battery_mount.stl) |
| <img src="bilder/teile/servo_mod.jpg" width="140"> | **Servo-Deckel mit Lager** | 12 | 0 | wartet auf Lager F686ZZ und Deckelmaß des QY3240MG | keine | [STL](../../teile/vorlage-h0996/stl/servo_mod.stl) |
| <img src="bilder/teile/lehre.jpg" width="140"> | **Lochbild-Lehre / Kalibrierrahmen**<br>45,6 / 46,8 / 48,0 / 49,5 mm (Welle 5a) | 4 | 0 | druckt gerade | keine (4 Löcher für M3-Schrauben von unten) | [STL](../../teile/eigen/lehre_46_8.stl) |
| <img src="bilder/teile/winkelscheibe.jpg" width="140"> | **Winkelscheibe −135…+135°** | 2 | 0 | bereit zum Druck | – | [STL](../../teile/eigen/winkelscheibe.stl) |
| <img src="bilder/teile/scheibenhalter.jpg" width="140"> | **Scheibenhalter** | 2 | 0 | bereit zum Druck | – | [STL](../../teile/eigen/scheibenhalter.stl) |
| <img src="bilder/teile/zeiger.jpg" width="140"> | **Zeiger** | 2 | 0 | bereit zum Druck | – | [STL](../../teile/eigen/zeiger.stl) |
| <img src="bilder/teile/fuss_a_rahmen.jpg" width="140"> | **Fuß A Kralle – Rahmen**<br>Probe Welle 3 wartet auf Freigabe | 6 | 0 | bereit zum Druck | – | [STL](../../teile/eigen/fuss_A_rahmen.stl) |
| <img src="bilder/teile/fuss_a_halter.jpg" width="140"> | **Fuß A Kralle – Halbschalen links/rechts** | 12 | 0 | bereit zum Druck | – | [STL](../../teile/eigen/fuss_A_halter_links.stl) |
| <img src="bilder/teile/huelsen.jpg" width="140"> | **Hülsen Ø 6,4 (Deck-Auflage)**<br>gedruckt 25.11. (Rumpf d1); lose Röhrchen, Lage bestimmt das Deck | 4 | 4 | liegt bereit | – | [STL](../../teile/eigen/huelsen.stl) |
| <img src="bilder/teile/deck_v1.jpg" width="140"> | **Deck V3 (Jetson 86 × 58, Befestigung ±32,6)**<br>V2 (13.12.) hatte die 4 Befestigungslöcher 1,7 mm daneben (x ±34,3 statt ±32,62) → V3, Welle 10 | 1 | 0 | bereit zum Druck | – | [STL](../../druck/welle10/deck_v3/deck_v3.stl) |
| <img src="bilder/teile/jetson_lehre.jpg" width="140"> | **Jetson-Lehre**<br>Lochbild 86 × 58 passt (28.11.) | 1 | 1 | liegt bereit | – | [STL](../../teile/eigen/jetson_lehre.stl) |
| <img src="bilder/teile/kinn.jpg" width="140"> | **Kinn mit GoPro-Fingern**<br>wird durch den Schwenk-Neige-Kopf ersetzt | 1 | 1 | liegt bereit | – | [STL](../../teile/eigen/kinn.stl) |

## Kaufteile

| Teil | Stück | Status |
|---|---|---|
| Servo GXservo QY3240MG (40 kg) | 18 | gekauft, liegt bereit |
| Pimoroni Servo2040 | 1 | gekauft, liegt bereit |
| Jetson Orin Nano Super | 1 | gekauft, liegt bereit |
| Mikroschalter Omron D2F-L | 6 | gekauft, liegt bereit |

## Kleinteile (Summe über alle Schritte)

| Kleinteil | Stück | Status |
|---|---|---|
| Zylinderschraube M3×6 (DIN 912) | – | gekauft, liegt bereit |
| Zylinderschraube M3×8 (DIN 912) | 8 | gekauft, liegt bereit |
| Zylinderschraube M3×10 (DIN 912) | 8 | gekauft, liegt bereit |
| Zylinderschraube M3×12 (DIN 912) | 96 | gekauft, liegt bereit |
| Senkschraube M3×8 (DIN 7991) | 36 | gekauft, liegt bereit |
| Senkschraube M3×10 (DIN 7991) | – | gekauft, liegt bereit |
| Senkschraube M3×16 (DIN 7991) – nur für den Vorlage-Akkuhalter | 4 | muss noch gekauft werden |
| Senkschraube M3×12 (DIN 7991) | 12 | gekauft, liegt bereit |
| Zylinderschraube M3×35 (DIN 912, Deck → Grundplatte) – berechnet 14.12.: Klemmlänge 29,4 mm (Deck 2,8 + Hülse 19,4 + Versteifung bis Grundplatte), 5,6 mm im ruthex-Einsatz | 4 | muss noch gekauft werden |
| Einschmelzmutter M3, 5 mm außen (für Löcher Ø 4,5 / 4,3) – 300er-Set, NUR Femur/Tibia (Ø 4,5) – nie in Ø 4,0 | 180 | gekauft, liegt bereit |
| Einschmelzmutter ruthex RX-M3×5,7 (für Löcher Ø 4,0) – Tüte 100 Stück (Werkstatt-Foto 111), 400 nachbestellt 14.12.; Grundplatte 32, Halter A je 6 | 32 | gekauft, liegt bereit |
| Kugellager F686ZZ – 12 (Vorlage-Hinweis) bis 18 (Vorlage-Stückliste) | 12 | muss noch gekauft werden |
| Servohorn 25T aus dem Hebelset – Werkstatt-Teil 47; Hornschrauben am Bau klären | 18 | gekauft, liegt bereit |
| Stahlstange 2 mm (Fuß) | 6 | gekauft, liegt bereit |
| Kaptonband | 12 | muss noch gekauft werden |
| Zylinderschraube M2,5×16 (Jetson) – Platine 1,6 + Bolzen 8 + Deck bis Mutter 1,6 = 11,2 mm Klemmlänge | 4 | muss noch gekauft werden |
| Zylinderschraube M2,5×14 (Servo2040) | 4 | muss noch gekauft werden |
| Mutter M2,5 (DIN 934, SW 5) | 8 | muss noch gekauft werden |
| Abstandshülse M2,5 × 5 mm (Servo2040 unter dem Deck) | 4 | muss noch gekauft werden |

**Einkaufsliste:** Senkschraube M3×16 (DIN 7991) · Zylinderschraube M3×35 (DIN 912, Deck → Grundplatte) · Kugellager F686ZZ · Kaptonband · Zylinderschraube M2,5×16 (Jetson) · Zylinderschraube M2,5×14 (Servo2040) · Mutter M2,5 (DIN 934, SW 5) · Abstandshülse M2,5 × 5 mm (Servo2040 unter dem Deck)

## Werkzeug

- Lötstation YIHUA mit Einschmelzspitze
- Innensechskant 2,5 mm (M3)
- Kreuzschlitz PH1 (Servodeckel, Horn)
- Seitenschneider
- Messschieber
- Servotester ReadyToSky
- Labornetzteil Kiprim DC310S (6,0 V, Strombegrenzung)
- Multimeter Kaiweets KM601

## A Vorbereitung

_Drucken, Muttern setzen, Servos kalibrieren_

### A1 Teile drucken

Status: **druckt gerade**

<img src="bilder/teile/lehre.jpg" width="720">

**Du brauchst:** 4 × Lochbild-Lehre / Kalibrierrahmen; 2 × Winkelscheibe −135…+135°; 2 × Scheibenhalter; 2 × Zeiger; 1 × Obere Versteifung; 1 × Grundplatte; 18 × Halter A (L-Winkel, Lagerseite); 17 × Halter B (Platte, Hornseite); Werkzeug: Seitenschneider

**Was du tust:**

1. Jede Platte erst durch die Druck-Prüfung (werkzeug/drucker/druck_pruefen.py), nur grün oder gelb starten.
2. Material vor jedem Druck bestätigen (PETG schwarz, AMS-Fach 1) – nie der AMS-Anzeige trauen.
3. Welle 5a Lehren → 5b Kalibrier-Set → 5c obere Versteifung; Grundplatte und Halter erst nach dem Lehren-Ergebnis.
4. Bei der oberen Versteifung die 4 Opferrippen mit dem Seitenschneider herausknipsen.

**Warum:** Welle 2 ist an frei schwebenden Flächen und falschem Material gescheitert. Die Prüfung findet genau das, bevor ein Gramm Filament fließt.

**Fallen:**

- ⚠️ Stützen machen ein rot geprüftes Teil nicht grün – die Form muss geändert werden.
- ⚠️ Höchstens 6 Teile je Platte, sonst Fäden.

**Prüfen:**

- [ ] Jedes Teil steht ohne Spaghetti, Löcher offen, Maße an einer Stelle mit dem Messschieber.

### A2 Muttern in den Femur

Status: **jetzt möglich** · **6×**

<img src="bilder/teile/femur.jpg" width="720">

**Du brauchst (je Durchgang, 6×):** 1 × Femur (Servohalter für 2 Servos); 8 × Einschmelzmutter M3, 5 mm außen (für Löcher Ø 4,5 / 4,3); Werkzeug: Lötstation YIHUA mit Einschmelzspitze

**Was du tust:**

1. Femur mit der Oberseite (die großen Fenster offen) nach oben hinlegen.
2. Je Servofenster 4 Muttern: Mutter auf die Spitze, senkrecht auf das Loch setzen.
3. Ohne Druck einsinken lassen, bis sie bündig sitzt (PETG üblich um 230–245 °C), sofort gerade abziehen.

**Warum:** Die 8 Muttern halten die Laschen der beiden Servos (je 4). In PETG geschnittenes Gewinde hält das nicht dauerhaft.

**Fallen:**

- ⚠️ Nicht drücken: Die Mutter wandert sonst schief und schiebt Kunststoff in das Gewinde.
- ⚠️ Löcher sind Ø 4,5 – die ruthex (Ø 4,0) wären zu klein, die 5-mm-Muttern aus dem Set nehmen.

**Prüfen:**

- [ ] Alle 8 bündig, Gewinde frei (eine M3 von Hand eindrehen).

### A3 Muttern in die Tibia

Status: **jetzt möglich** · **6×**

<img src="bilder/teile/tibia.jpg" width="720">

**Du brauchst (je Durchgang, 6×):** 1 × Tibia (Unterschenkel); 4 × Einschmelzmutter M3, 5 mm außen (für Löcher Ø 4,5 / 4,3); Werkzeug: Lötstation YIHUA mit Einschmelzspitze

**Was du tust:**

1. Die 4 Querlöcher am oberen Ende: Muttern von INNEN einsetzen (die Wand außen hat nur Ø 3,2).
2. Die 3 Löcher an der Spitze bleiben frei – unser Fuß A hält über die Stahlstange.

**Warum:** Die Schrauben kommen später von außen durch die dünne Wand von Halter A in diese Muttern.

**Fallen:**

- ⚠️ Von außen eingesetzt würde die Mutter die 2,5-mm-Wand aufschmelzen.

**Prüfen:**

- [ ] Mutter sitzt bündig an der Innenfläche, das 3,2-mm-Loch außen ist frei.

### A4 Muttern in Halter A

Status: **wartet auf Halter A gedruckt** · **18×**

<img src="bilder/teile/bracket_A.jpg" width="720">

**Du brauchst (je Durchgang, 18×):** 1 × Halter A (L-Winkel, Lagerseite); 6 × Einschmelzmutter M3, 5 mm außen (für Löcher Ø 4,5 / 4,3); Werkzeug: Lötstation YIHUA mit Einschmelzspitze

**Was du tust:**

1. 4 Muttern von unten in die Löcher Ø 4,3 der Fußfläche.
2. 2 Muttern seitlich in den kurzen Schenkel (dort hält Halter B).

**Warum:** Halter A verbindet das Joch mit dem nächsten Teil (Tibia oder anderer Halter A).

**Fallen:**

- ⚠️ Vorlage: wo 4 Löcher sind, reichen 2 – trotzdem alle setzen, dann passt jede Lage.

**Prüfen:**

- [ ] Alle 6 bündig.

### A5 Muttern in die Grundplatte

Status: **jetzt möglich**

<img src="bilder/schritte/A5.jpg" width="720">
<img src="bilder/nah/A5_1_ruthex.jpg" width="360">
<img src="bilder/nah/A5_2_kisten.jpg" width="360">
<img src="bilder/nah/A5_3_oben.jpg" width="360">

**Du brauchst:** 1 × Grundplatte; 32 × Einschmelzmutter ruthex RX-M3×5,7 (für Löcher Ø 4,0); Werkzeug: Lötstation YIHUA mit Einschmelzspitze

**Was du tust:**

1. Nur ruthex-Einsätze aus der Tüte (RX-M3×5,7, Loch Ø 4,0) – NICHT das bunte 300er-Kit (das ist für die Ø-4,5-Löcher von Femur/Tibia).
2. Platte über die LANGE Seite umdrehen (vorne bleibt vorne): 28 Einsätze von unten, Nummern laut Lageplan.
3. Nr 1–4 (orange): Loch nur 6,0 tief → Einsatz bündig, nicht tiefer drücken.
4. Nr 26 und 27 (rot): nur 0,45 mm Wand zum Servofenster → Spitze gerade, ohne Druck einsinken lassen.
5. Platte wenden: 4 Einsätze von oben (Nr 5–8, grün; dort hält später die Deck-Kette).

**Warum:** Die Hüftservos hängen von unten in der Platte, ihre Laschen und die untere Versteifung schrauben von unten hinein.

**Fallen:**

- ⚠️ Kit-Einsätze (5 mm außen) sprengen die Ø-4,0-Löcher.
- ⚠️ Ein überstehender Einsatz kippt den Servo oder die Versteifung.

**Prüfen:**

- [ ] 32 Einsätze, alle bündig, keiner steht über.
- [ ] 26/27 ohne Riss zum Servofenster (sonst egal: dort klemmt später die Versteifung).

### A6 Servos kalibrieren und beschriften

Status: **jetzt möglich** · **18×**

<img src="bilder/teile/winkelscheibe.jpg" width="720">

**Du brauchst (je Durchgang, 18×):** 1 × Lochbild-Lehre / Kalibrierrahmen; 1 × Winkelscheibe −135…+135°; 1 × Scheibenhalter; 1 × Zeiger; 1 × Servo GXservo QY3240MG (40 kg); Werkzeug: Servotester ReadyToSky, Labornetzteil Kiprim DC310S (6,0 V, Strombegrenzung)

**Was du tust:**

1. Servo in die 48,0er-Lehre, Abtrieb oben; Scheibenhalter + Winkelscheibe drauf, Zeiger auf den Zahnkranz.
2. Netzteil 6,0 V, Strom auf 1,0 A; Servotester dran. Oszilloskop per USB am Mac, CH1 an die Signalleitung, Masse an Minus.
3. werkzeug/kalibrieren.py starten (mit dem Python der Werkstatt) – zuerst die 6 Hüftservos B1-coxa … B6-coxa.
4. Zeiger auf −60°, 0°, +60° drehen, jeweils Enter: das Oszilloskop misst die Pulsbreite. Werte in docs/kalibrierung/servos.csv.
5. Servo mit Klebeband beschriften (Bein, Gelenk).

**Warum:** Baugleiche Servos reagieren verschieden auf denselben Puls. calibrate.py der Vorlage speichert je Servo die Pulse für −90/0/+90° – die Mitte ist der Mittelwert, ein schief aufgesetzter Zeiger stört also nicht.

**Fallen:**

- ⚠️ Der Tester liefert nur 800–2200 µs; ±90° bräuchte 500/2500 µs. Darum ±60°, das Werkzeug rechnet Mitte und µs/° und die ±90°-Werte aus.
- ⚠️ Ohne Oszilloskop: --ohne-oszi (Werte von Hand).

**Prüfen:**

- [ ] 18 Wertepaare, jeder Servo beschriftet.

### A7 Servo-Deckel mit Lager

Status: **wartet auf Lager F686ZZ** · **12×**

<img src="bilder/teile/servo_mod.jpg" width="720">

**Du brauchst (je Durchgang, 12×):** 1 × Servo-Deckel mit Lager; 1 × Servo GXservo QY3240MG (40 kg); 1 × Kugellager F686ZZ; 1 × Kaptonband; Werkzeug: Kreuzschlitz PH1 (Servodeckel, Horn)

**Was du tust:**

1. Die 4 Schrauben der unteren Gehäuseschale lösen, Schale abnehmen.
2. Lager in den gedruckten Deckel drücken, etwas Kapton zwischen Lager und Platine.
3. Deckel mit denselben 4 Schrauben aufsetzen.

**Warum:** Das Lager trägt die Lagerseite des Jochs (Halter A). So hängt nicht die ganze Last an der Abtriebswelle. Umkehrbar.

**Fallen:**

- ⚠️ Deckel ist für den MG996R gezeichnet – vor dem Druck am QY3240MG prüfen (Schraubenabstand 14,22 gemessen).

**Prüfen:**

- [ ] Servo läuft am Tester leicht und ohne Knacken.

## B Ein Bein bauen

_6-mal: zwei Servos im Femur, drei Joche, Tibia, Fuß_

### B1 Femur- und Tibia-Servo vorbereiten

Status: **wartet auf A6, A7** · **6×**

<img src="bilder/schritte/B1.jpg" width="720">
<img src="bilder/nah/B1_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/B1.glb`](3d/B1.glb)

**Du brauchst (je Durchgang, 6×):** 2 × Servo GXservo QY3240MG (40 kg); 2 × Servohorn 25T aus dem Hebelset; Werkzeug: Servotester ReadyToSky

**Was du tust:**

1. Beide Servos am Tester auf 1500 µs (Mitte) fahren.
2. Horn in Mittelstellung auf den Zahnkranz setzen, Hornschraube fest.

**Warum:** Wer in der Mitte montiert, hat nach beiden Seiten gleich viel Weg.

**Prüfen:**

- [ ] Horn steht in der Mitte gerade.

### B2 Beide Servos in den Femur

Status: **wartet auf B1** · **6×**

<img src="bilder/schritte/B2.jpg" width="720">
<img src="bilder/nah/B2_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/B2.glb`](3d/B2.glb)

**Du brauchst (je Durchgang, 6×):** 1 × Femur (Servohalter für 2 Servos); 8 × Zylinderschraube M3×12 (DIN 912); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Servos Rücken an Rücken in die beiden Fenster des Femur, Abtriebe zeigen nach außen.
2. Je Servo 4 Laschenschrauben M3×12 von oben durch die Lasche in die Muttern.

**Warum:** Der Femur ist der Oberschenkel und trägt zwei Gelenke: hinten hebt er das Bein, vorn knickt er das Knie.

**Fallen:**

- ⚠️ Kabel nach innen führen, bevor die Laschen fest sind.

**Prüfen:**

- [ ] Beide Servos fest, kein Spiel; 8 Schrauben.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 8 | M3×12 Zylinderkopf (DIN 912) | femur | Servolasche | 2.57 mm | Servolasche (Laschendicke 2,57 gemessen); Lage aus CAD |

</details>

### B3 Tibia-Joch an den Tibia-Servo

Status: **wartet auf Halter A/B** · **6×**

<img src="bilder/schritte/B3.jpg" width="720">
<img src="bilder/nah/B3_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/B3.glb`](3d/B3.glb)

**Du brauchst (je Durchgang, 6×):** 1 × Halter A (L-Winkel, Lagerseite); 1 × Halter B (Platte, Hornseite); 2 × Senkschraube M3×8 (DIN 7991); Werkzeug: Innensechskant 2,5 mm (M3), Kreuzschlitz PH1 (Servodeckel, Horn)

**Was du tust:**

1. Halter B auf das Horn des Tibia-Servos.
2. Halter A auf die Lagerseite (Loch Ø 5,6 auf das Lager).
3. Halter B mit 2 Senkschrauben M3×8 an Halter A.

**Warum:** Das Joch umgreift den Servo von beiden Seiten: das Horn treibt, das Lager stützt.

**Fallen:**

- ⚠️ Hornschrauben hängen vom Hebelset ab.

**Prüfen:**

- [ ] Joch dreht sich mit dem Servo, ohne zu klemmen.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 2 | M3×8 Senkkopf (DIN 7991) | bracket_A | bracket_B | 3.1 mm | berechnet aus CAD (Lochkette) |

</details>

### B4 Tibia an das Tibia-Joch

Status: **wartet auf B3** · **6×**

<img src="bilder/schritte/B4.jpg" width="720">
<img src="bilder/nah/B4_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/B4.glb`](3d/B4.glb)

**Du brauchst (je Durchgang, 6×):** 1 × Tibia (Unterschenkel); 4 × Zylinderschraube M3×12 (DIN 912); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Tibia an Halter A legen, die 4 Querlöcher fluchten.
2. 4 × M3×12 durch die Löcher, bis der Kopf anliegt. Muttern sitzen in Tibia und Halter A – von der Seite schrauben, an die du mit dem Schlüssel kommst.

**Warum:** Die Tibia ist der lange Unterschenkel; sie dreht am Knie-Servo.

**Prüfen:**

- [ ] Tibia fest, Knie dreht frei.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 4 | M3×12 Zylinderkopf (DIN 912) | bracket_A | tibia | 8.15 mm | berechnet aus CAD (Lochkette) |

</details>

### B5 Femur-Joch an den Femur-Servo

Status: **wartet auf Halter A/B** · **6×**

<img src="bilder/schritte/B5.jpg" width="720">
<img src="bilder/nah/B5_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/B5.glb`](3d/B5.glb)

**Du brauchst (je Durchgang, 6×):** 1 × Halter A (L-Winkel, Lagerseite); 1 × Halter B (Platte, Hornseite); 2 × Senkschraube M3×8 (DIN 7991); Werkzeug: Innensechskant 2,5 mm (M3), Kreuzschlitz PH1 (Servodeckel, Horn)

**Was du tust:**

1. Wie B3 am Femur-Servo: Halter B aufs Horn, Halter A aufs Lager, 2 × M3×8 Senkkopf.

**Warum:** Dieses Joch ist das Hüftgelenk-Gegenstück: Es hebt und senkt das ganze Bein.

**Prüfen:**

- [ ] Joch dreht frei.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 2 | M3×8 Senkkopf (DIN 7991) | bracket_A | bracket_B | 3.1 mm | berechnet aus CAD (Lochkette) |

</details>

### B6 Coxa-Halter an das Femur-Joch

Status: **wartet auf Halter A/B** · **6×**

<img src="bilder/schritte/B6.jpg" width="720">
<img src="bilder/nah/B6_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/B6.glb`](3d/B6.glb)

**Du brauchst (je Durchgang, 6×):** 1 × Halter A (L-Winkel, Lagerseite); 1 × Halter B (Platte, Hornseite); 4 × Zylinderschraube M3×12 (DIN 912); 2 × Senkschraube M3×8 (DIN 7991); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Coxa-Halter A Rücken an Rücken an den Halter A des Femur-Jochs.
2. 4 × M3×12 durch den einen in die Muttern des anderen.
3. Coxa-Halter B an Coxa-Halter A (2 × M3×8 Senkkopf) – die Gabel nimmt später den Hüftservo auf.

**Warum:** Die Coxa-Gabel verbindet das Bein mit dem Hüftservo auf der Grundplatte.

**Fallen:**

- ⚠️ Beide Halter A haben Muttern – geschraubt wird nur von einer Seite (Vorlage: 2 von 4 reichen).

**Prüfen:**

- [ ] Gabel steht im rechten Winkel zum Femur.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 2 | M3×8 Senkkopf (DIN 7991) | bracket_A | bracket_B | 3.1 mm | berechnet aus CAD (Lochkette) |
| 4 | M3×12 Zylinderkopf (DIN 912) | bracket_A | bracket_A | 8.1 mm | berechnet aus CAD (Lochkette) |

</details>

### B7 Fuß A an die Tibia-Spitze

Status: **wartet auf Fuß-Probe Welle 3** · **6×**

<img src="bilder/schritte/B7.jpg" width="720">
<img src="bilder/nah/B7_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/B7.glb`](3d/B7.glb)

**Du brauchst (je Durchgang, 6×):** 1 × Fuß A Kralle – Rahmen; 2 × Fuß A Kralle – Halbschalen links/rechts; 1 × Mikroschalter Omron D2F-L; 1 × Stahlstange 2 mm (Fuß); Werkzeug: Lötstation YIHUA mit Einschmelzspitze

**Was du tust:**

1. Mikroschalter anlöten, Adern in den verdeckten Kanal der Halbschale.
2. Schalter auf die 2 angedruckten Zapfen der linken Halbschale schieben, rechte Halbschale darauf, um die Tibia-Spitze legen.
3. Tibia-Querloch mit einem Stück 1,75-mm-Filament sichern.
4. Stange 15,9 mm in den Rahmen kleben (Sekundenkleber), Feder auf die Stange, Rahmen von unten einsetzen: die Stange gleitet in der Brücke.

**Warum:** Der Schalter meldet, wann der Fuß den Boden berührt – so weiß die Spinne, ob sie wirklich steht.

**Fallen:**

- ⚠️ Die 2 Opferrippen im Rahmenfenster vorher seitlich herausdrücken.

**Prüfen:**

- [ ] Fuß drücken: Schalter klickt, Multimeter zeigt Durchgang.

### B8 Bein prüfen

Status: **wartet auf B1–B7** · **6×**

<img src="bilder/schritte/B8.jpg" width="720">

3D mit Zusammenbau-Animation: [`3d/B8.glb`](3d/B8.glb)

**Du brauchst (je Durchgang, 6×):** ; Werkzeug: Servotester ReadyToSky, Labornetzteil Kiprim DC310S (6,0 V, Strombegrenzung)

**Was du tust:**

1. Von Hand durch beide Gelenke bewegen: nichts klemmt, kein Kabel wird gequetscht.
2. Am Tester (6,0 V, 1 A) jeden Servo kurz einzeln fahren.

**Warum:** Fehler am einzelnen Bein sind schnell behoben – an der fertigen Spinne nicht mehr.

**Prüfen:**

- [ ] Beide Gelenke laufen frei, Fußschalter schaltet.

## C Körper

_Hüftservos, Beine, Versteifungen_

### C1 Hüftservos von unten in die Grundplatte

Status: **wartet auf A5, A6**

<img src="bilder/schritte/C1.jpg" width="720">
<img src="bilder/nah/C1_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/C1.glb`](3d/C1.glb)

**Du brauchst:** 1 × Grundplatte; 6 × Servo GXservo QY3240MG (40 kg); 8 × Zylinderschraube M3×8 (DIN 912); 4 × Zylinderschraube M3×10 (DIN 912); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Servos von unten in die sechs Fenster (21 × 43 mm), Horn zeigt nach unten.
2. Nur die blauen Laschenlöcher verschrauben: M3×10 in Nr 12, 17, 23, 30; M3×8 in Nr 11, 18, 19, 20, 24, 29, 31, 32 (Lochtiefe verschieden).
3. Lila und rote Löcher bleiben frei – dort schraubt in C3 die untere Versteifung durch (erst nach den Beinen, weil Halter B von unten aufs Horn muss).

**Warum:** Die Hüftservos drehen die Beine nach vorn und hinten.

**Fallen:**

- ⚠️ Kabel aller sechs Servos nach innen zur Mitte führen.

**Prüfen:**

- [ ] 6 Servos fest, alle Hörner unten.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 4 | M3×10 Zylinderkopf (DIN 912) | base | Servolasche | 2.57 mm | Servolasche (Laschendicke 2,57 gemessen); Lage aus CAD |
| 8 | M3×8 Zylinderkopf (DIN 912) | base | Servolasche | 2.57 mm | Servolasche (Laschendicke 2,57 gemessen); Lage aus CAD |

</details>

### C2 Beine an die Hüftservos

Status: **wartet auf B8, C1**

<img src="bilder/schritte/C2.jpg" width="720">
<img src="bilder/nah/C2_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/C2.glb`](3d/C2.glb)

**Du brauchst:** 6 × Halter B (Platte, Hornseite); 6 × Servohorn 25T aus dem Hebelset; Werkzeug: Servotester ReadyToSky, Innensechskant 2,5 mm (M3), Kreuzschlitz PH1 (Servodeckel, Horn)

**Was du tust:**

1. Hüftservos auf 1500 µs, Hörner in Mittelstellung.
2. Jedes Bein mit seiner Coxa-Gabel um den Hüftservo: Halter B von unten aufs Horn, Halter A aufs Lager oben.
3. Bein-Nummern 1–6 = Firmware-Reihenfolge (1 = vorne rechts).

**Warum:** Erst jetzt kann die Spinne die Beine schwenken. Mitte zu Mitte montiert, stößt kein Bein früher an.

**Prüfen:**

- [ ] Alle 6 Beine stehen gerade nach außen.

### C3 Untere Versteifung von unten

Status: **wartet auf C2**

<img src="bilder/schritte/C3.jpg" width="720">
<img src="bilder/nah/C3_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/C3.glb`](3d/C3.glb)

**Du brauchst:** 1 × Untere Versteifung; 12 × Senkschraube M3×12 (DIN 7991); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Versteifung von unten anlegen, Senkungen zeigen nach außen (unten).
2. 12 Senkschrauben M3×12 durch Versteifung UND Servolasche in die Muttern der Grundplatte.

**Warum:** Ohne Versteifungen biegt sich die Grundplatte unter dem Gewicht der Spinne. Die Vorlage nennt sie ausdrücklich nicht optional.

**Fallen:**

- ⚠️ Muss die Servos berühren – sonst hält sie nichts.
- ⚠️ An 2 Stellen hat M3×12 nur 3,3 mm Gewinde (Klemmlänge 8,7); hält es nicht, dort M3×14 nehmen.

**Prüfen:**

- [ ] Versteifung liegt flächig an den Servos an, Platte biegt sich nicht.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 10 | M3×12 Senkkopf (DIN 7991) | base | bottom_stiffeners | 7.7 mm | berechnet aus CAD (Lochkette, Servolasche dazwischen) |
| 2 | M3×? (am Bau prüfen) Senkkopf (DIN 7991) | base | bottom_stiffeners | 8.7 mm | berechnet aus CAD (Lochkette, Servolasche dazwischen) – keine Normlänge passt, am Bau prüfen |

</details>

### C4 Obere Versteifung von oben

Status: **wartet auf C3**

<img src="bilder/schritte/C4.jpg" width="720">
<img src="bilder/nah/C4_1.jpg" width="360">
<img src="bilder/nah/C4_2_schnitt.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/C4.glb`](3d/C4.glb)

**Du brauchst:** 1 × Obere Versteifung; 4 × Zylinderschraube M3×10 (DIN 912); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Opferrippen aus den Fenstern mit dem Seitenschneider herausknipsen (die geriffelte Füllung).
2. Erst wenn alle 6 Hüftservos sitzen: Versteifung von oben auf die Servos setzen (Zinken neben die mittleren Servos, V-Kerben um die Ecken der schrägen).
3. Unter jeden der 4 Schraubpunkte (Einsätze Nr 5–8) 1,2 mm Abstand legen: zwei M3-Unterlegscheiben oder gedruckte Distanzscheibe Ø 6,4/3,4 × 1,2.
4. 4 × M3×10 von oben, nur so fest, dass die Versteifung auf den Servos anliegt.
5. Beim Deck (D3) kommen diese 4 Schrauben einzeln wieder heraus und werden durch lange M3×35 ersetzt (Abstand bleibt drin).

**Warum:** Sie klemmt die Hüftservos von oben – zusammen mit der unteren wird der Körper steif. In der Vorlage klemmt sie zusätzlich die Elektronikplatte (4,5 mm, für Pi/Servo2040) auf die Grundplatte: daher die Auflagen und Schlitze an ihrer Unterseite. Bei uns ersetzt das Deck V3 diese Platte.

**Fallen:**

- ⚠️ Ohne Elektronikplatte schwebt die Versteifung an den Schraubpunkten 1,2 mm über der Grundplatte (z 15,2 gegen 14,0) – ohne Abstand biegt sie sich beim Festziehen.
- ⚠️ Die Schlitze bleiben leer; nichts von uns ragt hinein (Hüfte ±40° geprüft).
- ⚠️ Die Senkungen nehmen den Schraubenkopf ganz auf; später stehen dort die Hülsen des Decks.

**Prüfen:**

- [ ] Liegt auf den Servos auf.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 4 | M3×10 Zylinderkopf (DIN 912) | base | top_stiffeners | 3.3 mm | berechnet aus CAD (Lochkette, Servolasche dazwischen) |
| 4 | M3×35 Zylinderkopf (DIN 912) | base | top_stiffeners, huelsen, deck | 29.38 mm | deck_kette.py: Strahlen durch den Zwilling (Kopf in der Deck-Senkung bis ruthex-Einsatz der Grundplatte) |

</details>

### C5 Akkuhalter (nur mit Vorlage-Akku)

Status: **noch nicht konstruiert – wartet auf Entscheidung Akku: Vorlage-Halter oder Hinterleib**

<img src="bilder/schritte/C5.jpg" width="720">
<img src="bilder/nah/C5_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/C5.glb`](3d/C5.glb)

**Du brauchst:** 1 × Akkuhalter (Vorlage); 4 × Senkschraube M3×16 (DIN 7991); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Akkuhalter von unten unter die untere Versteifung.
2. 4 × M3×16 Senkkopf durch Akkuhalter UND Versteifung in die Muttern der Grundplatte.

**Warum:** In der Vorlage trägt dieser Halter den Akku unter dem Körper. Bei uns soll der Akku in den Hinterleib – dann entfällt der Schritt.

**Fallen:**

- ⚠️ Die 4 Löcher gehen durch zwei Teile: kurze M3×6 würden nur den Halter fassen (berechnet: Klemmlänge 12,1 mm).

**Prüfen:**

- [ ] Halter sitzt fest, Versteifung liegt weiter an den Servos an.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 4 | M3×16 Senkkopf (DIN 7991) | base | battery_mount, bottom_stiffeners | 12.1 mm | berechnet aus CAD (Lochkette) |

</details>

## D Elektronik

_Deck, Jetson, Servo2040, Strom_

### D1 Deck vormontieren: Servo2040 darunter

Status: **wartet auf Deck V3 (Welle 10), M2,5-Schrauben und Abstandshülsen**

<img src="bilder/schritte/D1.jpg" width="720">
<img src="bilder/nah/D1_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/D1.glb`](3d/D1.glb)

**Du brauchst:** 1 × Deck V3 (Jetson 86 × 58, Befestigung ±32,6); 1 × Pimoroni Servo2040; 4 × Zylinderschraube M2,5×14 (Servo2040); 4 × Abstandshülse M2,5 × 5 mm (Servo2040 unter dem Deck); 4 × Mutter M2,5 (DIN 934, SW 5); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Deck umgedreht auf den Tisch legen (Unterseite nach oben).
2. M2,5×14 von oben durch die 4 Langlöcher stecken, auf der Unterseite je eine Abstandshülse 5 mm aufstecken.
3. Servo2040 mit den Bauteilen zum Deck aufsetzen, Muttern M2,5 aufdrehen.
4. In den Langlöchern so schieben, dass das USB-Kabel zum Jetson hinten durch die Kabelöffnung passt.

**Warum:** Die Servo2040 steuert alle 18 Servos. Unter dem Deck ist sie geschützt und nah an den Servokabeln.

**Fallen:**

- ⚠️ Ohne Abstandshülsen drücken die Bauteile der Platine gegen das Deck.

**Prüfen:**

- [ ] Platine hängt frei, nichts berührt das Deck.

### D2 Deck vormontieren: Jetson darauf

Status: **wartet auf D1 und M2,5-Schrauben**

<img src="bilder/schritte/D2.jpg" width="720">
<img src="bilder/nah/D2_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/D2.glb`](3d/D2.glb)

**Du brauchst:** 1 × Deck V3 (Jetson 86 × 58, Befestigung ±32,6); 1 × Jetson Orin Nano Super; 4 × Zylinderschraube M2,5×16 (Jetson); 4 × Mutter M2,5 (DIN 934, SW 5); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Je eine Mutter M2,5 in die 4 Sechskant-Taschen auf der Unterseite des Decks drücken.
2. Deck wenden, Jetson auf die 4 Bolzen (Lochbild 86 × 58) setzen.
3. M2,5×16 von oben durch Platine und Bolzen in die Muttern.

**Warum:** Die Bolzen halten die Platine 8 mm über dem Deck: Luft für Kühlung und Kabel darunter.

**Fallen:**

- ⚠️ Die Funkantennen-Kabel unter dem Jetson nicht einklemmen.

**Prüfen:**

- [ ] Jetson sitzt auf allen 4 Bolzen, Platine biegt sich nicht.

### D3 Fertiges Deck auf die Spinne: 4 lange Schrauben bis in die Grundplatte

Status: **wartet auf Deck V3 (Welle 10) und M3×35**

<img src="bilder/schritte/D3.jpg" width="720">
<img src="bilder/nah/D3_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/D3.glb`](3d/D3.glb)

**Du brauchst:** 4 × Hülsen Ø 6,4 (Deck-Auflage); 1 × Deck V3 (Jetson 86 × 58, Befestigung ±32,6); 4 × Zylinderschraube M3×35 (DIN 912, Deck → Grundplatte); Werkzeug: Innensechskant 2,5 mm (M3)

**Was du tust:**

1. Eine der 4 Schrauben M3×10 der oberen Versteifung (C4) herausdrehen.
2. Hülse auf die frei gewordene Senkung stellen, vormontiertes Deck (mit Jetson und Servo2040) darauflegen.
3. M3×35 von oben durch Deck und Hülse, durch die Versteifung bis in den ruthex-Einsatz der Grundplatte, nur leicht anziehen.
4. Die nächste Ecke genauso, immer nur eine Schraube auf einmal tauschen. Zum Schluss alle 4 über Kreuz festziehen.

**Warum:** Eine lange Schraube hält Deck, Hülse, Versteifung und Grundplatte zusammen. Darum tauschen wir die kurzen Schrauben der Versteifung gegen lange.

**Fallen:**

- ⚠️ Nie alle 4 kurzen Schrauben gleichzeitig lösen: Die Versteifung hält die Hüftservos.
- ⚠️ Deck V2 passt nicht: Dort sitzen die Löcher 1,7 mm daneben (x ±34,3), deshalb Deck V3.
- ⚠️ Zwischen Hülse und Hüftservo bleiben nur 0,85 mm: Hülse senkrecht halten, nicht kippen.

**Prüfen:**

- [ ] Deck liegt auf allen 4 Hülsen plan auf, nichts wackelt.
- [ ] Schraubenkopf steckt ganz in der Senkung des Decks.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 4 | M3×35 Zylinderkopf (DIN 912) | base | top_stiffeners, huelsen, deck | 29.38 mm | deck_kette.py: Strahlen durch den Zwilling (Kopf in der Deck-Senkung bis ruthex-Einsatz der Grundplatte) |

</details>

### D4 Strom und erster Test

Status: **noch nicht konstruiert – wartet auf Stromplan (docs/kabelplan.md)**


**Du brauchst:** ; Werkzeug: Labornetzteil Kiprim DC310S (6,0 V, Strombegrenzung), Multimeter Kaiweets KM601

**Was du tust:**

1. Servostrom über die Klemme der Servo2040 (Leiterbahn für > 5 V trennen, siehe kabelplan.md).
2. Erster Strom NUR am Labornetzteil, Strombegrenzung niedrig, dann steigern.

**Warum:** Am Labornetzteil sieht man jeden Fehler als Strom, bevor etwas warm wird.

**Prüfen:**

- [ ] Ruhestrom plausibel, kein Servo zuckt unkontrolliert.

## E Hülle und Kopf

_Vorderkörper, Hinterleib, Schwenk-Neige-Kopf, Riss-Licht_

### E1 Rumpf und Kopf

Status: **noch nicht konstruiert – wartet auf Konstruktion (Plan Teil B/C)**

<img src="bilder/schritte/E1.jpg" width="720">
<img src="bilder/nah/E1_1.jpg" width="360">

3D mit Zusammenbau-Animation: [`3d/E1.glb`](3d/E1.glb)

**Was du tust:**

1. Kopf mit 2 × MG90S auf den Drehteller vorn.
2. Vorderkörper und Hinterleib mit Magneten aufsetzen, Riss-Licht anschließen.

**Warum:** Die Hülle schützt die Elektronik; der Kopf lässt die Kamera sich umsehen.

<details><summary>Schrauben aus dem CAD berechnet</summary>

| Stück | Schraube | Mutter in | durch | Klemmlänge | Herkunft |
|---|---|---|---|---|---|
| 2 | M3×? (am Bau prüfen) Senkkopf (DIN 7991) | augen | – | – mm | Lochkette ohne Klemmlänge (Netz prüfen) – am Bau prüfen |
| 2 | M3×10 Senkkopf (DIN 7991) | bauchplatte | deck | 4.1 mm | berechnet aus CAD (Lochkette) |

</details>

## F Inbetriebnahme

_Kalibrierwerte, Aufstehen, erster Schritt_

### F1 Kalibrierwerte eintragen und aufstehen

Status: **noch nicht konstruiert**


**Was du tust:**

1. Die Pulse aus A6 in config.yml (hardware.pulses) übernehmen.
2. Spinne aufgebockt einschalten, Aufstehen am Tisch.
3. Firmware-Grenzen Coxa ±35°, Femur ≤ +60° beachten (Rumpf-Prüfung).

**Warum:** Erst mit kalibrierten Servos stehen alle sechs Füße gleichzeitig auf dem Boden.

**Fallen:**

- ⚠️ Firmware-Hinsetzen (Coxa 90°) fährt die Beine in den Rumpf – vorher anpassen.

## Wie diese Anleitung entsteht

1. Inhalte nur in `anleitung.json` pflegen (Status, Texte, Teile).
2. `werkzeug/bauanleitung/bauen.sh` – berechnet `schrauben.json` aus dem 3D-Zwilling, rendert Bilder und 3D je Schritt (Blender) und schreibt dieses README.
3. Die Werkstatt (Reiter „Bauen“) liest dieselbe JSON; Haken, Notizen und echte Fotos liegen dort.
