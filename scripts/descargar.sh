#!/usr/bin/env bash
# Descarga CSV completos de datos.gov.co (API SODA, paginada) y sus metadatos.
# Uso: bash scripts/descargar.sh datos fpe5-yrmw bz43-8ahq ...
set -u
base="$1"; shift
mkdir -p "$base/csv" "$base/metadatos"
PAGE=100000
for id in "$@"; do
  curl -s --max-time 120 "https://www.datos.gov.co/api/views/$id.json" -o "$base/metadatos/$id.json"
  out="$base/csv/$id.csv"; rm -f "$out"
  off=0
  while :; do
    tmp="$base/csv/.$id.part"
    for intento in 1 2 3; do
      curl -s -f --max-time 600 -G "https://www.datos.gov.co/resource/$id.csv" \
        --data-urlencode '$order=:id' --data-urlencode "\$limit=$PAGE" --data-urlencode "\$offset=$off" -o "$tmp" && break
      echo "  $id offset $off intento $intento fallo"; sleep 5
    done
    n=$(($(wc -l < "$tmp") - 1))
    if [ $off -eq 0 ]; then cat "$tmp" > "$out"; else tail -n +2 "$tmp" >> "$out"; fi
    rm -f "$tmp"
    off=$((off + PAGE))
    [ "$n" -lt "$PAGE" ] && break
  done
  echo "$id OK $(($(wc -l < "$out") - 1)) filas $(du -h "$out" | cut -f1)"
done
