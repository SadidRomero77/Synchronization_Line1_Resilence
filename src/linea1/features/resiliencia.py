"""U05: resiliencia como tiempo de recuperación τ de un proceso AR(1) (ADR-0010).

Serie por persona (resolución de minuto, Δt = 1 min; cierra DA-03):
  1. x = log(1 + MIMS) en cada minuto de los días válidos.
  2. Ritmo circadiano de la persona: media de x en cada minuto del día entre sus días válidos (sin
     minutos imputados), suavizada con una media móvil circular de `suavizado_min` minutos.
  3. Residuo r = x − ritmo. Los minutos imputados (no uso, bandera de calidad, MIMS no calculable)
     quedan como huecos.
  4. Solo minutos dentro de la ventana diurna [inicio, fin) (cierra DA-04): de día la persona está
     despierta y activa, que es donde tiene sentido la recuperación tras perturbaciones; el sueño es
     otro régimen.
  5. φ por mínimos cuadrados sin intercepto sobre los pares (r_{t−1}, r_t) de minutos consecutivos del
     mismo día, ambos observados: φ = Σ r_t·r_{t−1} / Σ r_{t−1}².
  6. τ = −Δt / ln φ en minutos, definido para 0 < φ < 1.

No estimable (REQ-FEA-003): `pares_insuficientes` si hay menos de `min_pares` pares; `phi_no_positivo`
si φ ≤ 0; `phi_mayor_o_igual_1` si φ ≥ 1. No se imputa τ.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def media_movil_circular(perfil: np.ndarray, ancho: int) -> np.ndarray:
    """Media móvil centrada y circular de un vector (ancho impar). Ignora NaN."""
    if ancho % 2 == 0:
        raise ValueError("el ancho del suavizado debe ser impar")
    mitad = ancho // 2
    if mitad == 0:
        return perfil.astype(float).copy()
    ext = np.concatenate([perfil[-mitad:], perfil, perfil[:mitad]])
    valido = ~np.isnan(ext)
    suma = np.convolve(np.where(valido, ext, 0.0), np.ones(ancho), mode="valid")
    cuenta = np.convolve(valido.astype(float), np.ones(ancho), mode="valid")
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cuenta > 0, suma / cuenta, np.nan)


def phi_ar1(residuos: np.ndarray) -> tuple[float, int]:
    """φ por mínimos cuadrados sin intercepto con pares consecutivos dentro de cada fila (día).

    `residuos` tiene una fila por día; los NaN cortan la serie. Devuelve (φ, número de pares).
    """
    previo, actual = residuos[:, :-1], residuos[:, 1:]
    par = ~(np.isnan(previo) | np.isnan(actual))
    n = int(par.sum())
    if n == 0:
        return float("nan"), 0
    den = float((previo[par] ** 2).sum())
    if den == 0:
        return float("nan"), n
    return float((previo[par] * actual[par]).sum() / den), n


def tau_de_phi(phi: float, dt_min: float = 1.0) -> float:
    return -dt_min / np.log(phi) if 0 < phi < 1 else float("nan")


def tau_persona(mims: np.ndarray, imputado: np.ndarray, res: dict) -> dict:
    """τ de una persona a partir de sus días válidos (filas) × 1440 minutos."""
    x = np.log1p(mims.astype(float))
    observado = np.where(imputado, np.nan, x)
    with np.errstate(invalid="ignore"):
        ritmo = np.nanmean(observado, axis=0) if observado.shape[0] else np.full(1440, np.nan)
    ritmo = media_movil_circular(ritmo, res["suavizado_min"])
    r = observado - ritmo[None, :]
    r = r[:, res["ventana_inicio_min"]:res["ventana_fin_min"]]
    phi, pares = phi_ar1(r)
    if pares < res["min_pares"]:
        motivo = "pares_insuficientes"
    elif not phi > 0:
        motivo = "phi_no_positivo"
    elif phi >= 1:
        motivo = "phi_mayor_o_igual_1"
    else:
        motivo = ""
    return {"PHI": phi, "TAU": tau_de_phi(phi) if not motivo else float("nan"), "N_PARES": pares,
            "TAU_MOTIVO_NO_ESTIMABLE": motivo}


def tau_desde_perfiles(p: dict[str, np.ndarray], res: dict) -> pd.DataFrame:
    """τ por persona desde los perfiles por minuto de U03 (`perfiles_minuto.npz`)."""
    seqn = p["seqn"]
    orden = np.argsort(seqn, kind="stable")
    s_ord = seqn[orden]
    cortes = np.flatnonzero(np.diff(s_ord)) + 1
    filas = []
    for grupo in np.split(orden, cortes):
        r = tau_persona(p["mims"][grupo], p["imputado"][grupo], res)
        filas.append({"SEQN": int(seqn[grupo[0]]), **r})
    return pd.DataFrame(filas)
