"""Inserta los agregados JSON y el mapa en la plantilla y genera un HTML autocontenido.

Uso: python -I scripts/construir_informe.py informe/plantilla.html informe/datos_informe.json informe/mapa_colombia.json informe/index.html
"""
import sys

plantilla, datos, mapa, salida = sys.argv[1:5]


def leer_json(p):
    with open(p, encoding="utf-8") as f:
        return f.read().replace("</", "<\\/")


with open(plantilla, encoding="utf-8") as f:
    html = f.read()
assert "__DATOS__" in html and "__MAPA__" in html
html = html.replace("__DATOS__", leer_json(datos)).replace("__MAPA__", leer_json(mapa))
with open(salida, "w", encoding="utf-8") as f:
    f.write(html)
print(f"-> {salida}")
