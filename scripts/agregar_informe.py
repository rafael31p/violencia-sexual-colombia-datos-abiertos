"""Calcula los agregados del informe HTML a partir de los CSV de datos.gov.co.

Uso: python -I scripts/agregar_informe.py datos informe/datos_informe.json
Cada agregado se guarda como lista de filas [dim1, dim2, ..., valor] para que el
informe pueda filtrar por año y comparar años en el navegador.
"""
import csv
import json
import os
import re
import sys
import unicodedata
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resumir import depto, DEPTOS  # noqa: E402

csv.field_size_limit(10**9)


def n(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s.lower()).strip()


def filas(path):
    with open(path, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def anio(s):
    m = re.search(r"(19|20)\d\d", s or "")
    return int(m.group(0)) if m else None


def mes_de_fecha(s):
    s = s or ""
    m = re.match(r"(\d{4})-(\d{2})", s)
    if m:
        return int(m.group(2))
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        return int(m.group(2))
    return None


def entero(x):
    try:
        return int(float(x or 1))
    except ValueError:
        return 1


def tabla(c):
    """Counter con claves tupla -> lista de filas ordenadas."""
    return [list(k) + [v] for k, v in sorted(c.items(), key=lambda kv: [str(x) for x in kv[0]])]


# ---------- Categorías ----------

def delito_cat(d):
    d = n(d)
    if "210 a" in d or "acoso sexual" in d:
        return "Acoso sexual (210A)"
    if "menor de 14" in d or "menor de catorce" in d:
        return "Abuso de menor de 14 años (208, 209)"
    if "acceso carnal violento" in d:
        return "Acceso carnal violento (205)"
    if "acto sexual violento" in d:
        return "Acto sexual violento (206)"
    if "incapaz de resistir" in d or "incapacidad de resistir" in d:
        return "Víctima en incapacidad de resistir (207, 210)"
    if any(k in d for k in ("prostitu", "pornograf", "explotacion", "proxenet", "servicios sexuales", "turismo sexual", "trata")):
        return "Explotación, prostitución y pornografía (213–219)"
    return "Otros delitos sexuales"


def arma_cat(a):
    a = n(a)
    if "sin empleo" in a:
        return "Sin empleo de armas"
    if "no reportado" in a or not a:
        return "No reportado"
    if "contundente" in a:
        return "Contundentes"
    if "blanca" in a or "cortopunzante" in a or "cortante" in a:
        return "Arma blanca / cortopunzante"
    if "escopolamina" in a:
        return "Escopolamina"
    if "licor" in a:
        return "Licor adulterado"
    if "fuego" in a:
        return "Arma de fuego"
    return "Otros medios (cintas, esposas)"


def genero_cat(g):
    g = n(g)
    if g.startswith("fem") or g == "mujer":
        return "Mujer"
    if g.startswith("masc") or g == "hombre":
        return "Hombre"
    if g in ("trans", "no binario", "intersexual", "transgenero"):
        return "Trans / no binario"
    return "Sin información"


def edad_policia(g):
    g = n(g)
    return {"menores": "Menores (0–11)", "adolescentes": "Adolescentes (12–17)", "adultos": "Adultos (18+)"}.get(g, "Sin información")


CICLO = {
    "primera infancia": "0–5 Primera infancia",
    "infancia": "6–11 Infancia",
    "adolescencia": "12–17 Adolescencia",
    "juventud": "18–28 Juventud",
    "adultez": "29–59 Adultez",
    "adulto mayor": "60+ Adulto mayor",
    "persona mayor": "60+ Adulto mayor",
}


def ciclo(c):
    c = n(c)
    for k, v in sorted(CICLO.items(), key=lambda kv: -len(kv[0])):
        if k in c:
            return v
    return "Sin información"


BANDAS = ["0–9", "10–17", "18–24", "25–34", "35–44", "45–54", "55–64", "65 y más"]


def banda_edad(q):
    """Agrupa los quinquenios de Medicina Legal en rangos de edad (0–9, 10–17, 18–24...)."""
    m = re.match(r"\(\s*(\d+)", q or "")
    if not m:
        return "Sin información"
    ini = int(m.group(1))
    if ini < 10:
        return "0–9"
    if ini < 18:
        return "10–17"
    if ini < 25:
        return "18–24"
    if ini < 35:
        return "25–34"
    if ini < 45:
        return "35–44"
    if ini < 55:
        return "45–54"
    if ini < 65:
        return "55–64"
    return "65 y más"


def agresor_cat(a):
    a = n(a)
    a = re.sub(r"\s*\(\s*a\s*\)|\(a\)", "", a).strip()
    if a in ("padre", "padrastro", "madre", "madrastra"):
        return "Padre, madre o padrastro/madrastra"
    if any(a.startswith(k) for k in ("tio", "primo", "abuelo", "hermano", "cunado", "sobrino", "hijo", "nieto", "suegro", "yerno", "nuera", "familiar", "otros familiares")):
        return "Otro familiar"
    if any(k in a for k in ("novio", "esposo", "companero permanente", "companero (a) permanente", "companero(a) permanente", "companero sentimental", "amante", "pareja", "companero (a) sentimental")):
        return "Pareja o expareja"
    if any(k in a for k in ("profesor", "encargado", "empleador", "policia", "militar", "ejercito", "armada", "fuerza aerea", "custodi", "inpec", "cti", "seguridad privada")):
        return "Figura de autoridad o cuidado (profesor, cuidador, fuerza pública)"
    if any(k in a for k in ("farc", "eln", "epl", "paramilitar", "desmovilizado")):
        return "Grupo armado"
    if any(k in a for k in ("desconocido", "delincuencia", "banda", "pandilla", "narcotrafic", "barra", "cabezas rapadas", "metaleros")):
        return "Desconocido o delincuencia"
    if any(k in a for k in ("vecino", "amigo", "conocido", "companero", "curandero")):
        return "Conocido, vecino o amigo"
    return "Sin información / otro"


def escenario_cat(e):
    e = n(e)
    if e.startswith("vivienda") or "piscina y jacuzzi (vivienda)" in e:
        return "Vivienda"
    if any(k in e for k in ("calle", "via publica", "carretera")):
        return "Vía pública"
    if "educativ" in e:
        return "Centro educativo"
    if any(k in e for k in ("espacios terrestres", "espacios acuaticos", "baldio", "agropecuar")):
        return "Espacio abierto o rural"
    if any(k in e for k in ("vehiculo", "transporte", "terminales", "parqueadero", "estaciones de servicio", "ambulancia")):
        return "Vehículo o transporte"
    if any(k in e for k in ("hospedaje", "comercial", "esparcimiento", "comidas", "culturales", "deportivas", "piscina")):
        return "Comercio, hospedaje y ocio"
    if any(k in e for k in ("reclusion", "guarnicion", "cuidado de personas", "atencion medica", "oficina", "administracion publica", "culto", "industrial", "taller", "financier")):
        return "Instituciones (salud, cárcel, culto, trabajo)"
    return "Sin información / otro"


def zona_ml(z):
    z = n(z)
    if z.startswith("cabecera"):
        return "Cabecera municipal"
    if z.startswith("centro poblado"):
        return "Centro poblado"
    if z.startswith("parte rural"):
        return "Rural disperso"
    return "Sin información"


DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def etapa_cat(e):
    e = n(e)
    return {"indagacion": "Indagación", "investigacion": "Investigación", "juicio": "Juicio",
            "ejecucion de penas": "Ejecución de penas"}.get(e, "Sin información")


def edad_fiscalia(g):
    g = n(g)
    if g.startswith("nino"):
        return "0–13 Niñez"
    if g.startswith("adolescente"):
        return "14–17 Adolescencia"
    if g.startswith("joven"):
        return "18–26 Juventud"
    if g.startswith("adulto mayor"):
        return "60+ Adulto mayor"
    if g.startswith("adulto"):
        return "27–59 Adultez"
    return "Sin información"


# ---------- Agregación ----------

def main(base, salida):
    src = os.path.join(base, "csv")
    D = {}

    # Policía Nacional (DIJIN): denuncias 2010–jul 2026
    c = {k: Counter() for k in ("dept", "arma", "arma_dept", "gen_edad", "delito", "mes", "acoso_dept", "acoso_gen_edad", "nna_dept", "delito_gen")}
    for r in filas(os.path.join(src, "fpe5-yrmw.csv")):
        y = anio(r["fecha_hecho"])
        if not y:
            continue
        k = entero(r["cantidad"])
        d = depto(r["codigo_dane"], r["departamento"])
        g, e = genero_cat(r["genero"]), edad_policia(r["grupo_etario"])
        dc, ac = delito_cat(r["delito"]), arma_cat(r["armas_medios"])
        c["dept"][(y, d)] += k
        c["arma"][(y, ac)] += k
        c["arma_dept"][(y, d, ac)] += k
        c["gen_edad"][(y, g, e)] += k
        c["delito"][(y, dc)] += k
        c["delito_gen"][(y, dc, g)] += k
        m = mes_de_fecha(r["fecha_hecho"])
        if m:
            c["mes"][(y, m)] += k
        if dc.startswith("Acoso"):
            c["acoso_dept"][(y, d)] += k
            c["acoso_gen_edad"][(y, g, e)] += k
        if e != "Adultos (18+)" and e != "Sin información":
            c["nna_dept"][(y, d)] += k
    D["policia"] = {k: tabla(v) for k, v in c.items()}
    print("Policía listo")

    # MinDefensa: víctimas por zona y sexo
    c = {k: Counter() for k in ("dept", "zona", "zona_dept", "sexo")}
    for r in filas(os.path.join(src, "bz43-8ahq.csv")):
        y = anio(r["fecha_hecho"])
        if not y:
            continue
        k = entero(r["cantidad"])
        d = depto(r["cod_depto"], r["departamento"])
        z = {"URBANA": "Urbana", "RURAL": "Rural"}.get(r["zona"].strip().upper(), "Otra")
        c["dept"][(y, d)] += k
        c["zona"][(y, z)] += k
        c["zona_dept"][(y, d, z)] += k
        c["sexo"][(y, genero_cat(r["sexo"]))] += k
    D["mindefensa"] = {k: tabla(v) for k, v in c.items()}
    print("MinDefensa listo")

    # Medicina Legal: exámenes por presunto delito sexual 2015–2024
    c = {k: Counter() for k in ("dept", "sexo_ciclo", "agresor_ciclo", "agresor_sexo_vict", "sexo_agresor",
                                "agresor_det", "escenario", "escenario_ciclo", "zona", "dia_hora", "mes",
                                "nna517_dept", "etnia", "nacimiento", "circunstancia", "discapacidad",
                                "sexo_banda", "agresor_banda", "sexo_banda_dept")}
    # 2015–2024: cifras definitivas (hyqu-diue). 2025–2026: información preliminar de lesiones
    # no fatales (79dd-d24f) filtrada a exámenes por presunto delito sexual; sus columnas se
    # renombran a las del dataset definitivo.
    prelim = {
        "presunto_agresor": "presunto_agresor_detallado",
        "sexo_del_presunto_agresor": "sexo_del_agresor",
        "grupo_de_edad_de_la_victima": "grupo_de_edad_quinquenal",
        "edad_judicial": "grupo_de_edad_judicial",
        "pais_de_nacimiento_de_la_victima": "pais_de_nacimiento",
        "circunstancia_del_hecho": "circunstancia_del_hecho_detallada",
    }
    fuentes_ml = [(os.path.join(src, "hyqu-diue.csv"), {}, None)]
    ruta_pre = os.path.join(src, "79dd-d24f_medlegal_preliminar_delito_sexual.csv")
    if os.path.exists(ruta_pre):
        fuentes_ml.append((ruta_pre, prelim, 2025))
    anios_def, mes_max_pre = set(), {}

    def filas_ml():
        for ruta, ren, desde in fuentes_ml:
            for r in filas(ruta):
                if ren:
                    r = {ren.get(k, k): v for k, v in r.items()}
                y = anio(r["a_o_del_hecho"])
                if desde is None:
                    anios_def.add(y)
                elif y is None or y < desde or y in anios_def:
                    continue
                else:
                    mes = n(r["mes_del_hecho"])
                    if mes in MESES:
                        mes_max_pre[y] = max(mes_max_pre.get(y, 0), MESES.index(mes) + 1)
                yield r

    for r in filas_ml():
        y = anio(r["a_o_del_hecho"])
        if not y:
            continue
        d = depto(r["codigo_dane_departamento"] or r["codigo_dane_municipio"], r["departamento_del_hecho_dane"])
        sv = genero_cat(r["sexo_de_la_victima"])
        cv = ciclo(r["ciclo_vital"])
        ag = agresor_cat(r["presunto_agresor_detallado"])
        c["dept"][(y, d)] += 1
        c["sexo_ciclo"][(y, sv, cv)] += 1
        c["agresor_ciclo"][(y, ag, cv)] += 1
        c["agresor_sexo_vict"][(y, ag, sv)] += 1
        bd = banda_edad(r["grupo_de_edad_quinquenal"])
        c["sexo_banda"][(y, sv, bd)] += 1
        c["agresor_banda"][(y, ag, sv, bd)] += 1
        c["sexo_banda_dept"][(y, d, sv, bd)] += 1
        sa = n(r["sexo_del_agresor"])
        sa = "Hombre" if sa == "hombre" else "Mujer" if sa == "mujer" else "Sin información" if "sin" in sa else "Trans / no binario / intersexual"
        c["sexo_agresor"][(y, sa)] += 1
        det = re.sub(r"\s*\(\s*a\s*\)|\(a\)", "", n(r["presunto_agresor_detallado"])).replace("ex - ", "ex ").replace("ex-", "ex ").strip()
        det = re.sub(r"\s+", " ", det).replace("conocido sin ningun trato", "conocido sin ningún trato")
        c["agresor_det"][(y, det)] += 1
        es = escenario_cat(r["escenario_del_hecho"])
        c["escenario"][(y, es)] += 1
        c["escenario_ciclo"][(y, es, cv)] += 1
        c["zona"][(y, zona_ml(r["zona_del_hecho"]))] += 1
        dia = n(r["dia_del_hecho"])
        hora = r["rango_de_hora_del_hecho_x_3_horas"].strip()
        if dia in DIAS:
            c["dia_hora"][(y, DIAS.index(dia), hora if hora.startswith("(") else "Sin información")] += 1
        mes = n(r["mes_del_hecho"])
        if mes in MESES:
            c["mes"][(y, MESES.index(mes) + 1)] += 1
        eq = n(r["grupo_de_edad_judicial"])
        if any(eq.startswith(p) for p in ("(05 a 09)", "(10 a 13)", "(14 a 17)")):
            c["nna517_dept"][(y, d)] += 1
        et = n(r["pertenencia_etnica"])
        et = "Sin pertenencia étnica" if et.startswith("sin pertenencia") else "Sin información" if et.startswith("sin informacion") else r["pertenencia_etnica"].strip().title()
        c["etnia"][(y, et)] += 1
        pn = n(r["pais_de_nacimiento"])
        c["nacimiento"][(y, "Colombia" if pn == "colombia" else "Venezuela" if pn == "venezuela" else "Sin información" if "sin" in pn else "Otro país")] += 1
        c["circunstancia"][(y, r["circunstancia_del_hecho_detallada"].strip().capitalize())] += 1
        di = n(r["tipo_de_discapacidad"])
        c["discapacidad"][(y, "Ninguna" if di in ("ninguna", "sin discapacidad") else "Con discapacidad")] += 1
    D["medlegal"] = {k: tabla(v) for k, v in c.items()}
    ml_pre = {str(y): m for y, m in sorted(mes_max_pre.items())}
    print("Medicina Legal listo")

    # Fiscalía: víctimas Título IV, por año del hecho
    c = {k: Counter() for k in ("dept", "etapa", "estado", "sexo_edad", "delito", "etapa_delito", "noticia", "acoso_dept")}
    for r in filas(os.path.join(src, "hr73-zqjf_fiscalia_delitos_sexuales.csv")):
        y = anio(r["a_o_hecho_origen"])
        if not y or y < 2010:
            continue
        d = depto(r["cod_dane_hecho_origen"], r["departamento_hecho_origen"])
        dc = delito_cat(r["delito"])
        et = etapa_cat(r["etapa"])
        c["dept"][(y, d)] += 1
        c["etapa"][(y, et)] += 1
        c["estado"][(y, r["estado"].strip() or "Sin información")] += 1
        c["sexo_edad"][(y, genero_cat(r["sexo"]), edad_fiscalia(r["grupo_etario"]))] += 1
        c["delito"][(y, dc)] += 1
        c["etapa_delito"][(y, dc, et)] += 1
        c["noticia"][(y, r["tipo_noticia"].strip())] += 1
        if dc.startswith("Acoso"):
            c["acoso_dept"][(y, d)] += 1
    D["fiscalia"] = {k: tabla(v) for k, v in c.items()}
    print("Fiscalía listo")

    # Capturas por delitos sexuales contra NNA (victimarios)
    c = {k: Counter() for k in ("genero", "circunstancia", "nacionalidad", "delito", "dept", "zona")}
    for r in filas(os.path.join(src, "6u2i-cstb.csv")):
        y = anio(r["fecha"])
        if not y:
            continue
        c["genero"][(y, genero_cat(r["genero"]))] += 1
        ci = n(r["circunstacia_de_la_captura"])
        c["circunstancia"][(y, "Flagrancia" if "flagrancia" in ci else "Orden judicial")] += 1
        na = r["nacionalidad"].strip().title()
        c["nacionalidad"][(y, na if na in ("Colombia", "Venezuela") else "Otra / sin dato")] += 1
        c["delito"][(y, delito_cat(r["delito"]))] += 1
        c["dept"][(y, depto(None, r["departamento"]))] += 1
        c["zona"][(y, r["zona"].strip().title())] += 1
    D["capturas"] = {k: tabla(v) for k, v in c.items()}
    print("Capturas listo")

    # CNMH: violencia sexual en el conflicto armado (casos y víctimas)
    c = {k: Counter() for k in ("responsable", "dept")}
    for r in filas(os.path.join(src, "k9qg-2svz.csv")):
        y = anio(r["a_o"])
        if not y:
            continue
        resp = r["presunto_responsable"].strip().title()
        resp = resp if resp in ("Guerrilla", "Grupo Paramilitar", "Desconocido", "Grupo Posdesmovilización", "Grupo Armado No Identificado", "Agente Del Estado") else "Otros / combinados"
        c["responsable"][(y, resp)] += 1
        c["dept"][(y, depto(r["c_digo_dane_de_municipio"], r["departamento"]))] += 1
    D["cnmh_casos"] = {k: tabla(v) for k, v in c.items()}
    c = Counter()
    for r in filas(os.path.join(src, "gtg9-672t.csv")):
        y = anio(r["a_o"])
        if not y:
            continue
        ed = n(r["edad"])
        ed = ciclo(ed) if ed else "Sin información"
        c[(y, genero_cat(r["sexo"]), ed)] += 1
    D["cnmh_victimas"] = {"sexo_edad": tabla(c)}
    print("CNMH listo")

    # Población 5–16 años por departamento (MEN), para tasas aproximadas
    c = Counter()
    for r in filas(os.path.join(src, "ji8i-4anb.csv")):
        c[(int(r["ano"]), DEPTOS.get(r["c_digo_departamento"].zfill(2), r["departamento"]))] += int(float(r["poblacion_5_16"]))
    D["poblacion_5_16"] = tabla(c)

    D["meta"] = {
        "generado": "2026-11-30",
        "ml_preliminar": ml_pre,
        "fuentes": {
            "policia": "Policía Nacional – DIJIN, Reporte delitos sexuales (fpe5-yrmw), 2010 a jul. 2026",
            "mindefensa": "Ministerio de Defensa, Delitos sexuales (bz43-8ahq), víctimas, hasta oct. 2026",
            "medlegal": "Medicina Legal, Exámenes por presunto delito sexual (hyqu-diue), 2015–2024 definitivas; 2025–2026 preliminares (79dd-d24f)",
            "fiscalia": "Fiscalía General, Víctimas V3 (hr73-zqjf), Título IV del Código Penal",
            "capturas": "Policía Nacional – DIPON, Capturas por delitos sexuales contra NNA (6u2i-cstb)",
            "cnmh": "Centro Nacional de Memoria Histórica, SIEVCAC violencia sexual (k9qg-2svz, gtg9-672t)",
            "poblacion": "Ministerio de Educación, población 5–16 años por departamento (ji8i-4anb), 2011–2024",
        },
    }
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, separators=(",", ":"))
    print(f"-> {salida} ({os.path.getsize(salida) // 1024} KB)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
