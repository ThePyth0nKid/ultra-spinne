#!/bin/bash
# EIN Befehl nach jeder CAD-Änderung: Teile aus dem CAD-Code → Blender-Modell mit Rig → Prüfungen → Kopie aufs NAS.
# Aufruf: werkzeug/blender/aktualisieren.sh [--ohne-bewegungen]
# Bricht bei jedem Fehler ab (auch bei Bewegungsfehlern); dann wird nichts aufs NAS kopiert.
# Bewegungen neu aufnehmen (nur wenn sich Beine/Füße geändert haben):
#   cd vorlage/H-0996-Simulation && MAMBA_ROOT_PREFIX=~/micromamba PYTHONPATH=. micromamba run -n hexapod-sim \
#     python ../../werkzeug/gang_aufnehmen.py alle && cd ../.. && .cad/bin/python werkzeug/hand_bewegungen.py
set -euo pipefail
cd "$(dirname "$0")/../.."
B=/Applications/Blender.app/Contents/MacOS/Blender
NAS="${SPINNE_ABLAGE:-$(cat "$HOME/.config/ultra-spinne/ablage" 2>/dev/null || true)}"   # Ablage für .blend/Clips (z. B. NAS), leer = nur lokal
LOG=modell/aktualisieren.log
mkdir -p modell; : > "$LOG"
lauf() {  # Blender-Lauf: volle Ausgabe ins Log, Exit-Code zählt, nur die Ergebniszeilen zeigen
  if ! "$@" >> "$LOG" 2>&1; then echo "FEHLER – siehe $LOG"; grep -E "Error|Trace|PRUEFUNG|^   " "$LOG" | tail -15; exit 1; fi
  grep -E "^OK|PRUEFUNG" "$LOG" | tail -n +$((ZEILEN + 1)) || true; ZEILEN=$(grep -cE "^OK|PRUEFUNG" "$LOG" || true)
}
ZEILEN=0
echo "1/4 Teile exportieren";  .cad/bin/python werkzeug/blender/teile_exportieren.py modell
echo "2/4 Blender-Modell";      lauf $B -b --python-exit-code 1 -P werkzeug/blender/spinne_blender.py -- modell/ modell/ultra_spinne.blend
echo "3/4 Rig gegen URDF";      lauf $B -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/pruefen_rig.py -- modell/
if [ "${1:-}" != "--ohne-bewegungen" ]; then
  echo "4/4 Bewegungen (Boden, Durchdringung, Grenzen)"
  lauf $B -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/pruefen_bewegung.py -- bewegungen/*.json \
       --jedes 3 --bericht modell/pruefung_bewegungen.json
fi
if [ -z "$NAS" ]; then
  echo "Keine Ablage eingestellt (SPINNE_ABLAGE) – keine Kopie"
elif [ -d "$(dirname "$NAS")" ]; then
  mkdir -p "$NAS" && cp modell/ultra_spinne.blend "$NAS/" && echo "Kopie: $NAS/ultra_spinne.blend"
else
  echo "Ablage nicht erreichbar ($NAS) – keine Kopie (NAS im Finder anmelden)"
fi
