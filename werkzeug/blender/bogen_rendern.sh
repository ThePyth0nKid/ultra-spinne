#!/bin/bash
# Rendert den Bewegungsbogen: je Clip PNG-Folge (NAS) → mp4 in modell/bogen/ + Kopie aufs NAS, dann PNGs löschen.
# Aufruf: werkzeug/blender/bogen_rendern.sh [stufe=hoch] [arbeit-ordner]
# Blender startet nur über daten-ki/werkzeug/blender_slot.sh (Nelsons Regel: höchstens 2 Blender, ≥ 6 GB frei; wartet sonst).
# Vorher muss modell/pruefung_bewegungen.json für jede benutzte Bewegung 0 Fehler melden (aktualisieren.sh).
# Gelöscht wird erst, wenn Blender fehlerfrei lief, alle Bilder da sind und die mp4 genau so viele Bilder hat.
set -uo pipefail
cd "$(dirname "$0")/../.."
STUFE=${1:-hoch}
NAS="${SPINNE_ABLAGE:-$(cat "$HOME/.config/ultra-spinne/ablage" 2>/dev/null || true)}"   # Ablage für .blend/Clips (z. B. NAS), leer = nur lokal
[ -z "$NAS" ] && NAS=modell/ablage
ARBEIT=${2:-$NAS/bogen_arbeit}
SLOT=$HOME/projects/lernvideos/daten-ki/werkzeug/blender_slot.sh
if [ ! -d "$(dirname "$NAS")" ]; then
  echo "STOPP: Ablage $NAS nicht erreichbar (NAS nicht eingehängt, sonst landen die Bilder auf der vollen Mac-Platte)"; exit 2
fi
mkdir -p modell/bogen "$ARBEIT" "$NAS/bogen"
LISTE="drehteller:echt tripod:echt aufstehen:echt kopf_umsehen:echt explosion:echt roentgen:echt baustand:echt winken:echt akku_leer:echt drehteller:igoultra tripod:igoultra aufstehen:igoultra kopf_umsehen:igoultra"
for e in $LISTE; do
  c=${e%%:*}; l=${e##*:}; ziel="modell/bogen/${c}_${l}.mp4"
  [ -s "$ziel" ] && { echo "da: $ziel"; continue; }
  bew=$(python3 -c "import re,sys;s=open('werkzeug/blender/clips_bogen.py').read();print(re.search(r'\"$c\": dict\(bew=\"(\w+)\"',s).group(1))")
  fehler=$(python3 -c "import json;print(json.load(open('modell/pruefung_bewegungen.json')).get('$bew',{}).get('fehler','fehlt'))")
  if [ "$fehler" != "0" ]; then echo "ÜBERSPRUNGEN $c ($bew): Prüfung meldet $fehler"; continue; fi
  log="$ARBEIT/${c}_${l}.log"
  "$SLOT" -b modell/ultra_spinne.blend --python-exit-code 1 -P werkzeug/blender/clips_bogen.py -- "$c" "$l" "$ARBEIT" --stufe "$STUFE" > "$log" 2>&1
  rc=$?
  d="$ARBEIT/${c}_${l}"
  soll=$(grep -oE "n=[0-9]+" "$log" | tail -1 | cut -d= -f2)
  ist=$(ls "$d"/*.png 2>/dev/null | wc -l | tr -d ' ')
  if [ "$rc" -ne 0 ] || [ -z "$soll" ] || [ "$ist" != "$soll" ]; then
    echo "FEHLER $c $l: Blender $rc, Bilder $ist/${soll:-?} – PNGs bleiben liegen, Log $log"; continue
  fi
  ffmpeg -loglevel error -y -framerate 30 -i "$d/%04d.png" -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "${ziel%.mp4}.teil.mp4" || { echo "FEHLER ffmpeg $c $l"; continue; }
  im_video=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "${ziel%.mp4}.teil.mp4")
  if [ "$im_video" != "$soll" ]; then echo "FEHLER $c $l: mp4 hat $im_video/$soll Bilder"; continue; fi
  mv "${ziel%.mp4}.teil.mp4" "$ziel" && cp "$ziel" "$NAS/bogen/" && rm -rf "$d" "$log" && echo "OK $ziel ($soll Bilder)"
done
