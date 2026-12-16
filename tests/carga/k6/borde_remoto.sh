#!/usr/bin/env bash
# El borde de producción con k6, corrido desde el VPS (k6 en Docker, 1 CPU propia).
#
#   bash tests/carga/k6/borde_remoto.sh <carpeta de salida>
#
# Solo lee producción (ver borde.js). Deja k6-borde.json (lo que genera k6) y k6-consola.txt.
set -euo pipefail
SALIDA=${1:?carpeta de salida}
# La IP no se escribe en el repo: sale del DNS del dominio.
VPS=${PROCTORING_VPS:-ubuntu@$(python -c "import socket; print(socket.gethostbyname('proctoring-upao.me'))")}
LLAVE=${PROCTORING_VPS_KEY:-$HOME/.ssh/contabo_proctoring}
AQUI=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$SALIDA"
TMP=/tmp/k6-borde-$$
ssh -o BatchMode=yes -i "$LLAVE" "$VPS" "mkdir -p $TMP/k6 $TMP/salida && chmod 777 $TMP/salida"
scp -q -i "$LLAVE" "$AQUI/borde.js" "$VPS:$TMP/k6/"
set +e
ssh -o BatchMode=yes -i "$LLAVE" "$VPS" "cd $TMP && docker run --rm --network host --cpuset-cpus 5 -u \$(id -u) \
  -e WEB=https://proctoring-upao.me -e API=https://api.proctoring-upao.me \
  -v \$PWD/k6:/k6:ro -v \$PWD/salida:/salida grafana/k6:0.57.0 run --quiet /k6/borde.js > salida/k6-consola.txt 2>&1"
CODIGO=$?
set -e
scp -q -i "$LLAVE" "$VPS:$TMP/salida/k6-borde.json" "$VPS:$TMP/salida/k6-consola.txt" "$SALIDA/"
ssh -o BatchMode=yes -i "$LLAVE" "$VPS" "rm -rf $TMP"
# 99 = k6 terminó y algún umbral no se cumplió: es un resultado, no una corrida fallida.
if [ "$CODIGO" -eq 99 ]; then exit 0; fi
exit "$CODIGO"
