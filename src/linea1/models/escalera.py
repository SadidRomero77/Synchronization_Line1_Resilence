"""U07: escalera de modelos M0-M5 con validación cruzada común (ADR-0011).

| Peldaño | Familia | Predictores |
|---|---|---|
| M0 | Cox | EDAD, MUJER, CICLO |
| M1 | Cox | M0 + M10 |
| M2 | Cox | M1 + PHENOAGE_SIN_PCR + KDM (modelo base de la hipótesis) |
| M3 | Cox | M2 + LOG_TAU (hipótesis principal: M3 frente a M2) |
| M4 | Bosque aleatorio de supervivencia | predictores de M3 |
| M5 | DeepSurv | predictores de M3 |

Todos los modelos de una repetición usan los mismos pliegues. KDM se entrena en cada partición de
entrenamiento (ADR-0009) dentro de `preparar_pliegue`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from linea1.evaluation.concordancia import concordancia, pliegues_estratificados
from linea1.evaluation.metricas import metricas_pliegue
from linea1.features.edad_biologica import ajustar_kdm, aplicar_kdm
from linea1.models import cox, ml

BASE = ["EDAD", "MUJER", "CICLO"]
PELDANOS: dict[str, tuple[str, list[str]]] = {
    "M0": ("cox", BASE),
    "M1": ("cox", BASE + ["M10"]),
    "M2": ("cox", BASE + ["M10", "PHENOAGE_SIN_PCR", "KDM"]),
    "M3": ("cox", BASE + ["M10", "PHENOAGE_SIN_PCR", "KDM", "LOG_TAU"]),
    "M4": ("rsf", BASE + ["M10", "PHENOAGE_SIN_PCR", "KDM", "LOG_TAU"]),
    "M5": ("deepsurv", BASE + ["M10", "PHENOAGE_SIN_PCR", "KDM", "LOG_TAU"]),
}


def preparar_pliegue(entrenamiento: pd.DataFrame, prueba: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calcula KDM con parámetros del entrenamiento para ambas particiones."""
    p = ajustar_kdm(entrenamiento)
    return (entrenamiento.assign(KDM=aplicar_kdm(p, entrenamiento)),
            prueba.assign(KDM=aplicar_kdm(p, prueba)))


def ajustar_y_predecir(familia: str, entrenamiento: pd.DataFrame, prueba: pd.DataFrame, predictores: list[str],
                       pesos: str | None, semilla: int, horizontes: list[float]):
    """Devuelve (riesgo, supervivencia en los horizontes) para la partición de prueba."""
    if familia == "cox":
        a = cox.ajustar(entrenamiento, predictores, pesos=pesos)
        return cox.predecir_riesgo(a, prueba).to_numpy(), cox.predecir_supervivencia(a, prueba, horizontes)
    if familia == "rsf":
        a = ml.ajustar_rsf(entrenamiento, predictores, pesos=pesos, semilla=semilla)
        return ml.riesgo_rsf(a, prueba), ml.supervivencia_rsf(a, prueba, horizontes)
    if familia == "deepsurv":
        a = ml.ajustar_deepsurv(entrenamiento, predictores, pesos=pesos, semilla=semilla)
        return ml.riesgo_deepsurv(a, prueba), ml.supervivencia_deepsurv(a, prueba, horizontes)
    raise ValueError(f"familia desconocida: {familia}")


def evaluar(datos: pd.DataFrame, modelos: dict[str, tuple[str, list[str]]], *, pliegues: int, repeticiones: int,
            semilla: int, pesos: str | None, horizontes: list[float], solo_c: bool = False,
            evento: str = "EVENTO", primera_repeticion: int = 0) -> pd.DataFrame:
    """Métricas por repetición, pliegue y modelo. Las repeticiones usan semillas semilla + r."""
    filas = []
    ev = datos[evento].to_numpy().astype(int)
    for r in range(primera_repeticion, primera_repeticion + repeticiones):
        asignacion = pliegues_estratificados(ev, pliegues, np.random.default_rng(semilla + r))
        for f in range(pliegues):
            prueba_m = asignacion == f
            tr, te = preparar_pliegue(datos.iloc[~prueba_m], datos.iloc[prueba_m])
            for nombre, (familia, predictores) in modelos.items():
                riesgo, surv = ajustar_y_predecir(familia, tr, te, predictores, pesos, semilla + r, horizontes)
                if solo_c:
                    met = {"c": concordancia(te["TIEMPO_MESES"], te[evento], riesgo, te[pesos] if pesos else None)}
                else:
                    met = metricas_pliegue(tr, te, riesgo, surv, horizontes, evento=evento, pesos=pesos)
                filas.append({"repeticion": r, "pliegue": f, "modelo": nombre, **met})
    return pd.DataFrame(filas)


def diferencia(metricas: pd.DataFrame, a: str, b: str, columna: str = "c") -> pd.Series:
    """Diferencia a − b por repetición (promedio de pliegues de cada repetición)."""
    por_rep = metricas.groupby(["modelo", "repeticion"])[columna].mean().unstack("modelo")
    return por_rep[a] - por_rep[b]
