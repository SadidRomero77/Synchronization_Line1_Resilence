"""Concordancia de Harrell, con pesos de diseño opcionales, y su estimación con validación cruzada.

Definición (ADR-0008): un par (i, j) es comparable si i tiene el evento y T_i < T_j, o si T_i = T_j,
i tiene el evento y j no. El par es concordante si el riesgo predicho de i es mayor que el de j;
los empates de riesgo cuentan 0,5. Con pesos, cada par pesa w_i · w_j (como `survival::concordance`
de R con pesos de caso).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


def concordancia(tiempo, evento, riesgo, pesos=None) -> float:
    """C de Harrell. `riesgo` mayor significa más riesgo (muerte más temprana)."""
    t = np.asarray(tiempo, dtype=float)
    e = np.asarray(evento, dtype=int)
    r = np.asarray(riesgo, dtype=float)
    w = np.ones_like(t) if pesos is None else np.asarray(pesos, dtype=float)
    if not (len(t) == len(e) == len(r) == len(w)):
        raise ValueError("tiempo, evento, riesgo y pesos deben tener el mismo largo")
    validos = ~(np.isnan(t) | np.isnan(r) | np.isnan(w))
    t, e, r, w = t[validos], e[validos], r[validos], w[validos]

    numerador = 0.0
    denominador = 0.0
    for i in np.flatnonzero(e == 1):
        comparables = (t > t[i]) | ((t == t[i]) & (e == 0))
        if not comparables.any():
            continue
        wj = w[comparables]
        rj = r[comparables]
        par = w[i] * wj
        numerador += float((par * ((r[i] > rj) + 0.5 * (r[i] == rj))).sum())
        denominador += float(par.sum())
    if denominador == 0:
        return float("nan")
    return numerador / denominador


def pliegues_estratificados(evento: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    """Asigna cada fila a un pliegue 0..k-1, repartiendo eventos y no eventos por igual."""
    pliegue = np.empty(len(evento), dtype=int)
    for valor in (0, 1):
        idx = np.flatnonzero(evento == valor)
        idx = rng.permutation(idx)
        pliegue[idx] = np.arange(len(idx)) % k
    return pliegue


@dataclass
class ResultadoCV:
    c_agrupado: np.ndarray      # una C por repetición, sobre las predicciones fuera de pliegue juntas
    c_media_pliegues: np.ndarray  # una C por repetición, promedio de la C de cada pliegue

    def resumen(self) -> dict[str, float]:
        def r(x: np.ndarray) -> tuple[float, float, float]:
            return float(np.mean(x)), float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))

        # Principal (ADR-0008): promedio de la C de cada pliegue, como la referencia. La C agrupada sobre
        # las predicciones fuera de pliegue juntas se reporta como secundaria: con predictores discretos
        # rompe empates verdaderos entre pliegues y queda sesgada hacia 0,5.
        a, b = r(self.c_media_pliegues), r(self.c_agrupado)
        return {"c": a[0], "c_p2_5": a[1], "c_p97_5": a[2],
                "c_agrupada": b[0], "c_agrupada_p2_5": b[1], "c_agrupada_p97_5": b[2]}


def c_validacion_cruzada(datos: pd.DataFrame, ajustar_predecir, *, tiempo: str, evento: str,
                         pesos: str | None, pliegues: int, repeticiones: int, semilla: int) -> ResultadoCV:
    """C con validación cruzada repetida.

    `ajustar_predecir(entrenamiento, prueba)` devuelve el riesgo predicho para `prueba` (mayor = más
    riesgo). Todo lo aprendido de los datos se ajusta dentro de esa función con `entrenamiento`
    (constitución C3.4).
    """
    rng = np.random.default_rng(semilla)
    ev = datos[evento].to_numpy().astype(int)
    agrupado, media = [], []
    for _ in range(repeticiones):
        asignacion = pliegues_estratificados(ev, pliegues, rng)
        riesgo = np.full(len(datos), np.nan)
        c_pliegues = []
        for f in range(pliegues):
            prueba = asignacion == f
            entrenamiento = datos.iloc[~prueba]
            r = np.asarray(ajustar_predecir(entrenamiento, datos.iloc[prueba]), dtype=float)
            riesgo[prueba] = r
            sub = datos.iloc[prueba]
            c_pliegues.append(concordancia(sub[tiempo], sub[evento], r, sub[pesos] if pesos else None))
        agrupado.append(concordancia(datos[tiempo], datos[evento], riesgo, datos[pesos] if pesos else None))
        media.append(float(np.nanmean(c_pliegues)))
    return ResultadoCV(np.array(agrupado), np.array(media))
