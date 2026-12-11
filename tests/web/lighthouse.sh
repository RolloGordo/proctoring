#!/usr/bin/env bash
# Lighthouse sobre las páginas públicas de producción, en escritorio y móvil.
#
#   bash tests/web/lighthouse.sh <carpeta de salida> [https://proctoring-upao.me]
#
# Solo lee: no inicia sesión ni entra al examen. Deja un JSON por página y dispositivo
# (lh-<página>-<desktop|mobile>.json); tests/evidencias/importar_bateria_completa.py arma
# docs/evidence/LIGHTHOUSE a partir de ellos. Versión fija para que la corrida se pueda repetir.
set -euo pipefail
SALIDA=${1:?carpeta de salida}
WEB=${2:-https://proctoring-upao.me}
mkdir -p "$SALIDA"
for p in portada:/ login:/login registro:/registro privacidad:/privacidad; do
  nombre=${p%%:*}; ruta=${p#*:}
  for dispositivo in desktop mobile; do
    preset=(); [ "$dispositivo" = desktop ] && preset=(--preset=desktop)
    npx -y lighthouse@12.6.1 "$WEB$ruta" "${preset[@]}" --output=json \
      --output-path="$SALIDA/lh-$nombre-$dispositivo.json" \
      --chrome-flags="--headless=new --no-sandbox" --quiet
    echo "$nombre $dispositivo listo"
  done
done
