"""Covariables de la referencia (Leroux et al., 2024, MSSE 56(10):1926-1934; ADR-0006).

Construye, a partir de DEMO y de los cuestionarios y el examen de NHANES 2011-2014, las
covariables que usa la referencia y marca a quién le falta alguna. La referencia excluye a quien
respondió «no sabe» o «se negó» en cualquier variable autorreportada, salvo el alcohol, que
conserva una categoría «faltante». Con estas reglas la cohorte reproduce exactamente las 87
exclusiones del artículo (ADR-0005).

Códigos de NHANES usados (documentación de cada archivo, ciclos G y H):
  DMDEDUC2  1-2 menos que secundaria, 3 secundaria, 4-5 más que secundaria; 7 y 9 faltante
  BMXBMI    índice de masa corporal (kg/m2)
  DIQ010    diabetes diagnosticada: 1 sí, 2 no, 3 limítrofe (cuenta como no); 7 y 9 faltante
  MCQ160B   insuficiencia cardíaca; MCQ160C enfermedad coronaria; MCQ160E infarto;
  MCQ160F   accidente cerebrovascular; MCQ220 cáncer. 1 sí, 2 no; 7 y 9 faltante
  SMQ020    al menos 100 cigarrillos en la vida: 1 sí, 2 no; SMQ040 fuma ahora: 1-2 sí, 3 no
  ALQ101    al menos 12 tragos en un año; ALQ110 al menos 12 tragos en la vida;
  ALQ120Q/U frecuencia de consumo en los últimos 12 meses y su unidad (1 semana, 2 mes, 3 año);
  ALQ130    tragos promedio por día de consumo
  PFQ054    necesita equipo especial para caminar: 1 sí, 2 no; 7 y 9 faltante
  PFQ061B   dificultad para caminar un cuarto de milla; PFQ061C para subir 10 escalones:
            1 ninguna, 2 alguna, 3 mucha, 4 no puede, 5 no lo hace; 7 y 9 faltante.
            Problema de movilidad (referencia): PFQ054 = 1, o PFQ061B o PFQ061C en 2-5 («no lo hace»
            cuenta como dificultad, como en rnhanesdata). Quien el cuestionario no interroga (salto
            por edad y sin limitaciones) no tiene problema. Verificación: prevalencia ponderada 23,8 %,
            igual a la tabla 1 de la referencia (870 de 3653).
  HUQ010    salud general: 1 excelente a 5 mala; 7 y 9 faltante
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from linea1.data.lectura import leer_xpt

ARCHIVOS_COVARIABLES = ("BMX", "DIQ", "MCQ", "SMQ", "ALQ", "PFQ", "HUQ")
COLUMNAS_FUENTE = {
    "BMX": ["BMXBMI"],
    "DIQ": ["DIQ010"],
    "MCQ": ["MCQ160B", "MCQ160C", "MCQ160E", "MCQ160F", "MCQ220"],
    "SMQ": ["SMQ020", "SMQ040"],
    "ALQ": ["ALQ101", "ALQ110", "ALQ120Q", "ALQ120U", "ALQ130"],
    "PFQ": ["PFQ054", "PFQ061B", "PFQ061C"],
    "HUQ": ["HUQ010"],
}
NO_SABE = (7, 9)                 # códigos de «se negó» y «no sabe» en preguntas categóricas
NO_SABE_CANTIDAD = (777, 999)    # mismos códigos en preguntas de cantidad (ALQ120Q, ALQ130)
# Semanas por unidad de ALQ120U (1 semana, 2 mes, 3 año).
SEMANAS_POR_UNIDAD = {1: 1.0, 2: 52.18 / 12, 3: 52.18}
# Límite semanal de consumo moderado (tragos por semana) según sexo (1 hombre, 2 mujer).
LIMITE_MODERADO = {1: 14.0, 2: 7.0}
# Covariables cuya ausencia excluye al participante (el alcohol no: tiene categoría «faltante»).
REQUERIDAS = ["EDUCACION", "IMC", "DIABETES", "ICC", "ENF_CORONARIA", "INFARTO", "ACV", "CANCER",
              "TABAQUISMO", "SALUD_GENERAL", "PROBLEMA_MOVILIDAD"]


def _limpio(s: pd.Series, codigos: tuple[int, ...] = NO_SABE) -> pd.Series:
    """Convierte los códigos de «no sabe» y «se negó» en faltante."""
    return s.where(~s.isin(codigos))


def _si_no(s: pd.Series) -> pd.Series:
    """1 sí, 2 no; cualquier otro valor es faltante. Devuelve 1, 0 o NaN."""
    return _limpio(s).map({1: 1.0, 2: 0.0})


def derivar_covariables(base: pd.DataFrame) -> pd.DataFrame:
    """Deriva las covariables de la referencia a partir de las columnas crudas de NHANES.

    `base` tiene una fila por SEQN con las columnas de DEMO y de COLUMNAS_FUENTE (pueden faltar
    valores). Devuelve SEQN, las covariables derivadas y COVARIABLES_COMPLETAS.
    """
    b = base
    out = pd.DataFrame({"SEQN": b["SEQN"].astype("int64")})
    out["EDAD"] = b["RIDAGEYR"].astype(float)
    out["MUJER"] = (b["RIAGENDR"] == 2).astype(float)
    out["RAZA"] = b["RIDRETH3"].map({1: "Mexicano-americano", 2: "Otro hispano", 3: "Blanco no hispano",
                                      4: "Negro no hispano", 6: "Asiático no hispano", 7: "Otra"})
    educ = _limpio(b["DMDEDUC2"])
    out["EDUCACION"] = educ.map({1: "Menos que secundaria", 2: "Menos que secundaria",
                                 3: "Secundaria", 4: "Más que secundaria", 5: "Más que secundaria"})
    out["IMC"] = b["BMXBMI"].astype(float)
    out["DIABETES"] = _limpio(b["DIQ010"]).map({1: 1.0, 2: 0.0, 3: 0.0})
    out["ICC"] = _si_no(b["MCQ160B"])
    out["ENF_CORONARIA"] = _si_no(b["MCQ160C"])
    out["INFARTO"] = _si_no(b["MCQ160E"])
    out["ACV"] = _si_no(b["MCQ160F"])
    out["CANCER"] = _si_no(b["MCQ220"])

    fumo = _limpio(b["SMQ020"])
    ahora = _limpio(b["SMQ040"])
    tabaco = pd.Series(np.nan, index=b.index, dtype=object)
    tabaco[fumo == 2] = "Nunca"
    tabaco[(fumo == 1) & ahora.isin([1, 2])] = "Actual"
    tabaco[(fumo == 1) & (ahora == 3)] = "Exfumador"
    out["TABAQUISMO"] = tabaco

    out["ALCOHOL"] = categoria_alcohol(b)

    salud = _limpio(b["HUQ010"])
    out["SALUD_GENERAL"] = salud.map({1: "Excelente", 2: "Muy buena", 3: "Buena", 4: "Regular", 5: "Mala"})

    equipo, caminar, escalones = b["PFQ054"], b["PFQ061B"], b["PFQ061C"]
    con_dificultad = (equipo == 1) | caminar.isin([2, 3, 4, 5]) | escalones.isin([2, 3, 4, 5])
    no_sabe = equipo.isin(NO_SABE) | caminar.isin(NO_SABE) | escalones.isin(NO_SABE)
    movilidad = con_dificultad.astype(float)
    movilidad[no_sabe & ~con_dificultad] = np.nan
    out["PROBLEMA_MOVILIDAD"] = movilidad

    out["COVARIABLES_COMPLETAS"] = out[REQUERIDAS].notna().all(axis=1)
    return out


def categoria_alcohol(b: pd.DataFrame) -> pd.Series:
    """Nunca, exbebedor, moderado, excesivo o faltante (categorías de la referencia).

    Nunca: menos de 12 tragos en la vida (ALQ110 = 2, o ALQ101 = 2 y ALQ110 = 2). Exbebedor: alguna
    vez 12 o más tragos, pero 0 en los últimos 12 meses (ALQ120Q = 0). Moderado o excesivo según
    tragos por semana en los últimos 12 meses (≤ 7 mujeres, ≤ 14 hombres). Lo demás, faltante.
    """
    a101, a110 = _limpio(b["ALQ101"]), _limpio(b["ALQ110"])
    frecuencia, unidad = _limpio(b["ALQ120Q"], NO_SABE_CANTIDAD), _limpio(b["ALQ120U"])
    tragos = _limpio(b["ALQ130"], NO_SABE_CANTIDAD)
    semanas = unidad.map(SEMANAS_POR_UNIDAD)
    por_semana = frecuencia / semanas * tragos.fillna(0)
    por_semana[frecuencia == 0] = 0.0
    limite = b["RIAGENDR"].map(LIMITE_MODERADO)

    cat = pd.Series("Faltante", index=b.index, dtype=object)
    alguna_vez = (a101 == 1) | (a110 == 1)
    cat[(a110 == 2) & ~(a101 == 1)] = "Nunca"
    cat[alguna_vez & (frecuencia == 0)] = "Exbebedor"
    conocido = por_semana.notna() & (frecuencia > 0) & tragos.notna()
    cat[conocido & (por_semana <= limite)] = "Moderado"
    cat[conocido & (por_semana > limite)] = "Excesivo"
    return cat


def cargar_covariables(cfg: dict, demo: pd.DataFrame) -> pd.DataFrame:
    """Lee los archivos de covariables de ambos ciclos, los une a DEMO y deriva las covariables."""
    raw: Path = cfg["rutas"]["raw"]
    interim: Path = cfg["rutas"]["interim"]
    base = demo.copy()
    for archivo in ARCHIVOS_COVARIABLES:
        partes = []
        for ciclo in sorted(demo["CICLO"].unique()):
            ruta = raw / f"{archivo}_{ciclo}.xpt"
            if not ruta.exists():
                raise FileNotFoundError(f"Falta {ruta}. Ejecute primero scripts/01_descargar_datos.py")
            df = leer_xpt(ruta, interim)
            partes.append(df[["SEQN"] + [c for c in COLUMNAS_FUENTE[archivo] if c in df.columns]])
        base = base.merge(pd.concat(partes, ignore_index=True), on="SEQN", how="left")
    for archivo, cols in COLUMNAS_FUENTE.items():
        for c in cols:
            if c not in base.columns:
                base[c] = np.nan
    return derivar_covariables(base)
