"""U08: métricas por pliegue de prueba (ADR-0011).

- C de Harrell ponderada (`concordancia`).
- AUC dependiente del tiempo (acumulado/dinámico, con IPCW) en cada horizonte (scikit-survival).
- Calibración en el horizonte principal: error de calibración por deciles (ECE): media ponderada por n
  de |riesgo observado (1 − Kaplan-Meier del decil) − riesgo predicho medio del decil|. Menor es mejor.
- Brier con IPCW en el horizonte principal (scikit-survival). Menor es mejor.

El AUC, el ECE y el Brier no usan pesos de diseño (scikit-survival no los admite en el AUC); se declara
en el preregistro.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sksurv.metrics import brier_score, cumulative_dynamic_auc
from sksurv.util import Surv

from linea1.evaluation.concordancia import concordancia


def km_en(tiempo: np.ndarray, evento: np.ndarray, t: float) -> float:
    """Supervivencia de Kaplan-Meier en t."""
    s = 1.0
    for u in np.unique(tiempo[(evento == 1) & (tiempo <= t)]):
        en_riesgo = (tiempo >= u).sum()
        muertes = ((tiempo == u) & (evento == 1)).sum()
        s *= 1 - muertes / en_riesgo
    return float(s)


def error_calibracion(tiempo, evento, riesgo_predicho_t, t: float, grupos: int = 10) -> float:
    """ECE por deciles de riesgo predicho en el horizonte t."""
    tiempo, evento = np.asarray(tiempo, float), np.asarray(evento, int)
    p = np.asarray(riesgo_predicho_t, float)
    cortes = pd.qcut(p, grupos, labels=False, duplicates="drop")
    total, n = 0.0, 0
    for g in np.unique(cortes):
        m = cortes == g
        obs = 1 - km_en(tiempo[m], evento[m], t)
        total += m.sum() * abs(obs - p[m].mean())
        n += m.sum()
    return total / n


def metricas_pliegue(entrenamiento: pd.DataFrame, prueba: pd.DataFrame, riesgo: np.ndarray,
                     supervivencia: pd.DataFrame, horizontes: list[float], *, tiempo="TIEMPO_MESES",
                     evento="EVENTO", pesos: str | None = "PESO") -> dict[str, float]:
    """Métricas de un pliegue. `supervivencia` tiene una columna por horizonte con S(t | x)."""
    res = {"c": concordancia(prueba[tiempo], prueba[evento], riesgo, prueba[pesos] if pesos else None)}
    y_tr = Surv.from_arrays(entrenamiento[evento].astype(bool), entrenamiento[tiempo].astype(float))
    y_te = Surv.from_arrays(prueba[evento].astype(bool), prueba[tiempo].astype(float))
    t_max = min(entrenamiento[tiempo].max(), prueba[tiempo].max())
    for h in horizontes:
        if h < t_max:
            auc, _ = cumulative_dynamic_auc(y_tr, y_te, riesgo, [h])
            res[f"auc_{int(h)}"] = float(auc[0])
        else:
            res[f"auc_{int(h)}"] = float("nan")
    h = max(horizontes)
    riesgo_h = 1 - supervivencia[h].to_numpy()
    res[f"ece_{int(h)}"] = error_calibracion(prueba[tiempo], prueba[evento], riesgo_h, h)
    _, bs = brier_score(y_tr, y_te, supervivencia[[h]].to_numpy(), [h])
    res[f"brier_{int(h)}"] = float(bs[0])
    return res
