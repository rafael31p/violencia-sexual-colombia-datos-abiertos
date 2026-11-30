#!/usr/bin/env bash
# Descarga de Medicina Legal los exámenes por presunto delito sexual de la información
# preliminar 2025–2026 (dataset 79dd-d24f, lesiones no fatales), filtrados en el servidor.
# Uso: bash scripts/descargar_medlegal_preliminar.sh datos
set -u
base="$1"
mkdir -p "$base/csv" "$base/metadatos"
id=79dd-d24f
out="$base/csv/${id}_medlegal_preliminar_delito_sexual.csv"
curl -s --max-time 120 "https://www.datos.gov.co/api/views/$id.json" -o "$base/metadatos/$id.json"
curl -s -f --max-time 900 -G "https://www.datos.gov.co/resource/$id.csv" \
  --data-urlencode "\$where=starts_with(contexto_de_violencia, '2 Ex')" \
  --data-urlencode '$limit=1000000' -o "$out"
echo "$id OK $(($(wc -l < "$out") - 1)) filas $(du -h "$out" | cut -f1)"
