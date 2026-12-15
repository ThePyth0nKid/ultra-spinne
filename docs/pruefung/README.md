# Gesamtprüfung Ultra-Spinne (lebend)

Angelegt 15.12.2026 nach Nelsons Auftrag: „Schau dir nochmal alle Segmente an, wirklich alles, ob alles zusammenpasst.
Mach dir Listen … Ich drucke viele Dinge zweimal. Das darf nicht passieren.“

**Regel ab jetzt (Druck-Tor):** Ein Teil wird nur gedruckt, wenn ALLE seine Schnittstellen in Liste 3 auf ✅ stehen
(oder ausdrücklich als Probe gekennzeichnet sind und Nelson die Probe freigibt). Jede Zeile nennt, WIE geprüft wurde.

Prüfarten: **M** = am echten Teil gemessen · **R** = im CAD gerechnet (Überschneidung/Abstand) · **S** = in Bewegung
simuliert (Zwilling, alle Gelenkstellungen) · **P** = Probedruck am echten Teil · **–** = ungeprüft.

---

## Liste 1: Fehler bisher und welche Regel sie künftig verhindert

| # | Datum | Was | Ursache | Regel / Prüfung, die das künftig fängt |
|---|---|---|---|---|
| F1 | 24.11. | Passtest 1 Spaghetti | AMS meldete PLA, PETG steckte drin | Material vor jedem Druck bei Nelson bestätigen (seit 15.12. Fach 0 = PETG laut Status UND Nelson) |
| F2 | 25.11. | Fuß V1/V2: Hebel klemmt, Stange geht nicht durch | Spiel geschätzt (2,05/2,3 zu eng), Hebelbreite nicht gemessen | Gleit-/Pressmaße nur aus Probe (Stange 2,4 Press / 2,8 Gleit), Bauteil-Maße messen (M) |
| F3 | 25.11. | Deck V1: Jetson-Löcher falsch | Lochbild aus Gehäusedaten geschätzt (83 × 56,7) | Lochbilder nur gemessen (M) oder per Lehre (P) |
| F4 | 25.11. | Kinn: Bohrung ausgebrochen | Bohrung zu nah an der 45°-Kante | Randabstand ≥ 1,5 × Bohrung in der Druck-Prüfung |
| F5 | 28.11. | Welle 2 Spaghetti (74 %) | frei schwebende Flächen, Stützen aus | `druck_pruefen.py` Pflicht (rot = nie) |
| F6 | 28.11. | Fußserie gestoppt | kein Platz für Kabel/Anschlüsse | Kabelweg ist Schnittstelle (Liste 3, K-Zeilen) |
| F7 | 13.12. | Deck-Druckfile fast doppelt gedruckt | altes 3MF mit altem Lochbild lag noch da | 3MF immer frisch aus dem CAD, Prüfsumme in `.pruefung.json` |
| F8 | 14.12. | Deck V2 passt nicht | Befestigung ±34,3 aus URDF statt ±32,62 aus der echten STL | Gegenstück immer aus der Datei, die WIRKLICH gedruckt wurde (Liste 2, Spalte „gültige Datei“) |
| F9 | 14.12. | Welle 7a Testfüße: Schalter zu eng, Stifte passen nicht | Schaltertasche 0,1 Spiel; Filamentstifte aus alter Drucklage | Spiel ≥ 0,25 je Seite für eingelegte Kaufteile; Drucklage-Folgen prüfen |
| F10 | 15.12. | Welle 9 Probefuß: Opferrippen blockieren | Hilfsgeometrie im Bewegungsraum, Prüfung nur mit Serienteil | Einbauprüfung IMMER mit der Druckdatei-Geometrie über den ganzen Hub (R+S) |
| F11 | 15.12. | (verhindert) Halter A + Servo-Deckel nach Vorlage | Vorlage für MG996R: Laschen-Unterseite 30,0 über Boden, QY3240MG 26,62 | Kaufteil-Modell aus Messung (cad/servo_qy3240.py) statt Platzhalter, Liste 3 S-Zeilen |
| F12 | 15.12. | (gefunden) Zwilling zeigt nicht den Druckstand | nutzt Vorlage-STL, MG996R, alten Fuß, ohne Servo-Deckel | Zwilling aus Liste 2 „gültige Datei“ bauen, vor jeder Bewegungsprüfung |
| F13 | 15.12. | (gefunden) Bauanleitung A5 nannte 32 × Kit-Einsatz (Ø 5) für die Grundplatte | Kleinteil-ID nach ruthex-Umstellung nicht nachgezogen | Kleinteile je Schritt gegen `teile/ruthex/*.json` (loch_d) prüfen; A5 = ruthex, em45 nur Femur/Tibia |
| F14 | 15.12. | (gefunden) Obere Versteifung schwebt 1,2 mm ohne Vorlage-Elektronikplatte | weggelassenes Vorlage-Teil war Zwischenlage einer Schraubkette | Bei jedem weggelassenen Vorlage-Teil prüfen, ob es in einer Kette klemmt (Abstand an allen Schraubpunkten messen) |

---

## Liste 2: Teile und welche Datei gilt

| Teil | Stück | gültige Datei (nur diese drucken!) | gedruckt | Maßherkunft | Status |
|---|---|---|---|---|---|
| Femur | 6 | Vorlage `femur.stl` (Einsätze Ø 4,5, Set-Einsätze drin) | 6 (25.11.) | Vorlage | ⚠ Servo-Passung ungeprüft (S1, S2) |
| Tibia | 6 | Vorlage `tibia.stl` | 6 (25.11.) | Vorlage | ⚠ Passung Halter A ungeprüft (S6) |
| Grundplatte | 1 | `teile/ruthex/base_ruthex.stl` | 1 (Welle 8) | Vorlage + ruthex, Laschen 48,0 (P: Lehre) | ⚠ Servo eingesetzt? (S3), Einsätze offen |
| Untere Versteifung | 1 | Vorlage `bottom_stiffeners.stl` | 1 (Welle 4a) | Vorlage | ⚠ gegen QY-Servo ungeprüft (S4) |
| Obere Versteifung | 1 | `teile/eigen/obere_versteifung.stl` | 1 (Welle 5c) | Vorlage + Opferrippen | ⚠ gegen QY-Servo ungeprüft (S4) |
| Hülsen Ø 6,4 | 4 | Rumpf d1 | 4 (25.11.) | R (Deck-Kette) | ✅ R |
| Deck V3 | 1 | `druck/welle10/deck_v3/deck_v3.stl` | druckt (Welle 10) | R (Kette ±32,62), Jetson 86 × 58 (M+P) | 🟡 Servo2040-Lage, Kabel (K) |
| Halter A (Joch) | 18 | **neu zu bauen** (Vorlage `motor_bracket` = MG996R-Höhe) | 0 | – | ❌ an QY-Höhe anpassen (S5) |
| Halter B | 18 | Vorlage `bracket_B.stl` | 1 brauchbar (Welle 2) | Vorlage | ⚠ Horn-Passung (S5) |
| Servo-Deckel mit Lager | 12 | **neu zu bauen** (Vorlage `servo_mod` passt nicht auf QY-Deckel) | 0 | – | ❌ Messung fehlt (Messliste) |
| Fuß A geteilt | 6 | `fuss_design.py geteilt` | Probe Welle 11 bereit | R (Hub 0–2,9) | 🟡 Probe |
| Kalibrier-Set, Lehren | – | `teile/eigen/` | ✅ | P | ✅ |
| Vorderkörper, Hinterleib, Bauchplatte, Kopf | je 1 | `cad/ultra_rumpf.py` | 0 | R (MG996R!) | ❌ neu prüfen nach QY-Modell, Jetson-Umriss |
| Kabelrohr-Clips, Steckleiste | 12+12+6 | `cad/kabel.py` | 0 (Welle 2 gescheitert) | Annahme Servokabel 3,8 × 1,4 | ❌ Kabel messen |

---

## Liste 3: Schnittstellen (jede Stelle, an der zwei Dinge zusammenkommen)

| # | Schnittstelle | geprüft | Ergebnis | Was fehlt |
|---|---|---|---|---|
| S1 | Servo ↔ Femur-Tasche (2 je Femur, Laschen 48,0) | P (Lehre 48,0) + R (15.12.) | ✅ Fenster 21,0 × 43,0, Servo 20,2 × 40 → 0,4 mm Luft je Seite; Eindringtiefe wie MG996R (< 0,3 = Auflage) | ML8: echter Servo probeweise |
| S2 | Servowelle ↔ Gelenkachse (Höhe Horn über Laschen) | – | QY 11,97 über Laschen-Oberseite, MG 11,55 (+0,4) | Sockelhöhe + Wellenlage (Abstand zum Ende) messen |
| S3 | Hüftservo ↔ Grundplatte (6 Fenster, ruthex) | P (Lehre) + R (Restwand, 15.12. Eindringtiefe) | ✅ Fenster 21 × 43, 0,27 mm = Auflage | ML8 |
| S4 | Hüftservo ↔ untere/obere Versteifung | R (15.12.) | ✅ unten 0,31 (Auflage), oben 0,70 wie MG996R (Vorlage-Eigenheit) – auch mit Deckel +2,6 (Annahme) | nach ML2 neu rechnen |
| S5 | **Joch: Halter A + B um den Servo (Horn oben, Lager unten)** | R (15.12.) | ❌ Halter A Lagerseite innen bei z −27,1 (Laschen-Unterseite = 0); MG996R-Deckel reicht bis −30 (Zapfen −31,1), QY-Boden bei −26,62. Dazu Horn-Auflage +2,5 (Annahme ML1) → Lücke Servoboden ↔ Lager ≈ 6 mm statt Zapfen | ML1, ML4, ML5 → Servo-Deckel (Zapfen ≈ 6 mm länger) ODER Halter A kürzer → 1 Joch-Probe |
| S6 | Halter A ↔ Tibia / Halter A ↔ Halter A (Coxa–Femur) | – | Vorlage-Lochbild | R mit gültigen Dateien |
| S7 | Fuß ↔ Tibia-Spitze (Querstift) | R | ✅ (Halter aus Tibia-STEP gebohrt) | P (Welle 11) |
| S8 | Fuß: Rahmen ↔ Halter ↔ Kralle ↔ Schalter | R über Hub | ✅ 0 mm³ | P (Welle 11) |
| S9 | Deck ↔ Hülsen ↔ obere Versteifung ↔ Grundplatte (M3 × 35) | R (Kette) | ✅ ±32,62 | P nach Welle 10 |
| S9b | Obere Versteifung ↔ Grundplatte an den 4 Schraubpunkten | R (15.12.) | ⚠ 1,2 mm Luft (z 15,2 / 14,0): in der Vorlage füllt die Elektronikplatte, die wir nicht drucken | 1,2 mm Distanz (2 U-Scheiben oder Druck Ø 6,4/3,4) |
| S10 | Jetson ↔ Deck (86 × 58, M2,5 × 16) | M + P (Lehre) | ✅ | – |
| S11 | Servo2040 ↔ Deck (M2,5 × 14 + Hülse 5) | R | 🟡 | Lochbild am Board messen |
| S12 | Hülse ↔ Hüftservo-Ecke | R mit MG996R: 0,85 mm | ⚠ | R mit QY-Modell |
| S13 | Rumpfschalen ↔ Beine in Bewegung | S mit MG996R | ⚠ | S mit QY-Modell + gültigen Dateien |
| S14 | Bein ↔ Bein in Bewegung | S mit MG996R | ⚠ | wie S13 |
| S15 | Teile INNERHALB eines Beins über den ganzen Gelenkweg | – | ❌ wird bisher nicht geprüft | neuer Prüfstand (Liste 4) |
| K1 | Servokabel-Wege Femur/Tibia (Clips) | – | Annahme 3,8 × 1,4 | Kabel messen |
| K2 | Fußkabel durch Kanal in der Kralle | R | ✅ Kanal 2,2 × 2,2 | P |

---

## Liste 4: Prüfstand (Simulation), Stand und Plan

**Stand 15.12. nachmittags:** `cad/servo_qy3240.py` (Servo aus Messung, Annahmen markiert) und `werkzeug/pruefstand.py`
(Voxel-Vergleich MG996R ↔ QY3240MG über alle Teile, Ruhelage über `kinematik.link_lagen`). Genauer: Oberflächenpunkte jedes
Teils im Servo-Rahmen, Eindringtiefe je Quader (Skript im Bericht 15.12.). Falle: `teile.json`-`T` ist relativ zum Link,
erst `link_lagen(kin)[link] @ T` ergibt die Weltlage (Lagen in m, Netze in mm).


1. **Kaufteil-Modell QY3240MG** (`cad/servo_qy3240.py`) aus den Messungen vom 13.12., Unbekanntes als markierte Annahme.
2. **Zwilling auf gültige Dateien umstellen** (Liste 2) und den Servo-Deckel aufnehmen.
3. **Prüfung innerhalb jedes Beins**: Coxa −35…+35, Femur −90…+60, Tibia −120…0 in Schritten, jedes Teilpaar
   (Servo, Halter, Femur, Tibia, Fuß) auf Überschneidung; Ergebnis je Paar mit kleinstem Abstand.
4. **Bewegungen** aus der Firmware (`bewegungen/*.json`) erneut mit QY-Modell: Boden, Beine, Rumpf.
5. Ergebnis in Liste 3 eintragen. Erst dann Halter A, Servo-Deckel, Rumpfschalen drucken.

## Vergleich Platzhalter MG996R (Vorlage) ↔ unser QY3240MG (15.12., Schnitte durch `MG996R.stl`, Fotos 166–195)

Maße in mm, gemessen vom Gehäuseboden. „?“ = Deutung aus den Fotos, noch nicht bestätigt.

| Maß | MG996R-Platzhalter | QY3240MG | Unterschied | trifft |
|---|---|---|---|---|
| Laschen-Unterseite | 30,0 (inkl. Vorlage-Deckel) | 26,62 | **−3,4** | Joch unten (Halter A, Servo-Deckel), Femur unten |
| Laschendicke | 2,5 | 2,57 | +0,07 | – |
| Gehäusedeckel oben über Laschen-Oberseite | 6,0 | 8,56 ? (37,75) | **+2,6 ?** | Femur-/Grundplatten-Oberseite, Hülsen |
| Sockel-Oberkante (Auflage Horn) über Laschen-Oberseite | 7,5 | 9,96 ? (39,15) | **+2,5 ?** | **Halter B + jedes Gelenk** |
| Wellenspitze über Laschen-Oberseite | 11,55 | 11,97 | +0,4 | Hornsitz |
| Wellenlänge über Sockel | 4,05 | 2,01 ? | −2,0 ? | Horn-Eingriff |
| Wellenmitte ↔ nahe Stirnseite | 9,73 | ? | ? | Gelenkachse, Femur |
| Gehäuse | 40,0 × 19,5 | 40 × 20,2 | +0,7 breit | Femur-/Grundplatten-Fenster |
| Laschen gesamt | 54,0 | 49,67 über die Schlitze | – | Lehre 48,0 passt (P) |

## Messliste für Nelson (was nur am echten Teil geht)

Jeweils ein Foto mit Messschieber, Servo liegt auf der Seite, Welle zeigt nach rechts.

| # | Maß | So messen | Wozu |
|---|---|---|---|
| ML1 | Laschen-Oberseite → Oberkante Sockel (dort sitzt das Horn auf) | Tiefenmaß (Stange hinten am Messschieber) von der Sockel-Oberkante bis auf die Lasche | S2, S5 (Verdacht +2,5 mm) |
| ML2 | Laschen-Oberseite → Gehäusedeckel oben | wie ML1, aber bis zur Deckelfläche neben dem Sockel | S1, S3, S12 |
| ML3 | Wellenmitte → nahe Stirnseite | Messschieber von der Stirnseite bis zur Wellenkante, dann + 3,0 (halber Wellen-Ø) | Gelenkachse |
| ML4 | Unterseite: Deckel | Foto von unten mit Lineal; Abstand der 4 Schrauben lang/kurz; gibt es unten eine Lagerbuchse/einen Zapfen? | Servo-Deckel mit Lager (S5) |
| ML5 | Servohorn, das wir nehmen | Ø bzw. Länge, Dicke der Nabe, Lochabstand | Halter B (S5) |
| ML6 | Servokabel | Breite × Dicke | K1 |
| ML7 | Servo2040 | Lochbild Mitte–Mitte | S11 |
| ML8 | 1 Servo probeweise in Femur und Grundplatte setzen | Foto: sitzt es, steht etwas über, klemmt es? | S1, S3 |
