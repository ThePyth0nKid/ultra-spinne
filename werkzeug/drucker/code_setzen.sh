#!/bin/zsh
# Speichert den LAN-Zugangscode des Bambu-Druckers, ohne ihn anzuzeigen.
# Aufruf in einem EIGENEN Terminal-Fenster:  zsh ~/projects/experiments/ultra-spinne/werkzeug/drucker/code_setzen.sh
set -e
ziel="$HOME/.config/ultra-spinne"; mkdir -p "$ziel"; chmod 700 "$ziel"
print -n "Zugangscode vom Druckerdisplay eingeben (Eingabe bleibt unsichtbar): "
read -rs code; print
code="${code//[[:space:]]/}"
if [[ ! "$code" =~ ^[A-Za-z0-9]{6,16}$ ]]; then print "Das sieht nicht wie ein Zugangscode aus (6-16 Zeichen, nur Buchstaben/Ziffern). Nichts gespeichert."; exit 1; fi
umask 077
print -r -- "$code" > "$ziel/bambu_code"
chmod 600 "$ziel/bambu_code"
print "Gespeichert in $ziel/bambu_code (${#code} Zeichen). Der Code wurde nicht angezeigt."
