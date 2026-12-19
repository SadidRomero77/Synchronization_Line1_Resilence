"""Revisión inicial de los datos del paso 1.

Produce, en reports/:
  - revision_inicial.md      resumen legible
  - inventario.csv           filas, columnas y participantes por archivo
  - embudo.csv               flujo de inclusión hasta la cohorte analítica
  - sensibilidad.csv         n y muertes según la regla de día válido y el mínimo de días
  - faltantes.csv            porcentaje de faltantes en la cohorte analítica
y en data/processed/cohorte_paso1.parquet la cohorte resultante (no se versiona).
"""

from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path

import pandas as pd

from linea1.config import cargar_config
from linea1.data.covariables import REQUERIDAS, cargar_covariables
from linea1.data.lectura import leer_mortalidad, leer_xpt

CICLOS = {"G": "2011-2012", "H": "2013-2014"}
COVARIABLES = ["RIAGENDR", "RIDAGEYR", "RIDRETH3", "DMDEDUC2", "INDFMPIR", "WTMEC2YR", "SDMVPSU", "SDMVSTRA"]
COLUMNAS_DERIVADAS = ["MUJER", "RAZA", "EDUCACION", "IMC", "DIABETES", "ICC", "ENF_CORONARIA", "INFARTO",
                      "ACV", "CANCER", "TABAQUISMO", "ALCOHOL", "SALUD_GENERAL", "PROBLEMA_MOVILIDAD"]
REGLAS_DIA = ("vigilia_600", "uso_1368", "uso_1368_con_desconocido")


def cargar_todo(cfg: dict) -> dict[str, pd.DataFrame]:
    """Lee y apila por ciclo DEMO, PAXHD, PAXDAY, PAXHR y mortalidad."""
    raw: Path = cfg["rutas"]["raw"]
    interim: Path = cfg["rutas"]["interim"]
    tablas: dict[str, list[pd.DataFrame]] = {"DEMO": [], "PAXHD": [], "PAXDAY": [], "PAXHR": [], "MORT": []}

    for ciclo in CICLOS:
        for base in ("DEMO", "PAXHD", "PAXDAY", "PAXHR"):
            ruta = raw / f"{base}_{ciclo}.xpt"
            if not ruta.exists():
                raise FileNotFoundError(f"Falta {ruta}. Ejecute primero scripts/01_descargar_datos.py")
            df = leer_xpt(ruta, interim)
            df["CICLO"] = ciclo
            tablas[base].append(df)
        url_mort = cfg["fuentes"]["mortalidad"][ciclo]
        ruta_mort = raw / url_mort.rsplit("/", 1)[-1]
        if not ruta_mort.exists():
            raise FileNotFoundError(f"Falta {ruta_mort}. Ejecute primero scripts/01_descargar_datos.py")
        tablas["MORT"].append(leer_mortalidad(ruta_mort, ciclo))

    t = {k: pd.concat(v, ignore_index=True) for k, v in tablas.items()}
    if cfg["cohorte"].get("excluir_covariables_faltantes", False):
        t["COV"] = cargar_covariables(cfg, t["DEMO"])
    return t


def marcar_dias_validos(paxday: pd.DataFrame, regla: str, solo_completos: bool) -> pd.Series:
    """Devuelve una serie booleana: True si el día cumple la regla de validez."""
    if regla == "vigilia_600":
        valido = paxday["PAXWWMD"] >= 600
    elif regla == "uso_1368":
        valido = (paxday["PAXWWMD"] + paxday["PAXSWMD"]) >= 1368
    elif regla == "uso_1368_con_desconocido":
        # Regla de la referencia (ADR-0005): al menos 95 % de uso estimado, contando como uso los
        # minutos de estado desconocido. PAXWWMD, PAXSWMD y PAXUMD cuentan solo minutos sin
        # bandera de calidad, así que los minutos con bandera no suman uso.
        valido = (paxday["PAXWWMD"] + paxday["PAXSWMD"] + paxday["PAXUMD"]) >= 1368
    else:
        raise ValueError(f"Regla de día válido desconocida: {regla}")
    if solo_completos:
        valido &= paxday["PAXTMD"] >= 1440
    return valido


def dias_validos_por_persona(paxday: pd.DataFrame, regla: str, solo_completos: bool) -> pd.Series:
    valido = marcar_dias_validos(paxday, regla, solo_completos)
    return valido.groupby(paxday["SEQN"]).sum().astype(int)


def construir_cohorte(t: dict[str, pd.DataFrame], coh: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aplica los criterios en orden y devuelve (cohorte, embudo)."""
    demo, paxhd, paxday, mort = t["DEMO"], t["PAXHD"], t["PAXDAY"], t["MORT"]
    pasos: list[tuple[str, pd.DataFrame]] = []

    d = demo.copy()
    pasos.append(("Registros en DEMO (ambos ciclos)", d))
    d = d[d["RIDSTATR"] == 2]
    pasos.append(("Entrevistados y examinados en el MEC (RIDSTATR = 2)", d))
    d = d[d["RIDAGEYR"].between(coh["edad_min"], coh["edad_max"])]
    pasos.append((f"Edad {coh['edad_min']}-{coh['edad_max']} (RIDAGEYR)", d))

    con_pam = set(paxhd.loc[paxhd["PAXSTS"] == 1, "SEQN"])
    d = d[d["SEQN"].isin(con_pam)]
    pasos.append(("Con datos del acelerómetro (PAXSTS = 1)", d))

    n_validos = dias_validos_por_persona(paxday, coh["regla_dia_valido"], coh["solo_dias_completos"])
    d = d.merge(n_validos.rename("DIAS_VALIDOS"), left_on="SEQN", right_index=True, how="left")
    d["DIAS_VALIDOS"] = d["DIAS_VALIDOS"].fillna(0).astype(int)
    d = d[d["DIAS_VALIDOS"] >= coh["min_dias_validos"]]
    etiqueta = f"Con al menos {coh['min_dias_validos']} días válidos ({coh['regla_dia_valido']}"
    etiqueta += ", solo días completos)" if coh["solo_dias_completos"] else ")"
    pasos.append((etiqueta, d))

    # DIABETES e HYPERTEN del archivo de mortalidad son causas múltiples de muerte; se renombran para no
    # confundirlas con las covariables clínicas del mismo nombre.
    mort_ren = mort.drop(columns="CICLO").rename(columns={"DIABETES": "DIABETES_CAUSA_MUERTE",
                                                          "HYPERTEN": "HYPERTEN_CAUSA_MUERTE"})
    d = d.merge(mort_ren, on="SEQN", how="left")
    d = d[d["ELIGSTAT"] == 1]
    pasos.append(("Elegibles para la vinculación de mortalidad (ELIGSTAT = 1)", d))
    d = d[d["PERMTH_EXM"].notna() & d["MORTSTAT"].notna()]
    pasos.append(("Con estado vital y meses de seguimiento desde el MEC", d))

    if coh.get("excluir_covariables_faltantes", False):
        d = d.merge(t["COV"].drop(columns=["EDAD"]), on="SEQN", how="left")
        d = d[d["COVARIABLES_COMPLETAS"].fillna(False).astype(bool)]
        pasos.append(("Con covariables completas (" + ", ".join(REQUERIDAS) + ")", d))

    d = marcar_evento(d, coh.get("causas_censuradas", []))

    embudo = pd.DataFrame(
        {
            "paso": [p for p, _ in pasos],
            "n": [len(x) for _, x in pasos],
            "muertes": [int((x["MORTSTAT"] == 1).sum()) if "MORTSTAT" in x else pd.NA for _, x in pasos],
        }
    )
    causas = set(coh.get("causas_censuradas", []))
    embudo["eventos"] = [
        int(((x["MORTSTAT"] == 1) & ~x["UCOD_LEADING"].isin(causas)).sum()) if "MORTSTAT" in x else pd.NA
        for _, x in pasos
    ]
    embudo["excluidos"] = (-embudo["n"].diff()).fillna(0).astype(int)
    return d.reset_index(drop=True), embudo


def marcar_evento(d: pd.DataFrame, causas_censuradas: list[int]) -> pd.DataFrame:
    """Agrega EVENTO (1 muerte que cuenta, 0 censura) y TIEMPO_MESES (PERMTH_EXM).

    Las muertes cuya causa básica (UCOD_LEADING) está en `causas_censuradas` se tratan como
    censura en el mes de la muerte. La referencia censura las muertes accidentales (código 4).
    """
    d = d.copy()
    censurada = d["UCOD_LEADING"].isin(causas_censuradas)
    d["EVENTO"] = ((d["MORTSTAT"] == 1) & ~censurada).astype(int)
    d["TIEMPO_MESES"] = d["PERMTH_EXM"].astype(float)
    return d


def tabla_sensibilidad(t: dict[str, pd.DataFrame], coh: dict) -> pd.DataFrame:
    """Recalcula la cohorte variando la regla de día válido, el mínimo de días y los días completos."""
    filas = []
    for regla, min_dias, completos in product(REGLAS_DIA, range(1, 8), (False, True)):
        c = dict(coh, regla_dia_valido=regla, min_dias_validos=min_dias, solo_dias_completos=completos)
        cohorte, _ = construir_cohorte(t, c)
        filas.append(
            {
                "regla_dia_valido": regla,
                "min_dias_validos": min_dias,
                "solo_dias_completos": completos,
                "n": len(cohorte),
                "muertes": int((cohorte["MORTSTAT"] == 1).sum()),
                "eventos": int(cohorte["EVENTO"].sum()),
            }
        )
    return pd.DataFrame(filas)


def inventario(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    filas = []
    for nombre, df in t.items():
        if nombre == "COV":  # tabla derivada, no un archivo del CDC
            continue
        for ciclo, sub in df.groupby("CICLO"):
            filas.append(
                {
                    "archivo": f"{nombre}_{ciclo}" if nombre != "MORT" else f"MORT_{CICLOS[ciclo]}",
                    "filas": len(sub),
                    "columnas": sub.shape[1] - 1,
                    "participantes": sub["SEQN"].nunique(),
                }
            )
    return pd.DataFrame(filas)


def chequeo_union_mortalidad(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Verifica que el SEQN del archivo de mortalidad coincide con el de DEMO en cada ciclo."""
    filas = []
    for ciclo in CICLOS:
        seqn_demo = set(t["DEMO"].loc[t["DEMO"]["CICLO"] == ciclo, "SEQN"])
        seqn_mort = set(t["MORT"].loc[t["MORT"]["CICLO"] == ciclo, "SEQN"])
        filas.append(
            {
                "ciclo": CICLOS[ciclo],
                "seqn_demo": len(seqn_demo),
                "seqn_mortalidad": len(seqn_mort),
                "en_ambos": len(seqn_demo & seqn_mort),
                "pct_demo_con_registro_mortalidad": round(100 * len(seqn_demo & seqn_mort) / len(seqn_demo), 2),
            }
        )
    return pd.DataFrame(filas)


def faltantes(cohorte: pd.DataFrame, paxday: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c in COVARIABLES if c in cohorte.columns]
    tabla = cohorte[cols].isna().mean().mul(100).round(2).rename("pct_faltante").to_frame()
    # Códigos 7 (rechazó) y 9 (no sabe) de escolaridad cuentan como faltantes para el análisis.
    if "DMDEDUC2" in cohorte:
        no_valido = cohorte["DMDEDUC2"].isin([7, 9]) | cohorte["DMDEDUC2"].isna()
        tabla.loc["DMDEDUC2 (incluye 7 y 9)", "pct_faltante"] = round(100 * no_valido.mean(), 2)
    dias = paxday[paxday["SEQN"].isin(cohorte["SEQN"])]
    tabla.loc["PAXMTSD (días de la cohorte)", "pct_faltante"] = round(100 * dias["PAXMTSD"].isna().mean(), 2)
    return tabla.reset_index(names="variable")


def resumen_seguimiento(cohorte: pd.DataFrame) -> pd.DataFrame:
    g = cohorte.groupby("CICLO")
    res = pd.DataFrame(
        {
            "n": g.size(),
            "muertes": g["MORTSTAT"].apply(lambda s: int((s == 1).sum())),
            "seguimiento_mediana_meses": g["PERMTH_EXM"].median(),
            "seguimiento_min_meses": g["PERMTH_EXM"].min(),
            "seguimiento_max_meses": g["PERMTH_EXM"].max(),
            "edad_media": g["RIDAGEYR"].mean().round(1),
            "pct_mujeres": g["RIAGENDR"].apply(lambda s: round(100 * (s == 2).mean(), 1)),
        }
    )
    res.index = [CICLOS[c] for c in res.index]
    total = pd.DataFrame(
        {
            "n": [len(cohorte)],
            "muertes": [int((cohorte["MORTSTAT"] == 1).sum())],
            "seguimiento_mediana_meses": [cohorte["PERMTH_EXM"].median()],
            "seguimiento_min_meses": [cohorte["PERMTH_EXM"].min()],
            "seguimiento_max_meses": [cohorte["PERMTH_EXM"].max()],
            "edad_media": [round(cohorte["RIDAGEYR"].mean(), 1)],
            "pct_mujeres": [round(100 * (cohorte["RIAGENDR"] == 2).mean(), 1)],
        },
        index=["Total"],
    )
    return pd.concat([res, total]).reset_index(names="ciclo")


def a_markdown(df: pd.DataFrame) -> str:
    """Tabla Markdown sin dependencias adicionales."""
    cols = [str(c) for c in df.columns]
    lineas = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    # itertuples conserva el tipo de cada columna (iterrows convierte los enteros en decimales).
    for fila in df.itertuples(index=False):
        lineas.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in fila) + " |")
    return "\n".join(lineas)


def main() -> None:
    parser = argparse.ArgumentParser(description="Revisión inicial de NHANES 2011-2014 y mortalidad.")
    parser.add_argument("--config", default=None)
    args = parser.parse_args()

    cfg = cargar_config(args.config)
    coh = cfg["cohorte"]
    ref = cfg["objetivo_referencia"]
    dir_rep: Path = cfg["rutas"]["reportes"]
    dir_rep.mkdir(parents=True, exist_ok=True)

    t = cargar_todo(cfg)

    union = chequeo_union_mortalidad(t)
    if (union["pct_demo_con_registro_mortalidad"] < 90).any():
        raise RuntimeError(
            "Menos del 90 % de los SEQN de DEMO aparecen en el archivo de mortalidad. "
            "Revise las posiciones de columna en lectura.COLUMNAS_MORTALIDAD.\n" + union.to_string()
        )

    inv = inventario(t)
    cohorte, embudo = construir_cohorte(t, coh)
    sens = tabla_sensibilidad(t, coh)
    sens["dif_n_vs_referencia"] = sens["n"] - ref["n"]
    sens["dif_eventos_vs_referencia"] = sens["eventos"] - ref["muertes"]
    sens = sens.sort_values(by=["dif_n_vs_referencia"], key=lambda s: s.abs()).reset_index(drop=True)
    falt = faltantes(cohorte, t["PAXDAY"])
    seg = resumen_seguimiento(cohorte)
    causas = (
        cohorte.loc[cohorte["MORTSTAT"] == 1, "UCOD_LEADING"]
        .value_counts(dropna=False)
        .rename_axis("UCOD_LEADING")
        .reset_index(name="muertes")
    )

    inv.to_csv(dir_rep / "inventario.csv", index=False)
    embudo.to_csv(dir_rep / "embudo.csv", index=False)
    sens.to_csv(dir_rep / "sensibilidad.csv", index=False)
    falt.to_csv(dir_rep / "faltantes.csv", index=False)

    dir_proc: Path = cfg["rutas"]["processed"]
    dir_proc.mkdir(parents=True, exist_ok=True)
    columnas_cohorte = ["SEQN", "CICLO", "DIAS_VALIDOS", "ELIGSTAT", "MORTSTAT", "UCOD_LEADING",
                        "PERMTH_INT", "PERMTH_EXM", "EVENTO", "TIEMPO_MESES"]
    columnas_cohorte += [c for c in COVARIABLES if c in cohorte.columns]
    columnas_cohorte += [c for c in cohorte.columns if c in COLUMNAS_DERIVADAS]
    cohorte[columnas_cohorte].to_parquet(dir_proc / "cohorte_paso1.parquet", index=False)

    md = [
        "# Revisión inicial de datos: NHANES 2011-2014 y mortalidad vinculada (2019)",
        "",
        f"Criterios aplicados: edad {coh['edad_min']}-{coh['edad_max']}, regla de día válido "
        f"`{coh['regla_dia_valido']}`, mínimo {coh['min_dias_validos']} días válidos, "
        f"solo días completos = {coh['solo_dias_completos']}, excluir covariables faltantes = "
        f"{coh.get('excluir_covariables_faltantes', False)}. Especificación: Leroux et al., 2024 "
        "(ADR-0005, ADR-0006).",
        "",
        f"Resultado: **n = {len(cohorte)}**, **muertes = {int((cohorte['MORTSTAT'] == 1).sum())}**, "
        f"**eventos = {int(cohorte['EVENTO'].sum())}** (muertes sin las causas censuradas "
        f"{coh.get('causas_censuradas', [])}; referencia: n = {ref['n']}, eventos = {ref['muertes']}).",
        "",
        "## Inventario de archivos",
        a_markdown(inv),
        "",
        "## Cruce DEMO con mortalidad",
        a_markdown(union),
        "",
        "## Embudo de inclusión",
        a_markdown(embudo),
        "",
        "## Seguimiento y composición de la cohorte",
        a_markdown(seg),
        "",
        "## Causa básica de muerte (UCOD_LEADING, código del NCHS)",
        a_markdown(causas),
        "",
        "## Faltantes en la cohorte (%)",
        a_markdown(falt),
        "",
        "## Sensibilidad de la cohorte a los criterios (10 combinaciones más cercanas a la referencia)",
        a_markdown(sens.head(10)),
        "",
        "Tabla completa en `reports/sensibilidad.csv`.",
        "",
        "Notas:",
        "- Al combinar dos ciclos, el peso del MEC para cuatro años es WTMEC2YR / 2.",
        "- RIDAGEYR está truncada en 80: el valor 80 agrupa a todos los de 80 años o más.",
    ]
    (dir_rep / "revision_inicial.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print("\n".join(md))
    print(f"\nReportes en {dir_rep}")


if __name__ == "__main__":
    main()
