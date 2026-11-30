"""Convierte los límites departamentales del DANE (MGN 2020) en trazados SVG para el informe.

Uso: python -I scripts/geo_svg.py datos/geo informe/mapa_colombia.json
Proyección equirectangular ajustada a la latitud media de Colombia. San Andrés y
Providencia (código 88) se dibuja aparte, en un recuadro, como en los mapas oficiales.
"""
import glob
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resumir import DEPTOS  # noqa: E402

LAT0 = math.radians(4.0)
K = math.cos(LAT0)


def poligonos(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    return geom["coordinates"]


def proyectar(feats, ancho):
    pts = [(lon * K, lat) for g in feats.values() for p in poligonos(g) for r in p for lon, lat in r]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    esc = ancho / (x1 - x0)
    alto = (y1 - y0) * esc
    out = {}
    for cod, g in feats.items():
        partes = []
        for p in poligonos(g):
            for r in p:
                xy = [((lon * K - x0) * esc, (y1 - lat) * esc) for lon, lat in r]
                seg, prev = [], None
                for x, y in xy:
                    q = (round(x, 1), round(y, 1))
                    if q != prev:
                        seg.append(q)
                        prev = q
                if len(seg) >= 3:
                    partes.append("M" + "L".join(f"{x:g},{y:g}" for x, y in seg) + "Z")
        out[cod] = "".join(partes)
    return out, [round(ancho, 1), round(alto, 1)]


def main(src, salida):
    feats = {}
    for f in sorted(glob.glob(os.path.join(src, "d*.geojson"))):
        with open(f, encoding="utf-8") as fh:
            fc = json.load(fh)
        for ft in fc["features"]:
            cod = str(ft["properties"]["DPTO_CCDGO"]).zfill(2)
            feats[cod] = ft["geometry"]
    faltan = sorted(set(DEPTOS) - set(feats))
    assert not faltan, f"faltan departamentos: {faltan}"
    continental = {k: v for k, v in feats.items() if k != "88"}
    paths, vb = proyectar(continental, 600)
    isla, vb_isla = proyectar({"88": feats["88"]}, 90)
    data = {
        "fuente": "DANE, Marco Geoestadístico Nacional 2020 (nivel departamento), simplificado",
        "viewBox": vb,
        "deptos": {DEPTOS[k]: v for k, v in paths.items()},
        "recuadro": {"nombre": DEPTOS["88"], "viewBox": vb_isla, "d": isla["88"]},
    }
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"-> {salida} ({os.path.getsize(salida) // 1024} KB, {len(paths)} + recuadro)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
