#!/usr/bin/env bash
# Descarga de la Fiscalía (hr73-zqjf) solo las víctimas del Título IV del Código Penal
# (delitos sexuales). El dataset completo tiene millones de filas, así que se filtra en el servidor.
# Uso: bash scripts/descargar_fiscalia.sh datos
set -u
base="$1"
mkdir -p "$base/csv" "$base/metadatos"
id=hr73-zqjf
out="$base/csv/${id}_fiscalia_delitos_sexuales.csv"
curl -s --max-time 120 "https://www.datos.gov.co/api/views/$id.json" -o "$base/metadatos/$id.json"
curl -s -f --max-time 1800 -G "https://www.datos.gov.co/resource/$id.csv" \
  --data-urlencode "titulo_delito=Delitos Contra La Libertad, Integridad Y Formacion Sexuales" \
  --data-urlencode '$select=id_victima_anonimizado,proceso_anonimizado,delito,capitulo_delito,grado_delito,estado,etapa,tipo_noticia,seccional,departamento_hecho_origen,municipio_hecho_origen,cod_dane_hecho_origen,a_o_hecho_origen,mes_hecho_origen,sexo,grupo_etario,victima_nna,etnia,discapacidad' \
  --data-urlencode '$limit=10000000' -o "$out"
echo "$id OK $(($(wc -l < "$out") - 1)) filas $(du -h "$out" | cut -f1)"
