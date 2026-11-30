#!/usr/bin/env bash
# Descarga los límites departamentales del DANE (MGN 2020), simplificados en el servidor.
# El servicio falla a veces con consultas grandes, así que se pide un departamento a la vez, con reintentos.
# Uso: bash scripts/descargar_mapa.sh datos/geo
set -u
dir="$1"; mkdir -p "$dir"
Q="https://portalgis.dane.gov.co/mparcgis/rest/services/MGN2020/Serv_CapaDepartamentos_2020/MapServer/0/query"
for c in 05 08 11 13 15 17 18 19 20 23 25 27 41 44 47 50 52 54 63 66 68 70 73 76 81 85 86 88 91 94 95 97 99; do
  for off in 0.008 0.009 0.007 0.01 0.006; do
    curl -s --max-time 120 -G "$Q" --data-urlencode "where=DPTO_CCDGO='$c'" --data-urlencode "outFields=DPTO_CCDGO,DPTO_CNMBR" \
      --data-urlencode "outSR=4326" --data-urlencode "maxAllowableOffset=$off" --data-urlencode "geometryPrecision=3" \
      --data-urlencode "f=geojson" -o "$dir/d$c.geojson"
    grep -q '"features":\[{' "$dir/d$c.geojson" && break
    sleep 3
  done
  grep -q '"features":\[{' "$dir/d$c.geojson" && echo "$c ok" || echo "$c FALLO"
done
