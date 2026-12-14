# Ultra-Spinne: einmal alles durchdenken, dann in wenigen Wellen drucken

## Context
Nelson will keinen Plastikschrott: Bevor wieder gedruckt wird, soll das ganze Design einmal durchgedacht sein.
Stand 28.11.:
- Gedruckt sind 6 Femur, 6 Tibia, Deck, Kinn, Hülsen und der Fuß-V3-Passtest.
- Deck V1 passt nicht auf den Jetson, weil die Lochmaße geschätzt waren.
- Das Kinn ist an der 45°-Bohrung ausgebrochen.
- Neuer Wunsch: Die Kamera soll schwenkbar werden, damit die Spinne sich umsehen kann.
- Labornetzteil, Messschieber und Lern-Anwendung (`werkzeug/netzteil/`) sind da.

Bei der Durchsicht fiel auf, dass diese Teile der Vorlage auf keiner Liste stehen:
- `base`, `top_stiffeners`, `bottom_stiffener`
- 6 × `motor_bracket` (Hüfte)
- 18 × `servo_mod` (Lagerdeckel unter jedem Servo, braucht ein Kugellager **F686ZZ**, laut Inventur nicht vorhanden)
- `battery_mount`

`servo_mod` und `battery_mount` sind für MG996R bzw. bestimmte Spannungswandler gebaut und passen so nicht auf unsere Teile.

Ziel: eine lebende Stückliste, alle offenen Maße gemessen, ein geprüftes Gesamtmodell. Danach wird in drei Wellen gedruckt, jede größere Welle erst nach einem kleinen Passtest.

## Phase A: Messen und Klären (Nelson, je wenige Minuten, mit Anleitung im Labor)
1. **Jetson-Löcher:** Papier-Punktabdruck aller 4 Löcher auf der Schneidematte, Foto von oben. Ich lese beide Abstände ab.
2. **Fuß-V3-Passtest:** Welche Variante (Ruhe 4,4 / 5,0 / 5,6 mm) schaltet sauber? Gleitet die Stange? Foto oder kurzes Video.
3. **Servo-Unterseite für `servo_mod`:** Deckel-Schraubenbild und Höhe mit dem Messschieber, Foto auf der Matte. Frage: Sind Lager F686ZZ da, oder kommen sie auf die Bestellliste? 18 Stück, ca. 10 €.
4. **Strom:** Labor-Lektionen 0–5 mit Servo und ReadyToSky-Tester bei 6,0 V. Ruhe, Bewegung und Last werden mit CSV gemessen. Daraus folgen Akku, Querschnitte und Sicherung.
5. **Werkzeug und Kleinteile:** Fotos der Crimpzangen mit Einsätzen, Litze, Stecker, vorhandene Akkus. Wie viele SG90, gibt es andere kleine Servos?
6. **Osmo:** Höhe des Schnellwechsel-Adapters. Bisher ist `OSMO_UEBER_ACHSE` = 24 mm geschätzt.

Alles kommt in `docs/stand.md` und in die Inventur `~/projects/inventur/inventur.md`.

## Phase B: Design (Claude, CAD per build123d, geprüft mit den vorhandenen Werkzeugen)
1. **Lebende Stückliste** `docs/stueckliste.md`: jedes Teil mit Anzahl, Quelle (Vorlage oder eigen), Status (gedruckt/passt/ändern/fehlt), Druckzeit, Gramm und Schrauben/Einsätzen. Dazu die Bestellliste, abgeglichen mit der Inventur. Hinweis: M3-Einsätze werden ≈ 92 gebraucht, ruthex ≈ 100 plus Set sind vorhanden.
2. **Strom- und Kabelkonzept** (nach A4):
   - Laut Etikett laufen die Servos mit 7,4 V. Dann reicht womöglich ein **2S-LiPo direkt an den Servos**, ohne 20-A-Wandler. Das prüfen wir am Netzteil bei 7,4 und 8,4 V, aber erst nach Nelsons Ja.
   - Der Jetson braucht 9–20 V, also einen eigenen Aufwärtswandler oder einen 3S-Akku mit Abwärtswandler für die Servos.
   - Die Entscheidung fällt mit Zahlen. Danach folgt ein Schaltplan mit Querschnitten, Sicherungen, XT60, Hauptschalter, Steckern passend zu Nelsons Crimpzangen, und dem Kabelweg je Bein (die hinteren Beine brauchen laut Vorlage Verlängerungen).
3. **`servo_mod` neu** für den QY3240MG (A3), **`motor_bracket`** gegen die 40-kg-Maße prüfen bzw. anpassen. Dafür vorhandenes `werkzeug/step_analyse.py` und die Femur-Anpassung als Muster nutzen.
4. **Deck V2** (`cad/ultra_rumpf.py`):
   - gemessene Jetson-Löcher
   - Klebeflächen für die 2 WLAN-Antennen oder Bohrungen für SMA-Antennen
   - Kabelkanäle
   - Akkuplatz aus B2
   - Kopf-Schwenkservo vorn
5. **Schwenk-Neige-Kopf** (ersetzt `kinn()` und `kopfhaube()`):
   - Schwenken: Servo stehend im Deck vorn, ±90°. Neigen: Gabel mit GoPro-3-Fingern, −30…+20°.
   - Die Haube mit den 4 Spinnenaugen dreht mit, der Riss-Look bleibt.
   - Servowahl nach A5: SG90 schafft das Moment rechnerisch (Osmo 146 g ≈ 0,4 kg·cm bei 25 mm Hebel, SG90 1,8 kg·cm). Gegen Ruckeln und Stöße empfehle ich aber MG90S mit Metallgetriebe.
   - Ansteuerung über die PWM-Pins 32/33 am Jetson, weil die Servo2040 mit 18 Beinen voll ist. Versorgung aus dem 5–6-V-Zweig.
   - Gewicht vorn und Schwerpunkt prüfe ich in der Simulation.
6. **Kinn-Lehre:** Bohrungen überall mit mindestens 3 mm Wand. Als Prüfregel in `rumpf_pruefen.py` aufnehmen.
7. **Prüfen** mit vorhandenen Werkzeugen:
   - `werkzeug/bein_sweep.py` → `freiraum.py` → `rumpf_pruefen.py`: Beinfreiraum ≥ 3 mm
   - neu: Kopf-Sweep über Schwenken und Neigen gegen Deck und Vorderkörper
   - Simulation `simulation.bullet` mit neuem Gewicht: steht und läuft 20 s, kippt nicht
8. **Abnahme durch Nelson:** Gesamtansicht im Artefakt (private Vorschau-Seite, nicht öffentlich) aktualisieren (`werkzeug/spinne_gesamt.py`, `rumpf_glb.py`, `ansicht_bauen.py`) mit Kopf, Akku und Kabeln. Die three.js-Seite vorher in Chrome prüfen, weil es dort am 25.11. Fehler gab.

## Phase C: Drucken in Wellen (jede Welle nur nach Nelsons Ja, Material vorher bestätigen)
- **Welle 1 – Lehren** (< 1 h, < 15 g PETG): Jetson-Lochlehre 1 mm dick, 1 × `servo_mod`, Kopf-Gelenk-Passtest (Horn-Sitz, Schwenklager). Danach je ein Foto von Nelson.
- **Welle 2 – Tragwerk:** Grundplatte, Versteifungen, 6 Hüft-Halter, 18 `servo_mod`, 6 Füße (Variante aus A2). Mit diesen Teilen ist die Spinne lauffähig und kann mit Servos und Netzteil auf dem Tisch stehen (Labor-Lektion „ein Bein“).
- **Welle 3 – Rumpf und Kopf:** Deck V2, Schwenkkopf mit Haube, Vorderkörper, Hinterleib, Bauchplatte. Die alten `d2`/`d3`-Dateien werden verworfen und neu geslict.
- Slicen und Starten mit `werkzeug/drucker/profil_flach.py`, `drucken.py`, `wache.py` (Status und Kamerabild bei 10/50/90 %).

## Verifikation
- Die Stückliste deckt jedes Teil der Vorlage ab, mit Abgleich gegen `vorlage/H-0996-Hardware/CAD/step/parts/*`.
- Rumpf-Prüfung grün: Freiraum ≥ 3 mm, Kopf-Sweep ohne Kontakt, Wandstärke an Bohrungen ≥ 3 mm.
- Die Simulation steht und läuft mit dem Gewicht von Kopf und Akku.
- Jede Lehre aus Welle 1 passt am echten Teil (Foto), bevor Welle 2 startet.
- Commits nach jeder Phase in `ultra-spinne` (Push nach Nelsons Ja). `docs/stand.md` und die Memory-Notiz werden nachgezogen.

## Sofort, sobald der Plan freigegeben ist
1. Commit des heutigen Stands: Labor-Anwendung, Fotos, `docs/stand.md`. Push nach Ja.
2. Stückliste B1 anlegen und Nelson die Messliste A als Checkliste geben, zum Beispiel als neue Lektion „Messen mit dem Messschieber“ im Labor.
