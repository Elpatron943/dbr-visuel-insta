#!/usr/bin/env bash
# Refait le kit d'effets sonores des réels avec earshot (github.com/Leonxlnx/earshot, MIT, commit 7a7f7c5).
# Les WAV sont versionnés : les outils de réels n'ont pas besoin d'earshot pour tourner.
set -euo pipefail
cd "$(dirname "$0")"
VENV="${EARSHOT_VENV:-/tmp/venv-earshot}"
if [ ! -x "$VENV/bin/earshot" ]; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q "earshot @ git+https://github.com/Leonxlnx/earshot@7a7f7c5"
fi
rm -rf kit
"$VENV/bin/earshot" make --spec kit.json -o kit
