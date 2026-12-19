"""Pruebas de los criterios de la referencia (Leroux et al., 2024): ADR-0005 y ADR-0006.

Verifican con casos pequeños, calculados a mano, la regla de día válido con minutos desconocidos,
la derivación de covariables y la censura de muertes accidentales.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from linea1.data.covariables import derivar_covariables
from linea1.data.revision import marcar_dias_validos, marcar_evento


def test_regla_uso_con_desconocido():
    """REQ-COH-005: un día es válido si vigilia + sueño + desconocido >= 1368 minutos."""
    dias = pd.DataFrame({
        "PAXWWMD": [900, 900, 900, 900],
        "PAXSWMD": [400, 400, 468, 400],
        "PAXUMD": [68, 67, 0, 100],
        "PAXTMD": [1440, 1440, 1440, 1000],
    })
    # 1368, 1367, 1368 y 1400 minutos de uso.
    assert marcar_dias_validos(dias, "uso_1368_con_desconocido", False).tolist() == [True, False, True, True]
    assert marcar_dias_validos(dias, "uso_1368_con_desconocido", True).tolist() == [True, False, True, False]
    # La regla anterior no cuenta el desconocido.
    assert marcar_dias_validos(dias, "uso_1368", False).tolist() == [False, False, True, False]


def base_cruda(**cols) -> pd.DataFrame:
    n = len(next(iter(cols.values())))
    defecto = {"SEQN": np.arange(1, n + 1, dtype=float), "RIDAGEYR": [60.0] * n, "RIAGENDR": [1.0] * n,
               "RIDRETH3": [3.0] * n, "DMDEDUC2": [4.0] * n, "BMXBMI": [27.0] * n, "DIQ010": [2.0] * n,
               "MCQ160B": [2.0] * n, "MCQ160C": [2.0] * n, "MCQ160E": [2.0] * n, "MCQ160F": [2.0] * n,
               "MCQ220": [2.0] * n, "SMQ020": [2.0] * n, "SMQ040": [np.nan] * n, "ALQ101": [2.0] * n,
               "ALQ110": [2.0] * n, "ALQ120Q": [np.nan] * n, "ALQ120U": [np.nan] * n, "ALQ130": [np.nan] * n,
               "PFQ054": [2.0] * n, "PFQ061B": [np.nan] * n, "PFQ061C": [np.nan] * n, "HUQ010": [3.0] * n}
    defecto.update(cols)
    return pd.DataFrame(defecto)


def test_covariables_faltantes():
    """REQ-COH-006: «no sabe» o «se negó» en una covariable requerida excluye; el alcohol no."""
    b = base_cruda(DMDEDUC2=[4.0, 9.0, 4.0, 4.0, 4.0, 4.0],
                   BMXBMI=[27.0, 27.0, np.nan, 27.0, 27.0, 27.0],
                   MCQ160C=[2.0, 2.0, 2.0, 7.0, 2.0, 2.0],
                   PFQ061B=[np.nan, np.nan, np.nan, np.nan, 9.0, np.nan],
                   ALQ101=[2.0, 2.0, 2.0, 2.0, 2.0, 9.0], ALQ110=[2.0, 2.0, 2.0, 2.0, 2.0, 9.0])
    c = derivar_covariables(b)
    assert c["COVARIABLES_COMPLETAS"].tolist() == [True, False, False, False, False, True]
    assert c.loc[5, "ALCOHOL"] == "Faltante"
    assert c.loc[0, "ALCOHOL"] == "Nunca"


def test_movilidad_y_tabaco():
    """REQ-COH-006: movilidad = PFQ054 = 1 o PFQ061B/C en 2-5; salto del cuestionario = sin problema."""
    b = base_cruda(PFQ061B=[1.0, 2.0, np.nan, 5.0, 1.0], PFQ061C=[1.0, 1.0, np.nan, 1.0, 4.0],
                   PFQ054=[2.0, 2.0, 1.0, 2.0, 2.0],
                   SMQ020=[2.0, 1.0, 1.0, 1.0, 1.0], SMQ040=[np.nan, 1.0, 2.0, 3.0, 9.0])
    c = derivar_covariables(b)
    assert c["PROBLEMA_MOVILIDAD"].tolist() == [0.0, 1.0, 1.0, 1.0, 1.0]
    assert c["TABAQUISMO"].tolist()[:4] == ["Nunca", "Actual", "Actual", "Exfumador"]
    assert pd.isna(c.loc[4, "TABAQUISMO"]) and not c.loc[4, "COVARIABLES_COMPLETAS"]


def test_alcohol_por_semana():
    """Moderado <= 14 tragos/semana en hombres y <= 7 en mujeres; 0 en 12 meses = exbebedor."""
    b = base_cruda(RIAGENDR=[1.0, 2.0, 2.0, 1.0], ALQ101=[1.0] * 4, ALQ110=[np.nan] * 4,
                   ALQ120Q=[2.0, 2.0, 4.0, 0.0], ALQ120U=[1.0, 1.0, 1.0, np.nan], ALQ130=[7.0, 3.0, 2.0, np.nan])
    # 14, 6, 8 y 0 tragos por semana.
    assert derivar_covariables(b)["ALCOHOL"].tolist() == ["Moderado", "Moderado", "Excesivo", "Exbebedor"]


def test_censura_accidentes():
    """REQ-COH-007: las muertes con UCOD_LEADING en causas_censuradas no son evento."""
    d = pd.DataFrame({"MORTSTAT": [1, 1, 0, 1], "UCOD_LEADING": [4, 1, pd.NA, 10],
                      "PERMTH_EXM": [30, 40, 90, 12]})
    d["UCOD_LEADING"] = d["UCOD_LEADING"].astype("Int64")
    r = marcar_evento(d, [4])
    assert r["EVENTO"].tolist() == [0, 1, 0, 1]
    assert r["TIEMPO_MESES"].tolist() == [30.0, 40.0, 90.0, 12.0]
