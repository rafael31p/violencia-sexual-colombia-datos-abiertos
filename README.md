# Violencia sexual en Colombia, 2010–2026: radiografía con datos abiertos

Estudio estadístico de las denuncias y registros de delitos sexuales y acoso sexual en Colombia. Cruza siete conjuntos de datos publicados en [datos.gov.co](https://www.datos.gov.co): Policía Nacional, Ministerio de Defensa, Medicina Legal, Fiscalía, capturas, Centro Nacional de Memoria Histórica y Ministerio de Educación.

**El informe interactivo está en [`informe/index.html`](informe/index.html).** Es un solo archivo HTML autocontenido que no necesita internet; se abre directamente en el navegador. Tiene un selector de *año de análisis* y otro de *año de comparación*: los indicadores, rankings y perfiles se recalculan para los años elegidos.

## Qué contiene el informe

| Sección | Preguntas que responde | Técnicas |
|---|---|---|
| 01 Resumen | ¿Cómo cambió el año elegido frente al de comparación? | Fichas con diferencias en % y en puntos porcentuales |
| 02 Tendencia | ¿Crece o baja la violencia sexual? ¿Coinciden las fuentes? | Series por fuente, variación interanual, índice 2015 = 100, TCAC |
| 03 Territorio | ¿Dónde se concentra? ¿En la ciudad o en el campo? ¿En qué lugar? | **Mapa de Colombia por departamento** (7 indicadores, año elegido y cambio frente al año de comparación; si un indicador no tiene datos para ese año, el informe lo dice y ofrece los que sí tienen), mapas de calor departamento × año, tasa por 100.000 menores, % rural, escenario del hecho, correlación de Pearson entre fuentes |
| 04 Armas | ¿Qué medios usan los agresores? | Mapas de calor arma × año y departamento × arma |
| 05 Víctimas | ¿Quiénes son, por sexo y edad? | Pirámide por sexo y rango de edad (0–9, 10–17, 18–24, 25–34, 35–44, 45–54, 55–64, 65+), mapa de calor rango de edad × año para mujeres y para hombres, % mujeres y % menores por fuente, grupos vulnerables |
| 06 Agresores | ¿Quiénes agreden y a quién? | Relación con la víctima, mapa de calor agresor × rango de edad de la víctima, filtrable por sexo (V de Cramér), capturas, conflicto armado |
| 07 Cuándo | ¿Qué días y horas? ¿Hay estacionalidad? | Mapa de calor día × franja horaria, índice estacional mensual |
| 08 Acoso sexual | ¿Cómo evoluciona el art. 210A? | Tendencia Policía y Fiscalía, ranking departamental, perfil de víctimas |
| 09 Justicia | ¿Cuántos casos avanzan? | Etapa procesal por año del hecho y por tipo de delito |
| 10 A vs B | Comparación completa entre los dos años | Tabla de indicadores y cambio por departamento |

## Hallazgos principales (año 2024, comparado con 2019)

- **Tendencia al alza.** Las denuncias pasaron de 21.929 en 2015 a 32.985 en 2025, una tasa de crecimiento anual compuesta de 4,2 %. La pandemia provocó una caída del 19 % en 2020.
- **Violencia de género.** El 81,7 % de las víctimas denunciadas en 2024 fueron mujeres: 4,5 por cada hombre.
- **Niñez y adolescencia.** Según Fiscalía y Medicina Legal, alrededor del 80 % de las víctimas son menores de 18 años. El grupo más afectado es el de 12 a 17 años.
- **Mujeres adultas: más casos entre las más jóvenes.** De las 4.196 mujeres de 18 años o más examinadas en 2024, el 41,8 % tenía entre 18 y 24 años, el 30,9 % entre 25 y 34, el 16,0 % entre 35 y 44 y el 11,2 % tenía 45 o más. En las mujeres de 25 a 34 años, la pareja o expareja es el agresor en el 38 % de los casos.
- **El agresor es cercano.** El 90,6 % de los casos con relación del agresor registrada involucra a un familiar, a la pareja o a un conocido; el 96,5 % de los agresores son hombres.
- **La casa es el lugar más peligroso.** El 75,6 % de los hechos con escenario conocido ocurrió en una vivienda, y en el 86,7 % de las denuncias con dato no se usó ningún arma.
- **La tasa cambia el mapa.** Bogotá, Antioquia, Valle, Cundinamarca y Santander reúnen el 61 % de las denuncias. Pero, ajustada por población de 5 a 16 años, las tasas más altas de 2024 están en Caquetá (383 por 100.000), Tolima (371) y Guainía (347). La tasa nacional es de 175.
- **Brecha de justicia.** El 88 % de las víctimas de hechos de 2024 sigue en etapa de indagación. Incluso para hechos de 2018, el 81 % sigue en indagación y solo el 19 % llegó a juicio o a ejecución de penas.
- **Hallazgos sobre los propios datos:**
  - Los datasets de **Policía y MinDefensa son idénticos** año por año entre 2010 y 2025.
  - La **Policía clasifica como menores** solo al ~30 % de las víctimas, frente al ~80 % de Fiscalía y Medicina Legal.
  - El salto de la Fiscalía en 2017 parece un cambio de registro más que un aumento real.

## Estructura del repositorio

```
informe/
  index.html            Informe final autocontenido (abrir en el navegador)
  plantilla.html        Plantilla HTML/CSS/JS del informe (gráficas en SVG, sin librerías externas)
  datos_informe.json    Agregados por año que alimentan el informe
  mapa_colombia.json    Trazados SVG de los 33 departamentos (DANE MGN 2020, simplificados)
datos/
  resumenes/            CSV agregados por departamento y año (todas las fuentes)
  metadatos/            Metadatos JSON de cada dataset (descripción, columnas, licencia)
  geo/                  Límites departamentales GeoJSON del DANE (MGN 2020, simplificados)
  LEEME.md              Catálogo de fuentes y advertencias
  csv/                  (ignorado en git) datos crudos, ~460 MB
scripts/
  descargar.sh          Descarga paginada de los datasets completos (API SODA)
  descargar_fiscalia.sh Descarga filtrada del Título IV de la Fiscalía
  descargar_medlegal_preliminar.sh  Descarga los exámenes sexuales preliminares 2025–2026 de Medicina Legal
  descargar_mapa.sh     Descarga los límites departamentales del DANE
  geo_svg.py            Proyecta los límites a trazados SVG (informe/mapa_colombia.json)
  resumir.py            Genera datos/resumenes/
  agregar_informe.py    Genera informe/datos_informe.json
  construir_informe.py  Inserta el JSON en la plantilla y genera informe/index.html
```

## Cómo reproducirlo

Requisitos: `bash`, `curl` y Python 3.9 o superior, sin dependencias externas.

```bash
bash scripts/descargar.sh datos fpe5-yrmw bz43-8ahq hyqu-diue 6u2i-cstb k9qg-2svz gtg9-672t ji8i-4anb
bash scripts/descargar_fiscalia.sh datos
bash scripts/descargar_medlegal_preliminar.sh datos
python -I scripts/resumir.py datos
python -I scripts/agregar_informe.py datos informe/datos_informe.json
bash scripts/descargar_mapa.sh datos/geo
python -I scripts/geo_svg.py datos/geo informe/mapa_colombia.json
python -I scripts/construir_informe.py informe/plantilla.html informe/datos_informe.json informe/mapa_colombia.json informe/index.html
```

## Fuentes

| Dataset | Entidad | Enlace |
|---|---|---|
| Reporte Delitos sexuales Policía Nacional | DIJIN – Policía Nacional | https://www.datos.gov.co/d/fpe5-yrmw |
| Delitos sexuales | Ministerio de Defensa | https://www.datos.gov.co/d/bz43-8ahq |
| Exámenes médico legales por presunto delito sexual 2015–2024 | Medicina Legal | https://www.datos.gov.co/d/hyqu-diue |
| Lesiones no fatales, información preliminar ene. 2025 – sep. 2026 (filtrado a exámenes por presunto delito sexual) | Medicina Legal | https://www.datos.gov.co/d/79dd-d24f |
| Víctimas Fiscalía V3 (filtrado al Título IV) | Fiscalía General de la Nación | https://www.datos.gov.co/d/hr73-zqjf |
| Capturas por delitos sexuales contra NNA | DIPON – Policía Nacional | https://www.datos.gov.co/d/6u2i-cstb |
| SIEVCAC: casos y víctimas de violencia sexual | Centro Nacional de Memoria Histórica | https://www.datos.gov.co/d/k9qg-2svz · https://www.datos.gov.co/d/gtg9-672t |
| Estadísticas en educación por departamento (población 5–16) | Ministerio de Educación | https://www.datos.gov.co/d/ji8i-4anb |
| Límites departamentales, Marco Geoestadístico Nacional 2020 | DANE | https://www.datos.gov.co/d/hvdi-4im2 |

Datos descargados el 30 de noviembre de 2026.

## Limitaciones

- Todas las cifras reflejan solo lo que llegó a una institución. El subregistro de la violencia sexual es alto.
- Las fuentes miden cosas distintas (denuncias, exámenes, víctimas en procesos) y no se suman.
- 2026 es un año parcial.
- Medicina Legal 2025 y 2026 (hasta septiembre) son cifras preliminares: suelen aumentar cuando el Instituto las consolida, así que una caída frente a 2024 puede deberse en parte a eso. En el informe esos años llevan asterisco.
- Para la tasa de 2025 y 2026 se usa la población de 5 a 16 años de 2024, la última publicada por el Ministerio de Educación.
- La tasa por 100.000 menores es aproximada: el numerador cubre de 5 a 17 años y el denominador, de 5 a 16.
- Los datos públicos no incluyen la edad del agresor.
- Solo Medicina Legal permite separar a las víctimas adultas por rango de edad. La Policía publica tres grupos (0–11, 12–17 y 18+) y la Fiscalía cinco.
- Los rangos de edad son conteos, no tasas: los datos abiertos no tienen población por sexo y edad a nivel departamental.

## Licencia

- **Datos derivados** (`datos/`, `informe/datos_informe.json`): CC BY-SA 4.0, como exigen los datasets de origen. El de Fiscalía está bajo CC BY 4.0.
- **Código** (`scripts/`, `informe/plantilla.html`): MIT.
