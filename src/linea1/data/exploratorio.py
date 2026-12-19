"""Análisis exploratorio de datos (paso 2).

Parte de los mismos archivos y de la misma cohorte del paso 1 y produce, en
reports/exploratorio/:

  exploratorio.md           informe legible con tablas y figuras
  columnas.csv              columnas documentadas que faltan y columnas no documentadas, por archivo
  perfil_variables.csv      tipo, faltantes, distribución y valores fuera del dominio documentado
  frecuencias.csv           frecuencia de cada código de las variables categóricas
  descriptiva.csv           características de la cohorte por estado vital
  uso_por_dia.csv           minutos de vigilia, sueño y no uso según el día de registro
  horas_por_persona.csv     horas válidas y rachas de horas completas (insumo para τ)
  perfil_horario.csv        MIMS por hora de reloj, por estado vital
  tasas.csv                 muertes y tasa cruda por 1000 personas-año por subgrupo
  kaplan_meier.csv          supervivencia cruda por tercil de actividad y por grupo de edad
  minuto.csv                perfil de PAXMIN (solo con --minuto)
  figuras/*.png

y en data/processed/metricas_persona_paso2.parquet las métricas por persona (no se versiona).

Es descriptivo: no aplica pesos muestrales ni ajusta modelos.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from linea1.config import cargar_config  # noqa: E402
from linea1.data import diccionario as dic  # noqa: E402
from linea1.data.lectura import limpiar_ceros_sas  # noqa: E402
from linea1.data.revision import CICLOS, a_markdown, cargar_todo, construir_cohorte, marcar_dias_validos  # noqa: E402

# Paleta sin azul, validada para daltonismo (todas las parejas) sobre fondo blanco.
COLOR_ESTADO = {"Vivo": "#6a4ce2", "Fallecido": "#e76624"}
COLORES_SERIES = ["#e76624", "#6a4ce2", "#00a888"]
COLOR_UNICO = "#6a4ce2"
COLOR_TEXTO = "#3f3f46"
COLOR_REJILLA = "#e4e4e7"

ESTADO = {0: "Vivo", 1: "Fallecido"}
GRUPOS_EDAD = [(50, 59, "50-59"), (60, 69, "60-69"), (70, 80, "70-80")]


# --------------------------------------------------------------------------- utilidades
def a_segundos(serie: pd.Series) -> pd.Series:
    """Convierte 'HH:MM:SS' (texto o bytes) o segundos numéricos a segundos desde medianoche."""
    if pd.api.types.is_numeric_dtype(serie):
        return serie.astype(float)
    texto = serie.map(lambda v: v.decode("latin-1") if isinstance(v, bytes) else v).astype("string").str.strip()
    partes = texto.str.extract(r"^(\d{1,2}):(\d{2}):(\d{2})$").astype(float)
    return partes[0] * 3600 + partes[1] * 60 + partes[2]


def grupo_edad(edad: pd.Series) -> pd.Series:
    etiquetas = pd.Series(pd.NA, index=edad.index, dtype="string")
    for lo, hi, nombre in GRUPOS_EDAD:
        etiquetas[edad.between(lo, hi)] = nombre
    return etiquetas


def estilo_ejes(ax, titulo: str, x: str, y: str) -> None:
    ax.set_title(titulo, loc="left", fontsize=11, color=COLOR_TEXTO)
    ax.set_xlabel(x, color=COLOR_TEXTO)
    ax.set_ylabel(y, color=COLOR_TEXTO)
    ax.grid(axis="y", color=COLOR_REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#a1a1aa")
    ax.tick_params(colors=COLOR_TEXTO)


def guardar(fig, ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(ruta, dpi=150, facecolor="white")
    plt.close(fig)


def etiquetar_final(ax, x, y, texto, color) -> None:
    """Etiqueta directa al final de una línea (identidad sin depender solo del color)."""
    ax.annotate(texto, (x, y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8, color=COLOR_TEXTO,
                bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": color, "lw": 0.8})


# --------------------------------------------------------------- estructura y dominio
def chequeo_columnas(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    filas = []
    for base, df in t.items():
        documentadas = [v.nombre for v in dic.POR_ARCHIVO.get(base, [])]
        for ciclo, sub in df.groupby("CICLO"):
            presentes = [c for c in sub.columns if c != "CICLO"]
            faltan = [c for c in documentadas if c not in presentes]
            extra = [c for c in presentes if c not in documentadas]
            filas.append({"archivo": base, "ciclo": CICLOS.get(ciclo, ciclo), "columnas": len(presentes),
                          "documentadas_presentes": len(documentadas) - len(faltan),
                          "documentadas_que_faltan": ", ".join(faltan),
                          "no_documentadas": len(extra), "ejemplos_no_documentadas": ", ".join(extra[:15])})
    return pd.DataFrame(filas)


def normalizar_texto(serie: pd.Series) -> pd.Series:
    """Los XPT reales guardan algunas variables codificadas como texto ("7") y los vacíos como "".

    Convierte "" en faltante y, si todos los valores no vacíos son números, devuelve la serie numérica.
    """
    if pd.api.types.is_numeric_dtype(serie):
        return serie
    s = serie.astype("string").str.strip().replace("", pd.NA)
    num = pd.to_numeric(s, errors="coerce")
    if num.notna().sum() == s.notna().sum():
        return num
    return s.astype(object).where(s.notna(), np.nan)


def fuera_de_dominio(serie: pd.Series, v: dic.Variable) -> int:
    s = (serie if v.tipo == "hora" else normalizar_texto(serie)).dropna()
    if v.tipo == "hora":
        s = s[s.astype(str).str.strip() != ""]
    if s.empty or v.tipo in ("id", "texto"):
        return 0
    if v.tipo == "hora":
        return int(a_segundos(s).isna().sum())
    if not pd.api.types.is_numeric_dtype(s):
        return int(len(s))
    s = s.astype(float)
    especiales = list(v.valores_especiales)
    if especiales:
        s = s[~np.isclose(s.to_numpy()[:, None], np.array(especiales)[None, :]).any(axis=1)]
    if v.codigos:
        return int((~s.isin(list(v.codigos))).sum())
    malo = pd.Series(False, index=s.index)
    if v.minimo is not None:
        malo |= s < v.minimo
    if v.maximo is not None:
        malo |= s > v.maximo
    return int(malo.sum())


def perfil_variables(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    filas = []
    for base, df in t.items():
        for ciclo, sub in df.groupby("CICLO"):
            for col in sub.columns:
                if col == "CICLO":
                    continue
                s = sub[col]
                v = dic.buscar(base, col)
                fila = {"archivo": base, "ciclo": CICLOS.get(ciclo, ciclo), "variable": col,
                        "etiqueta": v.etiqueta if v else "", "documentada": v is not None, "dtype": str(s.dtype),
                        "n": int(s.notna().sum()), "pct_faltante": round(100 * s.isna().mean(), 2),
                        "n_unicos": int(s.nunique(dropna=True))}
                if pd.api.types.is_numeric_dtype(s) and s.notna().any():
                    q = s.astype(float).quantile([0, 0.25, 0.5, 0.75, 1]).to_numpy()
                    fila.update({"min": q[0], "p25": q[1], "mediana": q[2], "p75": q[3], "max": q[4],
                                 "media": float(s.astype(float).mean())})
                fila["fuera_de_dominio"] = fuera_de_dominio(s, v) if v else pd.NA
                filas.append(fila)
    perfil = pd.DataFrame(filas)
    for c in ("min", "p25", "mediana", "p75", "max", "media"):
        if c in perfil:
            perfil[c] = perfil[c].round(3)
    return perfil


def frecuencias(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    filas = []
    for base, df in t.items():
        for v in dic.POR_ARCHIVO.get(base, []):
            if v.tipo != "categorica" or v.nombre not in df:
                continue
            for ciclo, sub in df.groupby("CICLO"):
                conteo = normalizar_texto(sub[v.nombre]).value_counts(dropna=False)
                total = int(conteo.sum())
                for codigo, n in conteo.items():
                    if pd.isna(codigo) or (isinstance(codigo, str) and not codigo.strip()):
                        etiqueta, cod = "Faltante", "."
                    elif isinstance(codigo, str):
                        etiqueta, cod = "Código no documentado", codigo
                    else:
                        cod = int(codigo) if float(codigo).is_integer() else codigo
                        etiqueta = v.codigos.get(cod, "Código no documentado")
                    filas.append({"archivo": base, "ciclo": CICLOS.get(ciclo, ciclo), "variable": v.nombre, "codigo": cod,
                                  "etiqueta": etiqueta, "n": int(n), "pct": round(100 * n / total, 2)})
    return pd.DataFrame(filas)


# ---------------------------------------------------------------- población y métricas
def poblacion_con_pam(t: dict[str, pd.DataFrame], coh: dict) -> pd.DataFrame:
    """Examinados en el rango de edad de la configuración con datos del acelerómetro, antes de exigir días válidos."""
    demo = t["DEMO"]
    d = demo[(demo["RIDSTATR"] == 2) & demo["RIDAGEYR"].between(coh["edad_min"], coh["edad_max"])]
    con_pam = set(t["PAXHD"].loc[t["PAXHD"]["PAXSTS"] == 1, "SEQN"])
    return d[d["SEQN"].isin(con_pam)].copy()


def dias_con_validez(paxday: pd.DataFrame, coh: dict) -> pd.DataFrame:
    dias = paxday.copy()
    dias["VALIDO"] = marcar_dias_validos(dias, coh["regla_dia_valido"], coh["solo_dias_completos"])
    return dias


def uso_por_dia(dias: pd.DataFrame, seqn: pd.Series) -> pd.DataFrame:
    sub = dias[dias["SEQN"].isin(seqn)]
    g = sub.groupby("PAXDAYD")
    res = pd.DataFrame({
        "personas": g["SEQN"].nunique().astype(int),
        "minutos_con_datos": g["PAXTMD"].mean(),
        "vigilia": g["PAXWWMD"].mean(),
        "sueno": g["PAXSWMD"].mean(),
        "no_uso": g["PAXNWMD"].mean(),
        "desconocido": g["PAXUMD"].mean(),
        "pct_dias_validos": g["VALIDO"].mean() * 100,
        "pct_dias_con_banderas": g["PAXQFD"].apply(lambda s: (s > 0).mean() * 100) if "PAXQFD" in sub else np.nan,
    }).round(1)
    res.index = res.index.astype(int)
    return res.reset_index().rename(columns={"PAXDAYD": "dia_de_registro"})


def metricas_persona(dias: pd.DataFrame, cohorte: pd.DataFrame) -> pd.DataFrame:
    validos = dias[dias["VALIDO"] & dias["SEQN"].isin(cohorte["SEQN"])].copy()
    validos["FINDE"] = validos["PAXDAYWD"].isin([1, 7]) if "PAXDAYWD" in validos else False
    g = validos.groupby("SEQN")
    m = pd.DataFrame({
        "mims_dia_media": g["PAXMTSD"].mean(),
        "mims_dia_de": g["PAXMTSD"].std(),
        "vigilia_min_media": g["PAXWWMD"].mean(),
        "sueno_min_media": g["PAXSWMD"].mean(),
        "no_uso_min_media": g["PAXNWMD"].mean(),
        "dias_finde_validos": g["FINDE"].sum(),
    })
    m["mims_dia_cv"] = m["mims_dia_de"] / m["mims_dia_media"]
    res = cohorte.merge(m, left_on="SEQN", right_index=True, how="left")
    res["ESTADO"] = res["MORTSTAT"].map(ESTADO)
    res["GRUPO_EDAD"] = grupo_edad(res["RIDAGEYR"])
    res["TERCIL_MIMS"] = pd.qcut(res["mims_dia_media"], 3, labels=["T1 (menor)", "T2", "T3 (mayor)"])
    res["AÑOS_SEGUIMIENTO"] = res["PERMTH_EXM"] / 12
    return res


def tabla_descriptiva(m: pd.DataFrame) -> pd.DataFrame:
    grupos = {"Vivo": m[m["ESTADO"] == "Vivo"], "Fallecido": m[m["ESTADO"] == "Fallecido"], "Total": m}
    filas: list[dict] = []

    def continua(nombre: str, col: str, dec: int = 1) -> None:
        fila = {"variable": nombre, "categoria": "media (DE); mediana [RIC]"}
        for g, d in grupos.items():
            s = d[col].dropna().astype(float)
            fila[g] = (f"{s.mean():.{dec}f} ({s.std():.{dec}f}); {s.median():.{dec}f} "
                       f"[{s.quantile(.25):.{dec}f}-{s.quantile(.75):.{dec}f}]") if len(s) else ""
        filas.append(fila)

    def categorica(nombre: str, col: str, codigos: dict) -> None:
        for cod, etiqueta in codigos.items():
            fila = {"variable": nombre, "categoria": etiqueta}
            for g, d in grupos.items():
                fila[g] = f"{int((d[col] == cod).sum())} ({100 * (d[col] == cod).mean():.1f} %)" if len(d) else ""
            filas.append(fila)
        fila = {"variable": nombre, "categoria": "Faltante"}
        for g, d in grupos.items():
            fila[g] = f"{int(d[col].isna().sum())} ({100 * d[col].isna().mean():.1f} %)" if len(d) else ""
        filas.append(fila)

    filas.append({"variable": "n", "categoria": "", **{g: str(len(d)) for g, d in grupos.items()}})
    categorica("Ciclo", "CICLO", {"G": "2011-2012", "H": "2013-2014"})
    continua("Edad (años)", "RIDAGEYR")
    categorica("Sexo", "RIAGENDR", dic.buscar("DEMO", "RIAGENDR").codigos)
    categorica("Raza y origen", "RIDRETH3", dic.buscar("DEMO", "RIDRETH3").codigos)
    categorica("Nivel educativo", "DMDEDUC2", dic.buscar("DEMO", "DMDEDUC2").codigos)
    continua("Razón ingreso/pobreza", "INDFMPIR", 2)
    continua("Días válidos", "DIAS_VALIDOS")
    continua("MIMS diario medio", "mims_dia_media", 0)
    continua("Coeficiente de variación del MIMS diario", "mims_dia_cv", 3)
    continua("Minutos de vigilia por día", "vigilia_min_media", 0)
    continua("Minutos de sueño por día", "sueno_min_media", 0)
    continua("Minutos de no uso por día", "no_uso_min_media", 0)
    continua("Seguimiento desde el MEC (meses)", "PERMTH_EXM")
    return pd.DataFrame(filas)


# -------------------------------------------------------------------- series horarias
def horas_con_reloj(paxhr: pd.DataFrame, dias: pd.DataFrame, seqn: pd.Series) -> pd.DataFrame:
    """Une PAXHR con su día y deriva la hora de reloj y el MIMS por hora normalizado a 60 minutos válidos."""
    h = paxhr[paxhr["SEQN"].isin(seqn)].copy()
    anc = dias[["SEQN", "PAXDAYD", "PAXMSTD", "PAXSSNDP", "VALIDO"]].rename(columns={"PAXDAYD": "PAXDAYH"})
    h = h.merge(anc, on=["SEQN", "PAXDAYH"], how="left")
    segundos = a_segundos(h["PAXMSTD"]) + (h["PAXSSNHP"] - h["PAXSSNDP"]) / 80
    # El reloj del equipo pierde 1/80 s por minuto; 60 s de margen evitan asignar una hora a la anterior.
    h["HORA"] = (np.floor((segundos + 60) / 3600) % 24).astype("Int64")
    h["MIMS_HORA"] = np.where(h["PAXVMH"] > 0, h["PAXMTSH"] / h["PAXVMH"] * 60, np.nan)
    h["HORA_COMPLETA"] = h["PAXVMH"] == 60
    return h.sort_values(["SEQN", "PAXSSNHP"]).reset_index(drop=True)


def horas_por_persona(h: pd.DataFrame) -> pd.DataFrame:
    """Horas válidas y la racha más larga de horas completas consecutivas por persona."""
    cambio = (h["HORA_COMPLETA"] != h["HORA_COMPLETA"].shift()) | (h["SEQN"] != h["SEQN"].shift())
    racha_id = cambio.cumsum()
    rachas = h[h["HORA_COMPLETA"]].groupby(["SEQN", racha_id[h["HORA_COMPLETA"]]]).size()
    g = h.groupby("SEQN")
    res = pd.DataFrame({
        "horas_registradas": g.size(),
        "horas_completas": g["HORA_COMPLETA"].sum(),
        "horas_en_dias_validos": g["VALIDO"].sum(),
    })
    res["racha_max_horas_completas"] = rachas.groupby(level=0).max().reindex(res.index).fillna(0).astype(int)
    return res


def perfil_horario(h: pd.DataFrame, m: pd.DataFrame) -> pd.DataFrame:
    """MIMS medio por hora de reloj en días válidos; primero promedio por persona, luego entre personas."""
    sub = h[h["VALIDO"].fillna(False).astype(bool) & (h["PAXVMH"] >= 30) & h["HORA"].notna()]
    por_persona = sub.groupby(["SEQN", "HORA"])["MIMS_HORA"].mean().reset_index()
    por_persona = por_persona.merge(m[["SEQN", "ESTADO"]], on="SEQN", how="inner")
    filas = []
    for (estado, hora), s in por_persona.groupby(["ESTADO", "HORA"])["MIMS_HORA"]:
        n = s.count()
        ee = s.std() / np.sqrt(n) if n > 1 else np.nan
        filas.append({"estado": estado, "hora": int(hora), "personas": int(n), "mims_media": s.mean(),
                      "ic95_inf": s.mean() - 1.96 * ee, "ic95_sup": s.mean() + 1.96 * ee})
    return pd.DataFrame(filas).round(2)


# ------------------------------------------------------------------------ mortalidad
def kaplan_meier(tiempo: pd.Series, evento: pd.Series) -> pd.DataFrame:
    d = pd.DataFrame({"t": tiempo.astype(float), "e": evento.astype(int)}).dropna()
    tabla = d.groupby("t").agg(eventos=("e", "sum"), salidas=("e", "size")).sort_index()
    tabla["en_riesgo"] = len(d) - tabla["salidas"].cumsum().shift(fill_value=0)
    tabla["supervivencia"] = (1 - tabla["eventos"] / tabla["en_riesgo"]).cumprod()
    inicio = pd.DataFrame({"eventos": [0], "salidas": [0], "en_riesgo": [len(d)], "supervivencia": [1.0]}, index=[0.0])
    return pd.concat([inicio, tabla]).rename_axis("meses").reset_index()


def km_por_grupo(m: pd.DataFrame, col: str) -> pd.DataFrame:
    partes = []
    for nivel, sub in m.dropna(subset=[col]).groupby(col, observed=True):
        km = kaplan_meier(sub["PERMTH_EXM"], sub["MORTSTAT"])
        km.insert(0, "grupo", str(nivel))
        km.insert(0, "agrupacion", col)
        partes.append(km)
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()


def tasas(m: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for col, nombre in (("TERCIL_MIMS", "Tercil de MIMS diario"), ("GRUPO_EDAD", "Grupo de edad"),
                        ("RIAGENDR", "Sexo"), ("CICLO", "Ciclo")):
        for nivel, sub in m.groupby(col, observed=True):
            pa = sub["AÑOS_SEGUIMIENTO"].sum()
            muertes = int((sub["MORTSTAT"] == 1).sum())
            if col == "RIAGENDR":
                nivel = dic.buscar("DEMO", "RIAGENDR").codigos.get(int(nivel), nivel)
            if col == "CICLO":
                nivel = CICLOS.get(nivel, nivel)
            filas.append({"agrupacion": nombre, "grupo": str(nivel), "n": len(sub), "muertes": muertes,
                          "pct_muertes": round(100 * muertes / len(sub), 1), "personas_año": round(pa, 1),
                          "tasa_por_1000_pa": round(1000 * muertes / pa, 2) if pa > 0 else np.nan})
    return pd.DataFrame(filas)


def causas(m: pd.DataFrame) -> pd.DataFrame:
    codigos = dic.buscar("MORT", "UCOD_LEADING").codigos
    sub = m[m["MORTSTAT"] == 1]
    conteo = sub["UCOD_LEADING"].value_counts(dropna=False)
    filas = [{"codigo": "." if pd.isna(c) else int(c),
              "causa": "Sin causa publicada" if pd.isna(c) else codigos.get(int(c), "Código no documentado"),
              "muertes": int(n), "pct": round(100 * n / len(sub), 1)} for c, n in conteo.items()]
    return pd.DataFrame(filas)


# --------------------------------------------------------------------------- PAXMIN
def perfil_minuto(rutas: list[Path], max_filas: int, tam_bloque: int = 500_000) -> pd.DataFrame:
    """Recorre PAXMIN por bloques (los archivos pesan 7-9 GB) hasta max_filas por archivo."""
    filas = []
    for ruta in rutas:
        n = n_invalido = n_no_calculable = 0
        pred = pd.Series(dtype="int64")
        personas: set[int] = set()
        suma = suma2 = 0.0
        n_mims = 0
        maximo = -np.inf
        faltan: list[str] = []
        with pd.read_sas(ruta, format="xport", encoding="latin-1", chunksize=tam_bloque) as lector:
            for bloque in lector:
                bloque = limpiar_ceros_sas(bloque)
                if n == 0:
                    faltan = [v.nombre for v in dic.POR_ARCHIVO["PAXMIN"] if v.nombre not in bloque]
                n += len(bloque)
                personas.update(bloque["SEQN"].astype("int64").unique().tolist())
                n_invalido += int((bloque["PAXQFM"] > 0).sum())
                no_calc = np.isclose(bloque["PAXMTSM"], -0.01)
                n_no_calculable += int(no_calc.sum())
                validos = bloque.loc[~no_calc & (bloque["PAXQFM"] == 0), "PAXMTSM"].dropna()
                suma += float(validos.sum())
                suma2 += float((validos ** 2).sum())
                n_mims += len(validos)
                if len(validos):
                    maximo = max(maximo, float(validos.max()))
                pred = pred.add(bloque["PAXPREDM"].value_counts(dropna=False), fill_value=0)
                if n >= max_filas:
                    break
        media = suma / n_mims if n_mims else np.nan
        fila = {"archivo": ruta.stem, "filas_leidas": n, "personas": len(personas),
                "pct_minutos_con_bandera": round(100 * n_invalido / n, 3) if n else np.nan,
                "pct_mims_no_calculable": round(100 * n_no_calculable / n, 3) if n else np.nan,
                "mims_media_minutos_validos": round(media, 3),
                "mims_de_minutos_validos": round(np.sqrt(max(suma2 / n_mims - media ** 2, 0)), 3) if n_mims else np.nan,
                "mims_max": round(maximo, 3) if n_mims else np.nan,
                "columnas_documentadas_que_faltan": ", ".join(faltan)}
        etiquetas = dic.buscar("PAXMIN", "PAXPREDM").codigos
        for cod, cnt in pred.items():
            nombre = "Faltante" if pd.isna(cod) else etiquetas.get(int(cod), f"código {cod}")
            fila[f"pct_{nombre}"] = round(100 * cnt / n, 2)
        filas.append(fila)
    return pd.DataFrame(filas)


# --------------------------------------------------------------------------- figuras
def figuras(pob: pd.DataFrame, dias: pd.DataFrame, uso: pd.DataFrame, m: pd.DataFrame, perfil_h: pd.DataFrame,
            km: pd.DataFrame, coh: dict, dir_fig: Path) -> list[tuple[str, str]]:
    hechas: list[tuple[str, str]] = []

    # 1. Días válidos por persona antes del filtro de días.
    n_val = dias[dias["SEQN"].isin(pob["SEQN"])].groupby("SEQN")["VALIDO"].sum()
    n_val = n_val.reindex(pob["SEQN"], fill_value=0)
    conteo = n_val.value_counts().reindex(range(0, 10), fill_value=0)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(conteo.index, conteo.values, color=COLOR_UNICO, width=0.8)
    ax.axvline(coh["min_dias_validos"] - 0.5, color=COLOR_TEXTO, linestyle="--", linewidth=1)
    ax.text(coh["min_dias_validos"] - 0.4, conteo.max() * 0.95, f"mínimo = {coh['min_dias_validos']}",
            fontsize=8, color=COLOR_TEXTO)
    estilo_ejes(ax, "Días válidos por persona (edad de la cohorte, con acelerómetro)", "Días válidos", "Personas")
    ax.set_xticks(range(0, 10))
    guardar(fig, dir_fig / "01_dias_validos.png")
    hechas.append(("01_dias_validos.png", "Días válidos por persona antes de aplicar el mínimo de días"))

    # 2. Uso del equipo según el día de registro.
    fig, ax = plt.subplots(figsize=(7, 4))
    for (col, nombre), color in zip((("vigilia", "Vigilia"), ("sueno", "Sueño"), ("no_uso", "No uso")), COLORES_SERIES):
        ax.plot(uso["dia_de_registro"], uso[col], color=color, linewidth=2, marker="o", markersize=5, label=nombre)
        etiquetar_final(ax, uso["dia_de_registro"].iloc[-1], uso[col].iloc[-1], nombre, color)
    estilo_ejes(ax, "Minutos medios por día según el día de registro", "Día de registro", "Minutos")
    ax.set_xticks(uso["dia_de_registro"])
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    guardar(fig, dir_fig / "02_uso_por_dia.png")
    hechas.append(("02_uso_por_dia.png", "Vigilia, sueño y no uso por día de registro (el primero y el último son parciales)"))

    # 3. Distribución del MIMS diario medio por estado vital.
    fig, ax = plt.subplots(figsize=(7, 4))
    bins = np.histogram_bin_edges(m["mims_dia_media"].dropna(), bins=40)
    for estado, color in COLOR_ESTADO.items():
        s = m.loc[m["ESTADO"] == estado, "mims_dia_media"].dropna()
        if len(s):
            ax.hist(s, bins=bins, density=True, histtype="step", linewidth=2, color=color, label=f"{estado} (n = {len(s)})")
    estilo_ejes(ax, "MIMS diario medio por persona, según estado vital", "MIMS por día", "Densidad")
    ax.legend(frameon=False, fontsize=8)
    guardar(fig, dir_fig / "03_mims_por_estado.png")
    hechas.append(("03_mims_por_estado.png", "Distribución del MIMS diario medio en vivos y fallecidos"))

    # 4. Perfil horario por estado vital.
    if not perfil_h.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        for estado, color in COLOR_ESTADO.items():
            p = perfil_h[perfil_h["estado"] == estado].sort_values("hora")
            if p.empty:
                continue
            ax.fill_between(p["hora"], p["ic95_inf"], p["ic95_sup"], color=color, alpha=0.18, linewidth=0)
            ax.plot(p["hora"], p["mims_media"], color=color, linewidth=2, label=estado)
            etiquetar_final(ax, p["hora"].iloc[-1], p["mims_media"].iloc[-1], estado, color)
        estilo_ejes(ax, "MIMS por hora de reloj en días válidos (media e IC 95 %)", "Hora del día", "MIMS por hora")
        ax.set_xticks(range(0, 24, 2))
        ax.legend(frameon=False, fontsize=8, loc="upper left")
        guardar(fig, dir_fig / "04_perfil_horario.png")
        hechas.append(("04_perfil_horario.png", "Perfil de actividad a lo largo del día en vivos y fallecidos"))

    # 5 y 6. Kaplan-Meier crudo.
    for numero, col, titulo in (("05", "TERCIL_MIMS", "tercil de MIMS diario"), ("06", "GRUPO_EDAD", "grupo de edad")):
        sub = km[km["agrupacion"] == col]
        if sub.empty:
            continue
        fig, ax = plt.subplots(figsize=(7, 4))
        for (grupo, k), color in zip(sub.groupby("grupo", sort=True), COLORES_SERIES):
            ax.step(k["meses"], k["supervivencia"], where="post", color=color, linewidth=2, label=grupo)
            etiquetar_final(ax, k["meses"].iloc[-1], k["supervivencia"].iloc[-1], grupo, color)
        estilo_ejes(ax, f"Supervivencia cruda (Kaplan-Meier) por {titulo}", "Meses desde el examen MEC", "Supervivencia")
        ax.legend(frameon=False, fontsize=8, loc="lower left")
        guardar(fig, dir_fig / f"{numero}_km_{col.lower()}.png")
        hechas.append((f"{numero}_km_{col.lower()}.png", f"Kaplan-Meier crudo por {titulo}"))

    # 7. Seguimiento por estado vital.
    fig, ax = plt.subplots(figsize=(7, 4))
    bins = np.histogram_bin_edges(m["PERMTH_EXM"].dropna(), bins=30)
    for estado, color in COLOR_ESTADO.items():
        s = m.loc[m["ESTADO"] == estado, "PERMTH_EXM"].dropna()
        if len(s):
            ax.hist(s, bins=bins, histtype="step", linewidth=2, color=color, label=f"{estado} (n = {len(s)})")
    estilo_ejes(ax, "Meses de seguimiento desde el examen MEC", "Meses", "Personas")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    guardar(fig, dir_fig / "07_seguimiento.png")
    hechas.append(("07_seguimiento.png", "Tiempo de seguimiento: hasta la muerte o hasta el cierre"))

    # 8. MIMS diario por día de la semana en días válidos de la cohorte.
    sub = dias[dias["VALIDO"] & dias["SEQN"].isin(m["SEQN"])]
    if "PAXDAYWD" in sub and not sub.empty:
        g = sub.groupby("PAXDAYWD")["PAXMTSD"]
        media, ee = g.mean(), g.std() / np.sqrt(g.count())
        fig, ax = plt.subplots(figsize=(7, 4))
        etiquetas = [dic.SEMANA[int(d)][:3] for d in media.index]
        ax.bar(range(len(media)), media.values, yerr=1.96 * ee.values, color=COLOR_UNICO, width=0.7,
               error_kw={"ecolor": COLOR_TEXTO, "elinewidth": 1, "capsize": 3})
        ax.set_xticks(range(len(media)), etiquetas)
        estilo_ejes(ax, "MIMS diario medio por día de la semana (días válidos)", "Día", "MIMS por día")
        guardar(fig, dir_fig / "08_mims_semana.png")
        hechas.append(("08_mims_semana.png", "Actividad diaria según el día de la semana"))
    return hechas


# ------------------------------------------------------------------------------ main
def main() -> None:
    parser = argparse.ArgumentParser(description="Análisis exploratorio de NHANES 2011-2014 y mortalidad (paso 2).")
    parser.add_argument("--config", default=None)
    parser.add_argument("--minuto", action="store_true", help="Perfila también PAXMIN_G y PAXMIN_H si están descargados.")
    parser.add_argument("--max-filas-minuto", type=int, default=5_000_000,
                        help="Filas de PAXMIN que se leen por archivo (por defecto 5 millones).")
    args = parser.parse_args()

    cfg = cargar_config(args.config)
    coh = cfg["cohorte"]
    dir_out: Path = cfg["rutas"]["reportes"] / "exploratorio"
    dir_fig = dir_out / "figuras"
    dir_out.mkdir(parents=True, exist_ok=True)

    print("Leyendo archivos...")
    t = cargar_todo(cfg)

    print("Estructura y dominio de las variables...")
    # COV es una tabla derivada (covariables.py), no un archivo del CDC: no se valida contra el diccionario.
    crudos = {k: v for k, v in t.items() if k != "COV"}
    columnas = chequeo_columnas(crudos)
    perfil = perfil_variables(crudos)
    frec = frecuencias(crudos)

    print("Cohorte y métricas por persona...")
    cohorte, _ = construir_cohorte(t, coh)
    pob = poblacion_con_pam(t, coh)
    dias = dias_con_validez(t["PAXDAY"], coh)
    uso = uso_por_dia(dias, pob["SEQN"])
    m = metricas_persona(dias, cohorte)
    descr = tabla_descriptiva(m)

    print("Series horarias...")
    h = horas_con_reloj(t["PAXHR"], dias, m["SEQN"])
    hp = horas_por_persona(h)
    m = m.merge(hp, left_on="SEQN", right_index=True, how="left")
    perfil_h = perfil_horario(h, m)
    resumen_horas = hp.describe(percentiles=[0.05, 0.25, 0.5, 0.75]).T.round(1).reset_index(names="medida")

    print("Mortalidad...")
    km = pd.concat([km_por_grupo(m, "TERCIL_MIMS"), km_por_grupo(m, "GRUPO_EDAD")], ignore_index=True)
    tas = tasas(m)
    cau = causas(m)

    minuto = pd.DataFrame()
    if args.minuto:
        rutas = [cfg["rutas"]["raw"] / f"PAXMIN_{c}.xpt" for c in CICLOS]
        presentes = [r for r in rutas if r.exists()]
        if presentes:
            print(f"Perfilando PAXMIN ({args.max_filas_minuto:,} filas por archivo)...")
            minuto = perfil_minuto(presentes, args.max_filas_minuto)
        else:
            print("No se encontraron archivos PAXMIN; ejecute 01_descargar_datos.py --minuto.")

    print("Figuras...")
    figs = figuras(pob, dias, uso, m, perfil_h, km, coh, dir_fig)

    columnas.to_csv(dir_out / "columnas.csv", index=False)
    perfil.to_csv(dir_out / "perfil_variables.csv", index=False)
    frec.to_csv(dir_out / "frecuencias.csv", index=False)
    descr.to_csv(dir_out / "descriptiva.csv", index=False)
    uso.to_csv(dir_out / "uso_por_dia.csv", index=False)
    hp.reset_index().to_csv(dir_out / "horas_por_persona.csv", index=False)
    perfil_h.to_csv(dir_out / "perfil_horario.csv", index=False)
    tas.to_csv(dir_out / "tasas.csv", index=False)
    km.to_csv(dir_out / "kaplan_meier.csv", index=False)
    if not minuto.empty:
        minuto.to_csv(dir_out / "minuto.csv", index=False)

    dir_proc: Path = cfg["rutas"]["processed"]
    dir_proc.mkdir(parents=True, exist_ok=True)
    m_guardar = m.copy()
    for c in ("ESTADO", "GRUPO_EDAD", "TERCIL_MIMS"):
        m_guardar[c] = m_guardar[c].astype("string")
    m_guardar.to_parquet(dir_proc / "metricas_persona_paso2.parquet", index=False)

    fuera = perfil[perfil["fuera_de_dominio"].fillna(0).astype(int) > 0][
        ["archivo", "ciclo", "variable", "n", "fuera_de_dominio", "min", "max"]]
    no_doc = frec[frec["etiqueta"] == "Código no documentado"]
    n_muertes = int((m["MORTSTAT"] == 1).sum())
    md = [
        "# Análisis exploratorio: NHANES 2011-2014 y mortalidad vinculada (2019)",
        "",
        f"Cohorte del paso 1: n = {len(m)}, muertes = {n_muertes}. Criterios: edad {coh['edad_min']}-{coh['edad_max']}, "
        f"regla `{coh['regla_dia_valido']}`, mínimo {coh['min_dias_validos']} días válidos, "
        f"solo días completos = {coh['solo_dias_completos']}.",
        "",
        "Análisis descriptivo sin pesos muestrales ni ajuste por covariables. Diccionario de variables en "
        "`docs/diccionario_variables.md`.",
        "",
        "## 1. Columnas de cada archivo frente al diccionario",
        a_markdown(columnas),
        "",
        "## 2. Valores fuera del dominio documentado",
        a_markdown(fuera) if not fuera.empty else "Ninguna variable documentada tiene valores fuera de su dominio.",
        "",
        "Códigos no documentados en variables categóricas:",
        "",
        a_markdown(no_doc[["archivo", "ciclo", "variable", "codigo", "n"]]) if not no_doc.empty else "Ninguno.",
        "",
        "Perfil completo de cada variable en `perfil_variables.csv` y frecuencias en `frecuencias.csv`.",
        "",
        "## 3. Uso del acelerómetro según el día de registro (rango de edad de la cohorte, con PAM)",
        a_markdown(uso),
        "",
        "## 4. Cohorte por estado vital",
        a_markdown(descr),
        "",
        "## 5. Horas disponibles por persona (insumo para τ con AR(1))",
        a_markdown(resumen_horas),
        "",
        "`racha_max_horas_completas` es la secuencia más larga de horas consecutivas con 60 minutos válidos.",
        "",
        "## 6. Mortalidad",
        "",
        "Causa básica de muerte (UCOD_LEADING):",
        "",
        a_markdown(cau),
        "",
        "Tasas crudas:",
        "",
        a_markdown(tas),
        "",
    ]
    if not minuto.empty:
        md += ["## 7. Perfil de PAXMIN (lectura parcial)", a_markdown(minuto), ""]
    md += ["## Figuras", ""]
    for archivo, texto in figs:
        md += [f"### {texto}", "", f"![{texto}](figuras/{archivo})", ""]
    md += [
        "Notas:",
        "- El MIMS por hora se normaliza a 60 minutos válidos (PAXMTSH / PAXVMH × 60) y se usan horas con al menos 30.",
        "- La hora de reloj de PAXHR se deriva de PAXMSTD y de la diferencia de muestras con el inicio del día.",
        "- Las tasas y curvas son crudas; no sustituyen los modelos de Cox de la escalera M0-M5.",
    ]
    (dir_out / "exploratorio.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nInforme en {dir_out / 'exploratorio.md'}")


if __name__ == "__main__":
    main()
