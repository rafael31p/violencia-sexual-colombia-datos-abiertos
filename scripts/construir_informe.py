"""Inserta los agregados JSON en la plantilla y genera un HTML autocontenido.

Uso: python -I scripts/construir_informe.py informe/plantilla.html informe/datos_informe.json informe/index.html
"""
import sys

plantilla, datos, salida = sys.argv[1:4]
with open(plantilla, encoding="utf-8") as f:
    html = f.read()
with open(datos, encoding="utf-8") as f:
    js = f.read().replace("</", "<\\/")
assert "__DATOS__" in html
with open(salida, "w", encoding="utf-8") as f:
    f.write(html.replace("__DATOS__", js))
print(f"-> {salida}")
