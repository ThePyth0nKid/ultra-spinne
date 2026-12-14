#!/bin/sh
# Bauanleitung neu erzeugen: Schrauben aus dem CAD → Bilder + 3D je Schritt (Blender) → README.
# Aufruf aus dem Repo-Wurzelordner:  sh werkzeug/bauanleitung/bauen.sh [probe] [nur=B2,C3] [ohne-blender]
set -e
cd "$(dirname "$0")/../.."
PY=./.cad/bin/python
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
ZIEL=docs/bauanleitung

"$PY" werkzeug/bauanleitung/schrauben.py "$ZIEL/schrauben.json"
"$PY" werkzeug/bauanleitung/deck_kette.py        # Deck-Schrauben (M3 bis in die Grundplatte) anhängen
case " $* " in
  *" ohne-blender "*) echo "Blender übersprungen" ;;
  *)
    # Speicherregel Mac: höchstens 2 Blender, ≥ 6 GB frei
    if [ "$(pgrep -x Blender | wc -l)" -ge 2 ]; then echo "Schon 2 Blender offen – abgebrochen" >&2; exit 1; fi
    ARGS=$(for a in "$@"; do [ "$a" != ohne-blender ] && printf '%s ' "$a"; done)
    # shellcheck disable=SC2086
    "$BLENDER" -b modell/ultra_spinne.blend --python-exit-code 1 \
      -P werkzeug/blender/bauanleitung_render.py -- "$ZIEL" $ARGS
    ;;
esac
"$PY" werkzeug/bauanleitung/seiten.py "$ZIEL"
# 3D-Dateien klein halten (Ziel ≤ 4 MB je Schritt)
for f in "$ZIEL"/3d/*.glb; do
  [ -e "$f" ] || continue
  if [ "$(wc -c < "$f")" -gt 4194304 ]; then echo "WARNUNG: $f größer als 4 MB" >&2; fi
done
echo "fertig: $ZIEL/README.md"
