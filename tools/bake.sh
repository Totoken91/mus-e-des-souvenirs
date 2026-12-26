#!/bin/bash
# recuit un ou plusieurs mondes : bash tools/bake.sh tokyo palais   (rotonde nuages palais patio bambou tokyo metro ocean glace orbite maison cinema)
cd "$(dirname "$0")/.."
for w in "$@"; do timeout 3000 "${PYTHON:-venv/bin/python}" bl/worlds.py $w > /tmp/$w.log 2>&1; echo "$w $(grep -E 'Error|OK lmax' /tmp/$w.log | tail -2)"; done
