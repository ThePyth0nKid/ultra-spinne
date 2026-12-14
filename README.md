<p align="center"><img src="docs/marke/banner.png" alt="Ultra-Spinne: sechsbeiniger Laufroboter zum Nachbauen" width="100%"></p>

<p align="center">
<a href="README.en.md">English</a> ·
<a href="docs/bauanleitung/README.md">Bauanleitung</a> ·
<a href="docs/tagebuch/README.md">Bautagebuch</a> ·
<a href="docs/fotos/README.md">Fotos</a> ·
<a href="docs/stand.md">Maße und Entscheidungen</a>
</p>

Ein Hexapod mit 18 Servos und einem Jetson Orin Nano als Gehirn, gedruckt aus PETG. Die Mechanik baut auf
[H-0996](https://github.com/ggldnl/H-0996) von ggldnl auf. Für 40-kg-Servos, Gewindeeinsätze und einen Fuß mit
Bodenschalter ist sie umgebaut. Jede Datei, jedes Maß und jeder Fehlschlag liegt hier im Repo.

**Stand: Die Spinne läuft noch nicht.** Teile werden gedruckt, die Servos sind als Nächstes dran. Den Gang siehst du
schon im 3D-Zwilling, der mit der echten Firmware simuliert wird.

<table>
<tr>
<td width="38%"><img src="docs/marke/laufen.gif" alt="3D-Zwilling im Tripod-Gang der Firmware"></td>
<td><img src="docs/bauanleitung/bilder/schritte/E1.jpg" alt="Zusammengebaute Spinne im CAD"><br>
<sub>Links: der 3D-Zwilling im Tripod-Gang, Gelenkwinkel aus der Firmware in PyBullet. Oben: der Zielzustand aus der
Bauanleitung (orange = Rumpf).</sub></td>
</tr>
</table>

## Baufortschritt

| Teil | Stand |
|---|---|
| Femur, Tibia (6 Beine) | gedruckt, Gewindeeinsätze drin |
| Untere und obere Versteifung | gedruckt |
| Jetson-Deck V2 (Lochbild 86 × 58) | gedruckt |
| Lochbild-Lehren, Kalibrier-Set | gedruckt, Laschenmaß 48,0 mm bestätigt |
| Grundplatte mit ruthex-Löchern | im Druck |
| Fuß A „Kralle“ mit Bodenschalter | Probefuß Nr. 2 (Schalter auf angedruckten Zapfen) |
| Servohalter A/B | Joch-Probe vor der Serie |
| Servos kalibrieren, Firmware auf Servo2040 | offen |
| Kopf mit Osmo-Kamera, Rumpfschale | entworfen; Kinn V1 gedruckt, wird durch einen Schwenk-Neige-Kopf ersetzt |

## Hardware

| Teil | Modell | Notiz |
|---|---|---|
| Servos | 18× GXservo QY3240MG | 36 kg·cm bei 6 V, 70 g, 500–2500 µs = 180° |
| Servo-Steuerung | Pimoroni Servo2040 (RP2040) | Firmware aus H-0996-Firmware |
| Gehirn | Jetson Orin Nano Super | spricht per UART mit der Servo2040 |
| Kamera | DJI Osmo Action 5 Pro | Webcam-Modus an USB-A des Jetson |
| Fußsensor | Omron D2F-L Mikroschalter | je Fuß einer, an einer 2-mm-Stahlstange |
| Gewindeeinsätze | ruthex GE-M3X5.7 | Loch Ø 4,0, Mindestwand 1,6 mm (`cad/einsatz.py`) |
| Drucker | Bambu Lab P2S + AMS 2 | PETG, Profil `druck/profile/p_welle3.json` |

Die Stückliste steht in [`docs/stueckliste.md`](docs/stueckliste.md), den Kabelplan findest du in [`docs/kabelplan.md`](docs/kabelplan.md).

## Nachbauen

1. **Vorlage holen.** Sie liegt nicht im Repo:
   ```bash
   mkdir -p vorlage && cd vorlage
   for r in H-0996 H-0996-Hardware H-0996-Firmware H-0996-Controller H-0996-Simulation; do git clone https://github.com/ggldnl/$r.git; done
   ```
2. **Drucken.** Fertige Druckdateien liegen je Welle in `druck/`, jede mit Prüfbericht (`*.pruefung.png`). Nachdrucken
   nur aus `teile/ruthex/` und `teile/eigen/`, nie die Vorlage-STL direkt: Unsere Fassungen haben die Löcher für ruthex.
3. **Einsätze setzen** mit dem Lötkolben. Welches Loch wohin gehört, zeigt die Bauanleitung Schritt für Schritt.
4. **Zusammenbauen** nach [`docs/bauanleitung/`](docs/bauanleitung/README.md): 23 Schritte, je ein Bild und eine 3D-Ansicht.
5. **Servos kalibrieren** mit dem gedruckten Kalibrier-Set (Winkelscheibe −135…+135°), Servotester und 6 V.

Etwas unklar oder falsch? Schreib ein Issue. Fotos von deinem Nachbau sind willkommen.

## Aus der Werkstatt

<table>
<tr>
<td><img src="docs/fotos/2026-11-25/2026-11-25_014_frisch-gedruckte-schwarze-beinteile-der.jpg" alt="Frisch gedruckte Beinteile"></td>
<td><img src="docs/fotos/2026-12-13/2026-12-13_166_servo-gxservo-qy3240mg-draufsicht-messsc.jpg" alt="Servo mit Messschieber vermessen"></td>
<td><img src="docs/fotos/2026-11-28/2026-11-28_034_jetson-orin-nano-dev-kit-von-oben-schrae.jpg" alt="Jetson Orin Nano"></td>
</tr>
<tr>
<td><img src="docs/fotos/2026-12-13/2026-12-13_119_servo-labor-13-12-2026-gesamtaufbau-von.jpg" alt="Servo-Labor mit Servotester und Oszilloskop"></td>
<td><img src="docs/fotos/2026-12-13/2026-12-13_131_servo-gxservo-qy3240mg-im-labor-aufbau-1.jpg" alt="Servotester am Servo"></td>
<td><img src="docs/fotos/2026-12-14/2026-12-14_230_testfuss-a-rahmen-nah-klumpen-und-faeden.jpg" alt="Fehldruck: Fäden im Rahmen des Testfußes"></td>
</tr>
</table>
<sub>Beinteile, Servo vermessen, Jetson, Servo-Labor, Servotester, und ein Fehldruck: Die Brücke im Fußrahmen hing
durch. Lösung im <a href="docs/tagebuch/README.md">Tagebuch</a>. Alle 96 Fotos mit Beschreibung in <a href="docs/fotos/README.md">docs/fotos</a>.</sub>

## Werkzeuge, die du auch für andere Drucke brauchen kannst

- **Druckprüfung** `werkzeug/drucker/druck_pruefen.py`: findet Flächen in der Luft, zu weite Brücken und kippelige
  Teile, bevor ein Gramm Filament fließt. Entstanden nach einem gescheiterten Druck (Welle 2, Spaghetti bei 74 %).
- **CAD als Code** in `cad/` (build123d): Fuß, Rumpf, Lehren. Maße ändern, Skript laufen lassen, neue STL.
- **3D-Zwilling** in `werkzeug/blender/`: Blender-Modell aus CAD und URDF, bewegt mit der echten Firmware
  ([`docs/3d_zwilling.md`](docs/3d_zwilling.md)).
- **ruthex-Umbau** `cad/vorlage_ruthex.py`: bohrt die Einsatzlöcher fremder STEP-Teile auf Ø 4,0 um und misst die Restwand.

## Ordner

| Ordner | Inhalt |
|---|---|
| `cad/` | Teile per Code (build123d): Fuß, Rumpf und Deck, Lehren, Versteifung, Einsätze |
| `druck/` | Druckdateien je Welle mit Prüfbericht und Kamerabildern, Profile in `druck/profile/` |
| `teile/` | Vorlage-Teile H-0996 (STL/STEP mit Lizenz), eigene Teile, ruthex-Fassungen |
| `docs/` | Bauanleitung, Tagebuch, Fotos, Stand, Pläne, Messungen, Logo (`docs/marke/`) |
| `sim/` | Simulation, erzeugte Dateien siehe [`sim/LIESMICH.md`](sim/LIESMICH.md) |
| `werkzeug/` | Druckprüfung, Drucker-Anbindung, Bauanleitung, Blender-Zwilling, Foto-Export |
| `lernbuch/`, `bilder/`, `bewegungen/` | Lernseiten, Renders, Bewegungen für Videos |

**Umgebungen:** CAD mit `uv venv .cad` und `build123d`, `paho-mqtt`. Simulation in der micromamba-Umgebung `hexapod-sim`.
Der Drucker wird im LAN angesprochen: IP in `BAMBU_IP` oder `~/.config/ultra-spinne/bambu_ip`, Zugangscode in
`~/.config/ultra-spinne/bambu_code` (beides nie ins Repo).

## Grundlage und Lizenz

Mechanik, Firmware und Simulation stammen von **H-0996** von ggldnl (https://github.com/ggldnl/H-0996).
Die Hardware steht unter **CERN-OHL-W-2.0**, die Software unter **GPL-3.0**. Unsere geänderten Teile und die Bauanleitung
stehen unter derselben Hardware-Lizenz, die eigenen Werkzeug-Skripte unter MIT, Fotos, Bautagebuch und Logo unter CC BY-SA 4.0. Details stehen in
[`docs/bauanleitung/LIZENZ.md`](docs/bauanleitung/LIZENZ.md), die Herkunft der übernommenen Teile in
[`teile/vorlage-h0996/QUELLE.md`](teile/vorlage-h0996/QUELLE.md).

Gearbeitet wird nur mit Kleinspannung, nie an 230 V.
