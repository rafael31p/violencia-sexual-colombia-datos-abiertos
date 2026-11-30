"""Resume por departamento y año los CSV de delitos sexuales descargados de datos.gov.co.

Uso: python -I scripts/resumir.py datos
Lee datos/csv/*.csv y escribe los resúmenes en datos/resumenes/.
"""
import csv
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

csv.field_size_limit(10**9)

DEPTOS = {
    "05": "Antioquia", "08": "Atlántico", "11": "Bogotá D.C.", "13": "Bolívar", "15": "Boyacá",
    "17": "Caldas", "18": "Caquetá", "19": "Cauca", "20": "Cesar", "23": "Córdoba",
    "25": "Cundinamarca", "27": "Chocó", "41": "Huila", "44": "La Guajira", "47": "Magdalena",
    "50": "Meta", "52": "Nariño", "54": "Norte de Santander", "63": "Quindío", "66": "Risaralda",
    "68": "Santander", "70": "Sucre", "73": "Tolima", "76": "Valle del Cauca", "81": "Arauca",
    "85": "Casanare", "86": "Putumayo", "88": "San Andrés y Providencia", "91": "Amazonas",
    "94": "Guainía", "95": "Guaviare", "97": "Vaupés", "99": "Vichada",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


# Nombre normalizado -> código, para fuentes sin código DANE
NOMBRE_A_COD = {norm(v): k for k, v in DEPTOS.items()}
NOMBRE_A_COD.update({
    "bogota": "11", "bogota d c": "11", "valle": "76", "guajira": "44", "san andres": "88",
    "archipielago de san andres providencia y santa catalina": "88",
    "san andres islas": "88", "norte santander": "54", "bogota dc": "11",
})


def depto(cod=None, nombre=None):
    """Devuelve el nombre canónico del departamento a partir del código DANE o del nombre."""
    if cod:
        c = re.sub(r"\D", "", str(cod))
        if c:
            # Los códigos municipales DANE de 4 dígitos pierden el 0 inicial (5001 = Medellín)
            if len(c) in (4, 7):
                c = "0" + c
            c2 = c[:2] if len(c) >= 2 else c.zfill(2)
            if c2 in DEPTOS:
                return DEPTOS[c2]
    n = norm(nombre)
    if n in NOMBRE_A_COD:
        return DEPTOS[NOMBRE_A_COD[n]]
    for k, cod2 in NOMBRE_A_COD.items():
        if k and (n.startswith(k) or k.startswith(n)) and len(n) > 3:
            return DEPTOS[cod2]
    return "Sin información / Otro"


def leer(path):
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        cab = [norm(h).replace(" ", "_") for h in next(r)]
        for fila in r:
            yield dict(zip(cab, fila))


def anio(fecha):
    m = re.search(r"(19|20)\d\d", fecha or "")
    return m.group(0) if m else "s.i."


def entero(x):
    try:
        return int(float(x or 1))
    except ValueError:
        return 1


def escribir(path, cab, filas):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(filas)
    print(f"  -> {os.path.relpath(path)} ({len(filas)} filas)")


def pivote(cont, path, etiqueta="departamento"):
    """cont: Counter[(depto, año)] -> tabla depto x año con total."""
    anios = sorted({a for _, a in cont})
    deptos = sorted({d for d, _ in cont})
    filas = []
    for d in deptos:
        vals = [cont.get((d, a), 0) for a in anios]
        filas.append([d] + vals + [sum(vals)])
    filas.sort(key=lambda f: -f[-1])
    escribir(path, [etiqueta] + anios + ["total"], filas)


def largo(cont, path, cab):
    filas = [list(k) + [v] for k, v in sorted(cont.items())]
    escribir(path, cab, filas)


def main(base):
    src = os.path.join(base, "csv")
    out = os.path.join(base, "resumenes")
    os.makedirs(out, exist_ok=True)
    def ruta(n):
        return os.path.join(src, n)

    # 1. Policía Nacional - DIJIN (denuncias, incluye Art. 210A acoso sexual)
    p = ruta("fpe5-yrmw.csv")
    if os.path.exists(p):
        print("Policía Nacional (fpe5-yrmw)")
        tot, acoso, det, gen = Counter(), Counter(), Counter(), Counter()
        for r in leer(p):
            d, a, n = depto(r.get("codigo_dane"), r.get("departamento")), anio(r.get("fecha_hecho")), entero(r.get("cantidad"))
            delito = r.get("delito", "")
            tot[(d, a)] += n
            det[(d, a, delito)] += n
            gen[(d, a, r.get("genero", ""))] += n
            if "210 A" in delito.upper() or "ACOSO SEXUAL" in delito.upper():
                acoso[(d, a)] += n
        pivote(tot, os.path.join(out, "policia_delitos_sexuales_depto_anio.csv"))
        pivote(acoso, os.path.join(out, "policia_acoso_sexual_210A_depto_anio.csv"))
        largo(det, os.path.join(out, "policia_detalle_depto_anio_delito.csv"), ["departamento", "anio", "delito", "cantidad"])
        largo(gen, os.path.join(out, "policia_depto_anio_genero.csv"), ["departamento", "anio", "genero", "cantidad"])

    # 2. MinDefensa
    p = ruta("bz43-8ahq.csv")
    if os.path.exists(p):
        print("MinDefensa (bz43-8ahq)")
        tot, sexo = Counter(), Counter()
        for r in leer(p):
            d, a, n = depto(r.get("cod_depto"), r.get("departamento")), anio(r.get("fecha_hecho")), entero(r.get("cantidad"))
            tot[(d, a)] += n
            sexo[(d, a, r.get("sexo", ""))] += n
        pivote(tot, os.path.join(out, "mindefensa_delitos_sexuales_depto_anio.csv"))
        largo(sexo, os.path.join(out, "mindefensa_depto_anio_sexo.csv"), ["departamento", "anio", "sexo", "victimas"])

    # 3. Medicina Legal - exámenes por presunto delito sexual
    p = ruta("hyqu-diue.csv")
    if os.path.exists(p):
        print("Medicina Legal (hyqu-diue)")
        tot, det = Counter(), Counter()
        for r in leer(p):
            d = depto(r.get("codigo_dane_departamento") or r.get("codigo_dane_municipio"), r.get("departamento_del_hecho_dane"))
            a = anio(r.get("ano_del_hecho") or r.get("a_o_del_hecho"))
            tot[(d, a)] += 1
            det[(d, a, r.get("sexo_de_la_victima", ""), r.get("grupo_mayor_menor_de_edad", ""))] += 1
        pivote(tot, os.path.join(out, "medicina_legal_examenes_depto_anio.csv"))
        largo(det, os.path.join(out, "medicina_legal_depto_anio_sexo_edad.csv"), ["departamento", "anio", "sexo_victima", "mayor_menor_edad", "examenes"])

    # 4. Fiscalía - víctimas (subconjunto Título IV)
    p = ruta("hr73-zqjf_fiscalia_delitos_sexuales.csv")
    if os.path.exists(p):
        print("Fiscalía (hr73-zqjf, Título IV)")
        tot, acoso, det = Counter(), Counter(), Counter()
        for r in leer(p):
            d = depto(r.get("cod_dane_hecho_origen"), r.get("departamento_hecho_origen"))
            a = anio(r.get("a_o_hecho_origen"))
            delito = r.get("delito", "")
            tot[(d, a)] += 1
            det[(d, a, delito)] += 1
            if "acoso sexual" in delito.lower():
                acoso[(d, a)] += 1
        pivote(tot, os.path.join(out, "fiscalia_victimas_delitos_sexuales_depto_anio.csv"))
        pivote(acoso, os.path.join(out, "fiscalia_acoso_sexual_210A_depto_anio.csv"))
        largo(det, os.path.join(out, "fiscalia_detalle_depto_anio_delito.csv"), ["departamento", "anio", "delito", "victimas"])

    # 5. Capturas por delitos sexuales contra NNA
    p = ruta("6u2i-cstb.csv")
    if os.path.exists(p):
        print("Capturas NNA (6u2i-cstb)")
        tot = Counter()
        for r in leer(p):
            tot[(depto(None, r.get("departamento")), anio(r.get("fecha")))] += 1
        pivote(tot, os.path.join(out, "capturas_nna_depto_anio.csv"))

    # 6. CNMH - violencia sexual en el conflicto armado (víctimas)
    p = ruta("gtg9-672t.csv")
    if os.path.exists(p):
        print("CNMH víctimas (gtg9-672t)")
        tot = Counter()
        for r in leer(p):
            d = depto(r.get("c_digo_dane_de_municipio") or r.get("codigo_dane_de_municipio"), r.get("departamento"))
            tot[(d, anio(r.get("ano") or r.get("a_o")))] += 1
        pivote(tot, os.path.join(out, "cnmh_conflicto_victimas_vs_depto_anio.csv"))

    # 7. Comparativo por departamento (totales del periodo de cada fuente)
    print("Comparativo")
    tablas = {
        "policia_denuncias": "policia_delitos_sexuales_depto_anio.csv",
        "policia_acoso_210A": "policia_acoso_sexual_210A_depto_anio.csv",
        "mindefensa_victimas": "mindefensa_delitos_sexuales_depto_anio.csv",
        "medicina_legal_examenes": "medicina_legal_examenes_depto_anio.csv",
        "fiscalia_victimas": "fiscalia_victimas_delitos_sexuales_depto_anio.csv",
        "fiscalia_acoso_210A": "fiscalia_acoso_sexual_210A_depto_anio.csv",
        "capturas_nna": "capturas_nna_depto_anio.csv",
        "cnmh_conflicto": "cnmh_conflicto_victimas_vs_depto_anio.csv",
    }
    comp = defaultdict(dict)
    cols = []
    for col, f in tablas.items():
        p = os.path.join(out, f)
        if not os.path.exists(p):
            continue
        cols.append(col)
        with open(p, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                comp[r["departamento"]][col] = int(r["total"])
    filas = [[d] + [comp[d].get(c, 0) for c in cols] for d in comp]
    filas.sort(key=lambda f: -f[1] if len(f) > 1 else 0)
    escribir(os.path.join(out, "comparativo_departamentos_todas_fuentes.csv"), ["departamento"] + cols, filas)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
