<p align="center"><img src="docs/marke/banner.png" alt="Ultra-Spinne: a six-legged walking robot you can build yourself" width="100%"></p>

<p align="center">
<a href="README.md">Deutsch</a> ·
<a href="docs/bauanleitung/README.md">Build guide</a> ·
<a href="docs/tagebuch/README.md">Build log</a> ·
<a href="docs/fotos/README.md">Photos</a> ·
<a href="docs/stand.md">Dimensions and decisions</a>
</p>

A hexapod with 18 servos and a Jetson Orin Nano as its brain, printed in PETG. The mechanics are based on
[H-0996](https://github.com/ggldnl/H-0996) by ggldnl, reworked for 40 kg servos, heat-set inserts and a foot with a
ground-contact switch. Every file, every measurement and every failed print lives in this repo.

The project is documented in German. This page is the English overview; the linked documents (build guide, log,
measurements) are German, with drawings and photos that work without words.

**Status: it does not walk yet.** Parts are being printed, servo calibration is next. You can already watch the gait in
the 3D twin, which is driven by the real firmware.

<table>
<tr>
<td width="38%"><img src="docs/marke/laufen.gif" alt="3D twin in the firmware's tripod gait"></td>
<td><img src="docs/bauanleitung/bilder/schritte/E1.jpg" alt="Assembled spider in CAD"><br>
<sub>Left: the 3D twin in tripod gait, joint angles from the firmware running in PyBullet. Above: the target state from
the build guide (orange = body shell).</sub></td>
</tr>
</table>

## Build progress

| Part | Status |
|---|---|
| Femur, tibia (6 legs) | printed, inserts set |
| Lower and upper stiffeners | printed |
| Jetson deck V2 (hole pattern 86 × 58) | printed |
| Hole-pattern gauges, calibration set | printed, servo tab spacing 48.0 mm confirmed |
| Base plate with ruthex holes | printing |
| Foot A "Claw" with ground switch | test foot no. 2 (switch on printed pins) |
| Servo brackets A/B | yoke test before the series |
| Servo calibration, firmware on Servo2040 | open |
| Head with Osmo camera, body shell | designed; chin V1 printed, to be replaced by a pan-tilt head |

## Hardware

| Part | Model | Note |
|---|---|---|
| Servos | 18× GXservo QY3240MG | 36 kg·cm at 6 V, 70 g, 500–2500 µs = 180° |
| Servo controller | Pimoroni Servo2040 (RP2040) | firmware from H-0996-Firmware |
| Brain | Jetson Orin Nano Super | talks to the Servo2040 over UART |
| Camera | DJI Osmo Action 5 Pro | webcam mode on the Jetson's USB-A |
| Foot sensor | Omron D2F-L micro switch | one per foot, on a 2 mm steel rod |
| Heat-set inserts | ruthex GE-M3X5.7 | hole Ø 4.0, minimum wall 1.6 mm (`cad/einsatz.py`) |
| Printer | Bambu Lab P2S + AMS 2 | PETG, profile `druck/profile/p_welle3.json` |

Parts list: [`docs/stueckliste.md`](docs/stueckliste.md), wiring: [`docs/kabelplan.md`](docs/kabelplan.md).

## Build it

1. **Get the template.** It is not part of this repo:
   ```bash
   mkdir -p vorlage && cd vorlage
   for r in H-0996 H-0996-Hardware H-0996-Firmware H-0996-Controller H-0996-Simulation; do git clone https://github.com/ggldnl/$r.git; done
   ```
2. **Print.** Sliced files live per batch in `druck/`, each with a check report (`*.pruefung.png`). Reprint only from
   `teile/ruthex/` and `teile/eigen/`, never the template STLs directly: our versions have the holes for ruthex inserts.
3. **Set the inserts** with a soldering iron. The build guide shows which hole gets what.
4. **Assemble** following [`docs/bauanleitung/`](docs/bauanleitung/README.md): 23 steps, each with a picture and a 3D view.
5. **Calibrate the servos** with the printed calibration set (dial −135…+135°), a servo tester and 6 V.

Something unclear or wrong? Open an issue. Photos of your build are welcome.

## From the workshop

<table>
<tr>
<td><img src="docs/fotos/2026-11-25/2026-11-25_014_frisch-gedruckte-schwarze-beinteile-der.jpg" alt="Freshly printed leg parts"></td>
<td><img src="docs/fotos/2026-12-13/2026-12-13_166_servo-gxservo-qy3240mg-draufsicht-messsc.jpg" alt="Measuring the servo with calipers"></td>
<td><img src="docs/fotos/2026-11-28/2026-11-28_034_jetson-orin-nano-dev-kit-von-oben-schrae.jpg" alt="Jetson Orin Nano"></td>
</tr>
<tr>
<td><img src="docs/fotos/2026-12-13/2026-12-13_119_servo-labor-13-12-2026-gesamtaufbau-von.jpg" alt="Servo lab with servo tester and oscilloscope"></td>
<td><img src="docs/fotos/2026-12-13/2026-12-13_131_servo-gxservo-qy3240mg-im-labor-aufbau-1.jpg" alt="Servo tester on a servo"></td>
<td><img src="docs/fotos/2026-12-14/2026-12-14_230_testfuss-a-rahmen-nah-klumpen-und-faeden.jpg" alt="Failed print: strings inside the foot frame"></td>
</tr>
</table>
<sub>Leg parts, measuring the servo, Jetson, servo lab, servo tester, and a failed print: the bridge in the foot frame
sagged. The fix is in the <a href="docs/tagebuch/README.md">build log</a>. All 96 photos with descriptions: <a href="docs/fotos/README.md">docs/fotos</a>.</sub>

## Tools you can reuse for other prints

- **Print check** `werkzeug/drucker/druck_pruefen.py`: finds surfaces in mid-air, bridges that are too long and parts
  that tip over, before any filament flows. Written after a failed batch (wave 2, spaghetti at 74 %).
- **CAD as code** in `cad/` (build123d): foot, body, gauges. Change a dimension, run the script, get a new STL.
- **3D twin** in `werkzeug/blender/`: Blender model built from CAD and URDF, moved by the real firmware
  ([`docs/3d_zwilling.md`](docs/3d_zwilling.md)).
- **ruthex conversion** `cad/vorlage_ruthex.py`: re-drills the insert holes of third-party STEP parts to Ø 4.0 and
  measures the remaining wall.

## Folders

| Folder | Contents |
|---|---|
| `cad/` | parts as code (build123d): foot, body and deck, gauges, stiffeners, inserts |
| `druck/` | print files per batch with check report and camera shots, profiles in `druck/profile/` |
| `teile/` | H-0996 template parts (STL/STEP with licence), own parts, ruthex versions |
| `docs/` | build guide, log, photos, status, plans, measurements, logo (`docs/marke/`) |
| `sim/` | simulation; generated files see [`sim/LIESMICH.md`](sim/LIESMICH.md) |
| `werkzeug/` | print check, printer link, build guide generator, Blender twin, photo export |
| `lernbuch/`, `bilder/`, `bewegungen/` | learning pages, renders, motions for videos |

**Environments:** CAD with `uv venv .cad` plus `build123d`, `paho-mqtt`. Simulation in the micromamba env
`hexapod-sim`. The printer is reached over LAN: IP in `BAMBU_IP` or `~/.config/ultra-spinne/bambu_ip`, access code in
`~/.config/ultra-spinne/bambu_code` (neither goes into the repo).

## Origin and licence

Mechanics, firmware and simulation come from **H-0996** by ggldnl (https://github.com/ggldnl/H-0996). Hardware is
licensed **CERN-OHL-W-2.0**, software **GPL-3.0**. Our modified parts and the build guide use the same hardware licence;
our own tool scripts are MIT; photos, build log and logo are CC BY-SA 4.0. Details: [`docs/bauanleitung/LIZENZ.md`](docs/bauanleitung/LIZENZ.md), origin of the
template parts: [`teile/vorlage-h0996/QUELLE.md`](teile/vorlage-h0996/QUELLE.md).

Low voltage only. Nobody here works on mains.
