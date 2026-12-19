"""Modelo de Cox con pesos de diseño (lifelines), con la interfaz común de la escalera.

Las variables categóricas se codifican con indicadores dentro de `ajustar`, usando solo las categorías
vistas en el entrenamiento (constitución C3.4). Las numéricas se estandarizan con la media y la
desviación del entrenamiento, lo que no cambia el riesgo relativo pero estabiliza el ajuste.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from lifelines.exceptions import ConvergenceError, StatisticalWarning

# Con pesos de diseño (no enteros) lifelines advierte que la varianza ingenua está sesgada. Para
# predecir no importa; cuando se infiere (HR de τ) se usan errores robustos (`robusto=True`).
warnings.filterwarnings("ignore", category=StatisticalWarning)


@dataclass
class CoxAjustado:
    modelo: CoxPHFitter
    numericas: list[str]
    categoricas: dict[str, list]
    medias: pd.Series
    desvios: pd.Series
    columnas: list[str]


def _diseno(df: pd.DataFrame, numericas: list[str], categoricas: dict[str, list],
            medias: pd.Series, desvios: pd.Series) -> pd.DataFrame:
    x = pd.DataFrame(index=df.index)
    for c in numericas:
        x[c] = (df[c].astype(float) - medias[c]) / desvios[c]
    for c, niveles in categoricas.items():
        for nivel in niveles[1:]:  # el primer nivel es la referencia
            x[f"{c}={nivel}"] = (df[c] == nivel).astype(float)
    return x


def ajustar(entrenamiento: pd.DataFrame, predictores: list[str], *, tiempo: str = "TIEMPO_MESES",
            evento: str = "EVENTO", pesos: str | None = None, penalizacion: float = 0.0,
            robusto: bool = False) -> CoxAjustado:
    """Ajusta el Cox. `robusto` calcula errores estándar sándwich (solo hacen falta para inferencia)."""
    numericas = [c for c in predictores if pd.api.types.is_numeric_dtype(entrenamiento[c])]
    categoricas = {c: sorted(entrenamiento[c].dropna().unique().tolist(), key=str)
                   for c in predictores if c not in numericas}
    medias = entrenamiento[numericas].mean()
    desvios = entrenamiento[numericas].std(ddof=0).replace(0, 1.0)
    x = _diseno(entrenamiento, numericas, categoricas, medias, desvios)
    x = x.loc[:, x.std(ddof=0) > 0]
    datos = x.assign(_T=entrenamiento[tiempo].astype(float), _E=entrenamiento[evento].astype(int))
    if pesos:
        # Pesos reescalados a media 1: los coeficientes del Cox ponderado no cambian con la escala, y con
        # los pesos crudos (hasta ~80 000) Newton-Raphson se desborda en modelos con muchas covariables.
        w = entrenamiento[pesos].astype(float)
        datos["_W"] = w / w.mean()
    m = _ajustar_con_reintento(datos, penalizacion, "_W" if pesos else None, robusto)
    return CoxAjustado(m, numericas, categoricas, medias, desvios, list(x.columns))


# Conteo de ajustes en que el Newton-Raphson por defecto no llegó al máximo; el análisis los reporta.
REINTENTOS = {"paso_corto": 0, "penalizado": 0}
PENALIZACION_RESCATE = 0.01
OPCIONES_PASO_CORTO = {"step_size": 0.2, "max_steps": 500}


def _ajustar_con_reintento(datos: pd.DataFrame, penalizacion: float, col_pesos: str | None,
                           robusto: bool) -> CoxPHFitter:
    """Estimador de máxima verosimilitud (o penalizada) del Cox.

    El Newton-Raphson de lifelines con sus opciones por defecto a veces se detiene sin error en un punto
    que no es el máximo (visto con datos reales: log-verosimilitud -3040 frente a -2086). Por eso se
    ajusta con el paso por defecto y con paso corto, y se conserva el de mayor log-verosimilitud. Si
    ninguno converge, se usa una penalización ridge mínima.
    """
    candidatos = []
    for opciones in (None, OPCIONES_PASO_CORTO):
        try:
            m = CoxPHFitter(penalizer=penalizacion)
            m.fit(datos, duration_col="_T", event_col="_E", weights_col=col_pesos, robust=robusto,
                  fit_options=opciones)
            candidatos.append((m.log_likelihood_, opciones is not None, m))
        except ConvergenceError:
            continue
    if candidatos:
        ll_defecto = [ll for ll, corto, _ in candidatos if not corto]
        mejor = max(candidatos, key=lambda c: c[0])
        if mejor[1] and (not ll_defecto or mejor[0] > ll_defecto[0] + 1e-6):
            REINTENTOS["paso_corto"] += 1
        return mejor[2]
    m = CoxPHFitter(penalizer=max(penalizacion, PENALIZACION_RESCATE))
    m.fit(datos, duration_col="_T", event_col="_E", weights_col=col_pesos, robust=robusto,
          fit_options=OPCIONES_PASO_CORTO)
    REINTENTOS["penalizado"] += 1
    return m


def predecir_riesgo(ajustado: CoxAjustado, prueba: pd.DataFrame) -> pd.Series:
    """Predictor lineal (mayor = más riesgo)."""
    x = _diseno(prueba, ajustado.numericas, ajustado.categoricas, ajustado.medias, ajustado.desvios)
    x = x.reindex(columns=ajustado.columnas, fill_value=0.0)
    return pd.Series(x.to_numpy() @ ajustado.modelo.params_.reindex(ajustado.columnas).to_numpy(), index=prueba.index)


def predecir_supervivencia(ajustado: CoxAjustado, prueba: pd.DataFrame, tiempos: list[float]) -> pd.DataFrame:
    """S(t | x) en los tiempos pedidos; una fila por persona y una columna por tiempo."""
    x = _diseno(prueba, ajustado.numericas, ajustado.categoricas, ajustado.medias, ajustado.desvios)
    x = x.reindex(columns=ajustado.columnas, fill_value=0.0)
    s = ajustado.modelo.predict_survival_function(x, times=tiempos)
    return pd.DataFrame(s.T.to_numpy(), index=prueba.index, columns=list(tiempos))


def ajustar_predecir(predictores: list[str], pesos: str | None, **kw):
    """Función para c_validacion_cruzada: ajusta en entrenamiento y devuelve el riesgo en prueba."""
    def f(entrenamiento: pd.DataFrame, prueba: pd.DataFrame) -> np.ndarray:
        return predecir_riesgo(ajustar(entrenamiento, predictores, pesos=pesos, **kw), prueba).to_numpy()
    return f
