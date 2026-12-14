# Stückliste Ultra-Spinne (lebend)

Stand 28.11.2026. Jede Änderung hier und in `docs/stand.md`, dann Commit.
Status: ✅ gedruckt und passt · 🟡 gedruckt, Passung offen · 🔁 gedruckt, wird ersetzt · ⬜ offen · 🆕 neu zu entwerfen
Gramm = Volumen × 1,27 g/cm³ (PETG, voll). Mit Füllung wiegt das Teil real etwa 50–70 % davon.

## Gedruckte Teile: Vorlage H-0996 (`vorlage/H-0996-Hardware/CAD/stl/parts/`)

| Teil | Stück | Maß (mm) | ≈ g voll je Stück | Status | Was noch zu tun ist |
|---|---|---|---|---|---|
| femur | 6 | 113 × 29 × 14 | 25 | 🟡 gedruckt 25.11. | Passung mit Servo und Halter prüfen (Welle 2) |
| tibia | 6 | 138 × 20 × 42 | 26 | 🟡 gedruckt 25.11. | wie Femur |
| base (Grundplatte) | 1 | 177 × 207 × 14 | 84 | ⬜ | 6 Hüft-Servofenster gegen QY3240MG prüfen (Servo 40 × 20, MG996R 40,7 × 19,7) |
| top_stiffeners (obere Versteifung) | 1 | 111 × 132 × 10 | 18 | ⬜ | Träger der 4 Deck-Hülsen. Lochlage aus URDF übernommen, am Druck prüfen |
| bottom_stiffeners (untere Versteifung) | 1 | 111 × 161 × 12 | 49 | ⬜ | laut Erbauer Pflicht (gegen Durchbiegen) |
| bracket_A (Servohalter) | 18 | 52 × 20 × 42 | 15 | ⬜ | **für MG996R (42 hoch), unser Servo 40,7** → erst 1 Satz A+B als Passtest |
| bracket_B (Gegenstück) | 18 | 6 × 20 × 42 | 5 | ⬜ | wie A |
| servo_mod (Lagerdeckel unten) | 12 | 40 × 19,5 × 9 | 3 | 🆕 | Deckel des QY3240MG anders (Foto 25.11.: 4 Schrauben) → neu zeichnen nach Messung, je 1 Lager F686ZZ |
| battery_mount | 1 | 81 × 132 × 12 | 27 | ✖ ersetzt | eigener Akkuplatz nach Stromkonzept (B2) |
| electronics_mount | 1 | 81 × 132 × 4,5 | 21 | ✖ ersetzt | durch Deck V2 und Bauchplatte |

## Gedruckte Teile: eigene (`cad/`)

| Teil | Stück | Status | Was noch zu tun ist |
|---|---|---|---|
| Fuß V3 Passtest (3 Varianten) | 1 Satz | ✅ getestet 28.11. | **Variante 4,4 gewählt** |
| Fuß A Kralle (Halter links/rechts + Rahmen, `cad/fuss_design.py`) | 6 | 🟡 Passtest 1 Stück in Welle 2 (28.11.) | nach Passtest Serie; je Fuß 3 Filamentstifte 1,75 + Stange 15,9 mm |
| Kabelrohr-Clip Tibia (`cad/kabel.py`) | 12 | 🟡 Passtest 2 Stück in Welle 2 | |
| Kabelrohr-Clip Femur | 12 | 🟡 Passtest 2 Stück in Welle 2 | Servokabel-Maß prüfen |
| Bein-Steckleiste L1…L6 | 6 | 🟡 Passtest L1 in Welle 2 | Platz am Rumpf in Deck V2 |
| Hülsen Ø 6,4 | 4 | ✅ gedruckt 25.11. | |
| Deck V1 | 1 | 🔁 | Jetson-Löcher falsch → Deck V2 |
| Kinn V1 (GoPro-Finger) | 1 | 🔁 | Bohrung zu nah an der Kante, ersetzt durch Schwenkkopf |
| Jetson-Lehre (`cad/jetson_lehre.py`) | 1 | ✅ Löcher passen (28.11.) | Platinenüberstand je Seite noch ablesen |
| Deck V2 | 1 | 🆕 | Jetson-Löcher, Antennen, Kabelkanäle, Akku, Schwenkservo |
| Schwenk-Neige-Kopf (Gabel, Drehteller, Haube mit 4 Augen) | 1 Satz | 🆕 | ersetzt Kinn + Kopfhaube; vorher Gelenk-Passtest (Welle 1) |
| Vorderkörper | 1 | ⬜ | **weiten**: echter Jetson (90,8 × 103) berührt ihn; neu slicen nach Kopf-Änderung |
| Hinterleib + Bauchplatte | 1 + 1 | ⬜ | neu slicen nach Akku-/Kabelplan |

## Kaufteile und Elektronik

| Teil | Bedarf | Vorhanden (Inventur) | Fehlt |
|---|---|---|---|
| Servo GXservo QY3240MG HV | 18 | ≥ 18 | – |
| Kopf-Servos (Schwenken, Neigen) | 2 | SG90 im Elegoo-Kasten (Anzahl?) | Empfehlung 2 × MG90S (Metallgetriebe) |
| Kugellager F686ZZ (innen 6, außen 13, breit 5, mit Bund) – zweites Lager je Kniegelenk gegenüber der Servowelle, schont die Servos | 12 (+2 Reserve) | – | **ja**, 10er-/20er-Pack ≈ 10 € |
| M3-Gewindeeinsätze | ≈ 92 + Rumpf | ruthex ≈ 100 + Set 80 | voraussichtlich nein |
| M3-Schrauben | ≈ 92 + Rumpf | 460er-Set (6–25 mm) | nein |
| M2,5-Schrauben + Muttern (Jetson) | 4 | ? | prüfen |
| Servo2040 | 1 | 1 | – |
| Jetson Orin Nano + Osmo | je 1 | je 1 | – |
| Akku, Wandler, Schalter, Sicherungen, XT60, Litze | nach Konzept B2 | ? (Fotos fehlen) | nach Strommessung |
| Servo-Verlängerungen (hintere Beine) | ≈ 6 | ? | prüfen |
| WLAN-Antennen extern (U.FL → SMA) | 2 | – | optional |
| Magnete 6 × 3 | ≥ 12 | ? | prüfen |
| COB-Streifen WS2812, LEDs für Augen | | ? | Bestellliste `docs/stand.md` |

## Druckwellen (nur nach Nelsons Ja, Material vorher bestätigen)
1. **Welle 1 – Lehren** (< 1 h, < 15 g): Jetson-Lochlehre, 1 × servo_mod, 1 Satz bracket A+B, Kopf-Gelenk-Passtest.
2. **Welle 2 – Tragwerk**: base, Versteifungen, 18 + 18 Halter, 12 servo_mod, 6 Füße. Danach steht die Spinne auf dem Tisch.
3. **Welle 3 – Rumpf und Kopf**: Deck V2, Schwenkkopf, Vorderkörper, Hinterleib, Bauchplatte.
