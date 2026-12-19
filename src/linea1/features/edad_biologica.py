"""U06: edad biológica. PhenoAge sin PCR (Levine et al., 2018) y KDM (Klemera-Doubal). ADR-0009.

PhenoAge
--------
Coeficientes de Levine et al., Aging 2018;10(4):573-591, tabla 1, con los decimales del código de
referencia del paquete BioAge (Kwon y Belsky; R/phenoage_calc.R, rama `orig = TRUE`):

    xb = −19,90667 − 0,03359355·albúmina(g/L) + 0,009506491·creatinina(µmol/L)
         + 0,1953192·glucosa(mmol/L) + 0,09536762·ln PCR(mg/dL) − 0,01199984·linfocitos(%)
         + 0,02676401·VCM(fL) + 0,3306156·ADE(%) + 0,001868778·fosfatasa alcalina(U/L)
         + 0,05542406·leucocitos(1000/µL) + 0,08035356·edad(años)
    M  = 1 − exp(−1,51714·exp(xb) / 0,007692696)
    PhenoAge = ln(−0,0055305·ln(1 − M)) / 0,090165 + 141,50225

Como ln(1 − M) = −1,51714·exp(xb)/0,007692696, PhenoAge = xb / 0,090165 + constante: es lineal en xb.
NHANES 2011-2014 no publica PCR. Se fija ln PCR = 0 (el término de PCR desaparece). Eso desplaza a
todos por la misma cantidad, así que no cambia el orden de riesgo, la C ni el Cox con PhenoAge como
predictor; el nivel absoluto en años no es comparable con PhenoAge completo y no se interpreta.

KDM
---
Klemera y Doubal (2006), en la forma de Levine (2013): para cada biomarcador j se ajusta
x_j = q_j + k_j·edad por mínimos cuadrados con s_j la desviación residual y r_j la correlación con la
edad. Con m biomarcadores:

    BA_E    = Σ (x_j − q_j)·k_j / s_j²  /  Σ (k_j / s_j)²
    r_char  = Σ (r_j² / √(1 − r_j²))  /  Σ (r_j / √(1 − r_j²))
    s_BA²   = var(BA_E − edad) − ((1 − r_char²) / r_char²) · (rango de edad)² / (12·m)
    KDM     = (Σ (x_j − q_j)·k_j / s_j² + edad / s_BA²)  /  (Σ (k_j / s_j)² + 1 / s_BA²)

Los parámetros se estiman con la partición de entrenamiento (`ajustar_kdm`) y se aplican a la de prueba
(`aplicar_kdm`), sin usar el desenlace (constitución C3.4). Si s_BA² estimado es ≤ 0 se toma el
límite s_BA² → ∞ (KDM = BA_E).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from linea1.data.lectura import leer_xpt

# Variable de NHANES → nombre interno. Mismos nombres en los ciclos G y H (documentación del CDC).
VARIABLES_LAB = {
    "BIOPRO": {"LBDSALSI": "ALBUMINA_GL", "LBDSCRSI": "CREATININA_UMOL", "LBDSGLSI": "GLUCOSA_MMOL",
               "LBXSAPSI": "FOSFATASA_ALC", "LBDSBUSI": "BUN_MMOL"},
    "CBC": {"LBXLYPCT": "LINFOCITOS_PCT", "LBXMCVSI": "VCM_FL", "LBXRDW": "ADE_PCT", "LBXWBCSI": "LEUCOCITOS"},
    "GHB": {"LBXGH": "HBA1C"},
    "BPX": {"BPXSY1": "PAS1", "BPXSY2": "PAS2", "BPXSY3": "PAS3"},
    "TCHOL": {"LBDTCSI": "COLESTEROL_MMOL"},
}
COEF_PHENOAGE = {
    "ALBUMINA_GL": -0.03359355, "CREATININA_UMOL": 0.009506491, "GLUCOSA_MMOL": 0.1953192,
    "LINFOCITOS_PCT": -0.01199984, "VCM_FL": 0.02676401, "ADE_PCT": 0.3306156, "FOSFATASA_ALC": 0.001868778,
    "LEUCOCITOS": 0.05542406, "EDAD": 0.08035356,
}
INTERCEPTO_PHENOAGE = -19.90667
COEF_LN_PCR = 0.09536762  # no se usa: ln PCR fijado en 0 (ver docstring del módulo)
GAMMA = 0.007692696
NUMERADOR_M = -1.51714
# Biomarcadores de KDM (ADR-0009): los de Levine (2013) y Belsky disponibles en NHANES 2011-2014, sin PCR.
BIOMARCADORES_KDM = ["ALBUMINA_GL", "FOSFATASA_ALC", "BUN_MMOL", "CREATININA_UMOL", "HBA1C", "PAS",
                     "COLESTEROL_MMOL"]
# Se transforman con logaritmo por su asimetría (como en BioAge).
LOG_KDM = {"FOSFATASA_ALC", "BUN_MMOL", "CREATININA_UMOL", "HBA1C"}


def cargar_laboratorio(cfg: dict) -> pd.DataFrame:
    """Une los biomarcadores de ambos ciclos por SEQN. PAS = media de las lecturas sistólicas disponibles."""
    raw, interim = cfg["rutas"]["raw"], cfg["rutas"]["interim"]
    tablas = []
    for ciclo in ("G", "H"):
        base = None
        for archivo, variables in VARIABLES_LAB.items():
            df = leer_xpt(raw / f"{archivo}_{ciclo}.xpt", interim)
            df = df[["SEQN"] + [v for v in variables if v in df.columns]].rename(columns=variables)
            base = df if base is None else base.merge(df, on="SEQN", how="outer")
        tablas.append(base)
    lab = pd.concat(tablas, ignore_index=True)
    lab["PAS"] = lab[["PAS1", "PAS2", "PAS3"]].mean(axis=1)
    return lab.drop(columns=["PAS1", "PAS2", "PAS3"])


def phenoage_sin_pcr(datos: pd.DataFrame) -> pd.Series:
    """PhenoAge de Levine (2018) con ln PCR = 0. Requiere EDAD y los biomarcadores de COEF_PHENOAGE."""
    xb = INTERCEPTO_PHENOAGE + sum(c * datos[v].astype(float) for v, c in COEF_PHENOAGE.items())
    # Forma idéntica a ln(−0,0055305·ln(1 − M)) / 0,090165 + 141,50225, sin calcular M: con xb muy
    # negativo, 1 − M se redondea a 1 en coma flotante y la forma directa da −∞.
    return (np.log(0.0055305 * -NUMERADOR_M / GAMMA) + xb) / 0.090165 + 141.50225


@dataclass
class ParametrosKDM:
    q: pd.Series
    k: pd.Series
    s: pd.Series
    s_ba2: float


def _matriz_kdm(datos: pd.DataFrame) -> pd.DataFrame:
    x = datos[BIOMARCADORES_KDM].astype(float).copy()
    for c in LOG_KDM:
        x[c] = np.log(x[c])
    return x


def ajustar_kdm(entrenamiento: pd.DataFrame) -> ParametrosKDM:
    d = entrenamiento.dropna(subset=BIOMARCADORES_KDM + ["EDAD"])
    x = _matriz_kdm(d)
    edad = d["EDAD"].astype(float).to_numpy()
    q, k, s, r = {}, {}, {}, {}
    for c in BIOMARCADORES_KDM:
        y = x[c].to_numpy()
        pendiente, intercepto = np.polyfit(edad, y, 1)
        resid = y - (intercepto + pendiente * edad)
        q[c], k[c], s[c] = intercepto, pendiente, resid.std(ddof=2)
        r[c] = np.corrcoef(edad, y)[0, 1]
    q, k, s, r = pd.Series(q), pd.Series(k), pd.Series(s), pd.Series(r)
    ba_e = ((x - q) * k / s**2).sum(axis=1) / ((k / s) ** 2).sum()
    rr = r.abs()
    r_char = (rr**2 / np.sqrt(1 - rr**2)).sum() / (rr / np.sqrt(1 - rr**2)).sum()
    m = len(BIOMARCADORES_KDM)
    s_ba2 = float(np.var(ba_e.to_numpy() - edad)
                  - ((1 - r_char**2) / r_char**2) * (edad.max() - edad.min()) ** 2 / (12 * m))
    # Si s_BA² ≤ 0 (biomarcadores sin variación biológica más allá de la edad), se usa el límite
    # s_BA² → ∞: la edad cronológica no entra y KDM = BA_E. Con datos reales s_BA² ≈ 200 (ADR-0009).
    return ParametrosKDM(q, k, s, s_ba2 if s_ba2 > 0 else float("inf"))


def aplicar_kdm(p: ParametrosKDM, datos: pd.DataFrame) -> pd.Series:
    x = _matriz_kdm(datos)
    num = ((x - p.q) * p.k / p.s**2).sum(axis=1, min_count=len(BIOMARCADORES_KDM)) + datos["EDAD"] / p.s_ba2
    den = ((p.k / p.s) ** 2).sum() + 1 / p.s_ba2
    return num / den
