# 3D-Zwilling der Ultra-Spinne (Blender) – Anleitung

Seit 12.12.2026. Zweck: Die Spinne als animierbares 3D-Modell für die Shorts-Reihe „Ultra-Spinne – Tag N“.
Grundsatz: **Der CAD-Code und das URDF sind die einzige Wahrheit.** Die `.blend` wird nie von Hand gepflegt, sondern
nach jeder Änderung neu gebaut. Bewegungen liegen als Gelenkwinkel (JSON) in `bewegungen/` und laufen deshalb auch
nach Teileänderungen unverändert weiter.

## Ein Befehl nach jeder CAD-Änderung

```bash
werkzeug/blender/aktualisieren.sh            # Teile → .blend → Rig-Prüfung → Bewegungsprüfung → Kopie aufs NAS
werkzeug/blender/aktualisieren.sh --ohne-bewegungen
```

Ergebnis: `modell/ultra_spinne.blend` (gitignored) plus Kopie auf dem NAS
(`03 Projekte/Werkstatt/Ultra-Spinne/3D/`). Die Datei trägt `stand` = Git-Commit + Datum von `docs/stand.md`.

## Bausteine (`werkzeug/blender/`)

| Datei | Was | Läuft in |
|---|---|---|
| `kinematik.py` | URDF lesen, Vorwärtskinematik (numpy) | überall |
| `teile_exportieren.py` | alle Teile als STL + `teile.json` (Link, Lage, Rolle, Baustatus) + `kinematik.json` | `.cad` |
| `spinne_blender.py` | Armatur, Teile starr an Knochen, Materialien, Explosion, Lichter | Blender |
| `materialien.py` | PETG mit Schichtlinien, Servo, Riss-COB, Augen, Geist | Blender |
| `steuer.py` | `setze_pose`, `bewegung_anwenden`, `setze_baustand`, `setze_look` | Blender |
| `pruefen_rig.py` | Teilezahl, Netzgröße = STL, Lage jedes Teils = URDF (5 Posen) | Blender |
| `pruefen_bewegung.py` | Boden, Rumpf × Bein, Bein × Bein, Gelenkgrenzen je Bild | Blender |
| `vorschau.py` | Einzelbilder (Look, Baustand, Explosion, Kamera) | Blender |
| `clips_bogen.py` + `bogen_rendern.sh` | Bewegungsbogen: 9:16-Probeclips je Look | Blender (über `blender_slot.sh`) |

Dazu `werkzeug/gang_aufnehmen.py` (echte Firmware in PyBullet → Bewegung) und `werkzeug/hand_bewegungen.py`
(Charakter-Bewegungen auf dem echten Stand).

## Das Rig

- Objekt `Spinne` (Armatur). Knochen `koerper` (frei, trägt die Körperlage), je Bein `B<n>_coxa|femur|tibia`, dazu
  `kopf_schwenk` → `kopf_neigen` (Kopfgruppe: Kinn, Kopfhaube, Osmo, Linse, Augen).
- Jeder Gelenk-Knochen zeigt entlang seiner URDF-Achse. **Gedreht wird nur um die lokale Y-Achse**, der Winkel ist
  der URDF-Winkel in rad = radians(Servo-Grad der Firmware). Die anderen Achsen sind gesperrt, Grenzen aus dem URDF.
- Bein 1 = vorne rechts (Firmware `front_right`). Vorne = +y, rechts = +x, oben = +z, Meter.
- Eigenschaften an `Spinne`: `explosion` 0…1, `riss_licht`, `augen_licht`, `augen_farbe`, `stand`.
- Jedes Teil trägt `rolle`, `status` (gedruckt | gekauft | geplant), `gruppe`, `link`, `knochen`.
  Den Baustand pflegt `STATUS_*` in `teile_exportieren.py`. **Nach jedem Druck dort nachtragen**, dann zeigt der
  Geist-Modus den echten „Tag N“.

## Bewegungen (`bewegungen/*.json`)

Format: `{name, fps, knochen[], bilder:[{t, w[rad], k[x,y,z,qw,qx,qy,qz] der Grundplatte, p{augen_licht, riss_licht}}]}`.

| Bewegung | Quelle | Dauer |
|---|---|---|
| aufstehen, tripod_vor, tripod_schnell, wave_vor, ripple_vor, drehen, seitwaerts, koerper_tanz | Firmware in PyBullet | 5–14 s |
| befunde/hinsetzen | Firmware; fährt die Beine in den Rumpf → kein Clip-Material, nicht in der Prüfliste | 9 s |
| akku_leer | Firmware, ab 5,0 s ohne Servokraft (Physik) | 7,5 s |
| kopf_umsehen, bein_winken, riss_atmen, kalibrier_zucken | `hand_bewegungen.py` auf dem Firmware-Stand | 3–5 s |

**Sim mit unserem Fuß:** Tibia 99,6 → 138,9 mm (Fuß A Kralle), Winkelversatz 7,52°, `trim` Tibia −163 → −170,52
(Richtung geprüft: alle 6 Fußspitzen im Stand ±0,2 mm am Boden, 152,4–153,3 mm von der Coxa-Achse, Hüfte 79,9 mm,
Soll 80). Kontakt: die echte Sohle von Fuß A (konvexe Hülle) an jeder Tibia. PyBullet-Kontakte geben bis 1,2 mm
nach (beim Aufprall mehr) → `boden_korrektur` hebt den Körper je Bild, bis keine Sohle mehr einsinkt.
Zeitraster: Firmware 60 Hz, Physik 240 Hz, jedes 2. Tick = 30-fps-Bild (exakt).
Die Werte gelten auch für die echte Firmware (`config.yml`), sobald der Fuß gebaut ist. Vorher am echten Bein prüfen.

## Prüfregeln (vor jedem Render 0 Fehler)

`pruefen_bewegung.py`: Boden ≥ −1 mm, keine Überschneidung Rumpf × Bein und Bein × Bein. Grenzen (Coxa ±35,
Femur −90…+60, Tibia −120…0) sind Hinweise, weil die Firmware beim Aufstehen selbst Femur 90° fährt. Liegephasen
ohne Strom und fest verbundene Körperteile zählen als Hinweis. Bericht: `modell/pruefung_bewegungen.json`.

## Funde vom 12.12.2026 (für den echten Bau wichtig)

1. **Körperrahmen der alten `pose.json` ist um den Schwerpunkt der Grundplatte versetzt** (0 | 1,42 | 6,58 mm).
   `spinne_pose.py` setzt die Grundplatte an `getBasePositionAndOrientation` (Schwerpunkt) statt an den URDF-Rahmen.
   Der Rumpf-CAD ist in diesem Rahmen gezeichnet und passt zu Beinen und Versteifungen, **am Druck ändert sich nichts**.
   Aber „Grundplatte z 0…14“ stimmt dort nicht: In Wahrheit liegt sie bei z −6,58…7,42 im Rumpf-Rahmen. Der 3D-Zwilling
   wendet den Versatz an (`teile_exportieren.py`). Beleg: Im URDF liegt die untere Versteifung bündig unter der Platte
   (0,1 mm), in `pose.json` 6,5 mm darunter in der Luft.
2. **Firmware-Hinsetzen fährt die Beine in den Rumpf.** Ab t ≈ 7,2 s schwenkt die Coxa auf ≈ 90°, dabei treffen
   Hinterleib und Kinn auf Femur, Tibia und Hüftbügel (28 Treffer). Vor dem ersten echten Hinsetzen die
   Sitz-/Ablegepose der Firmware auf den Rumpf abstimmen (Coxa ±35°) oder den Rumpf vorher abnehmen.
3. **Hülsen × Hüftservos** (statisch): Die Hülsen Ø 6,4 schneiden im Modell die Ecken der vier Eck-Hüftservos
   (MG996R-Netz mit Laschen). Vor Deck V2 am echten QY3240MG nachmessen.
4. Die Firmware fährt beim Aufstehen Femur 90° (über der Rumpf-Grenze +60°). Im Modell gibt es dabei keine Kollision,
   die Grenze aus dem Bein-Sweep ist also für diese Stellung zu streng. Trotzdem beim ersten echten Aufstehen zusehen.

## Fallen

- Bei aufgezeichneten Bewegungen schaltet `bewegung_anwenden` die Grenz-Constraints ab. Ohne Servokraft überschreitet
  die Physik die URDF-Grenze kurz (Femur 92,8°). Gekappt säße der Fuß 5–9 mm im Boden.
- `aktualisieren.sh` bricht bei jedem Fehler ab (pipefail, Log `modell/aktualisieren.log`) und kopiert dann nichts.
  `bogen_rendern.sh` rendert nur Bewegungen mit 0 Fehlern im Bericht und löscht PNGs erst, wenn mp4-Bildzahl = Soll.
- `teile.json` braucht absolute Pfade (die Aufnahme läuft aus `vorlage/H-0996-Simulation`).
- Explosion nur im Stand benutzen: Die Richtungen sind in der Ruhelage berechnet.

- STL-Import (`bpy.ops.wm.stl_import`, `global_scale`) skaliert das **Objekt**, nicht das Netz. Darum
  `me.transform(obj.matrix_basis)`, sonst ist alles 1000-fach zu groß und die Kamera sitzt im Teil (Bild schwarz).
- Die Fußspitze im Tibia-Link-Rahmen ist **je Bein anders** (die Tibia-Rahmen sind verschieden gedreht). Immer über
  die Visual-Lage des jeweiligen Beins rechnen, nie die von Bein 1 übernehmen.
- Unbenutzte Materialien (Geist) fallen beim Speichern weg → `use_fake_user`.
- Freestyle-Linienstil ist bei neuen Linesets `None` → anlegen.
- Echter Look: Licht nicht zu stark, sonst wirkt schwarzes PETG beige (Haupt 22 W, Kante 30 W bei ≈ 0,9 m).
- Renders nur über `daten-ki/werkzeug/blender_slot.sh` (höchstens 2 Blender, ≥ 6 GB frei). PNG-Zwischenstand aufs NAS.
- Die Vorlagen-Beine (H-0996, CERN-OHL-W) sind im Modell. In jede Videobeschreibung: Vorlage H-0996 von ggldnl.
