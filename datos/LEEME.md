# Delitos sexuales y acoso sexual en Colombia: datos de datos.gov.co

Descargado el 30 de noviembre de 2026 con la API SODA de datos.gov.co.

## Conjuntos de datos descargados (`csv/` y `metadatos/`)

| Dataset | Entidad | Filas | Última actualización | Enlace |
|---|---|---:|---|---|
| Reporte Delitos sexuales Policía Nacional (2010 – jul. 2026) | DIJIN – Policía Nacional | 405.193 | 2026-09-01 | https://www.datos.gov.co/d/fpe5-yrmw |
| DELITOS SEXUALES (Título IV, Ley 599/2000; mide víctimas) | MinDefensa | 454.111 | 2026-11-17 | https://www.datos.gov.co/d/bz43-8ahq |
| Exámenes médico legales por presunto delito sexual 2015–2024 | Medicina Legal (INMLCF) | 233.352 | 2025-09-19 | https://www.datos.gov.co/d/hyqu-diue |
| Lesiones no fatales, información preliminar ene. 2025 – sep. 2026 – **solo exámenes por presunto delito sexual** | Medicina Legal (INMLCF) | 35.270 | 2026-11-24 | https://www.datos.gov.co/d/79dd-d24f |
| Víctimas Fiscalía V3 – **solo el Título IV** (delitos sexuales) | Fiscalía General de la Nación | 422.441 | 2026-11-06 | https://www.datos.gov.co/d/hr73-zqjf |
| Capturas por delitos sexuales contra niños, niñas y adolescentes | DIPON – Policía Nacional | 2.221 | 2026-07-07 | https://www.datos.gov.co/d/6u2i-cstb |
| SIEVCAC – Víctimas de violencia sexual en el conflicto armado | Centro Nacional de Memoria Histórica | 17.882 | 2026-11-19 | https://www.datos.gov.co/d/gtg9-672t |
| SIEVCAC – Casos de violencia sexual en el conflicto armado | Centro Nacional de Memoria Histórica | 16.842 | 2026-11-19 | https://www.datos.gov.co/d/k9qg-2svz |

Cada CSV es el dataset completo, salvo el de Fiscalía. El conjunto completo de Fiscalía es de varios millones de filas e incluye todos los delitos. Por eso solo se descargó el filtro `titulo_delito = "Delitos Contra La Libertad, Integridad Y Formacion Sexuales"` con 19 columnas. El número de filas coincide con el conteo de la API.
En `metadatos/` está el JSON de cada dataset con la descripción, las columnas, la licencia y la entidad.

## Resúmenes por región (`resumenes/`)

Los departamentos se unificaron con el código DANE (por ejemplo, "VALLE" y "Valle Del Cauca" quedan como "Valle del Cauca").

- `comparativo_departamentos_todas_fuentes.csv`: total del periodo por departamento en cada fuente.
- `*_depto_anio.csv`: tablas de departamento × año para cada fuente.
- `policia_acoso_sexual_210A_depto_anio.csv` y `fiscalia_acoso_sexual_210A_depto_anio.csv`: **acoso sexual (Art. 210A)**.
- `policia_detalle_depto_anio_delito.csv` y `fiscalia_detalle_depto_anio_delito.csv`: desglose por artículo del Código Penal.
- `policia_depto_anio_genero.csv`, `mindefensa_depto_anio_sexo.csv` y `medicina_legal_depto_anio_sexo_edad.csv`: desglose por sexo y edad.

También se descargó la población de 5 a 16 años por departamento del Ministerio de Educación (https://www.datos.gov.co/d/ji8i-4anb), para calcular tasas aproximadas.

## Advertencias para interpretar

- **Policía y MinDefensa son los mismos registros.** Sus totales anuales coinciden entre 2010 y 2025; no deben tratarse como fuentes independientes.
- **Edad de las víctimas.** La Policía clasifica como menores de edad a cerca del 30 % de las víctimas, mientras que Fiscalía y Medicina Legal reportan alrededor del 80 %.
- **Capturas.** El dataset de capturas solo cubre enero a junio de 2026.

- Las fuentes **no son sumables**, porque miden cosas distintas. Policía y MinDefensa cuentan víctimas de denuncias. Fiscalía cuenta víctimas vinculadas a noticias criminales, y una persona puede aparecer varias veces. Medicina Legal cuenta exámenes practicados. CNMH registra solo hechos del conflicto armado.
- 2026 es un año parcial: Policía llega a julio y MinDefensa a octubre.
- Medicina Legal tiene cifras definitivas para 2015–2024. Para 2025 y hasta septiembre de 2026 se usa la información preliminar (79dd-d24f), que suele aumentar cuando el Instituto la consolida.
- Son conteos absolutos, no tasas. Para comparar regiones hay que dividir por la población (proyecciones del DANE).
- Las cifras de Policía y MinDefensa están "sujetas a variación" según las propias entidades.

## Reproducir

```
bash scripts/descargar.sh datos fpe5-yrmw bz43-8ahq hyqu-diue 6u2i-cstb k9qg-2svz gtg9-672t ji8i-4anb
bash scripts/descargar_fiscalia.sh datos
bash scripts/descargar_medlegal_preliminar.sh datos
python -I scripts/resumir.py datos
```
