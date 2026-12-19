"""Pruebas de U07 y U08 con datos sintéticos: métricas a mano, DeepSurv, RSF y escalera completa."""

from __future__ import annotations

import numpy as np
import pandas as pd
import torch

from linea1.evaluation.metricas import error_calibracion, km_en, metricas_pliegue
from linea1.models import ml
from linea1.models.escalera import PELDANOS, diferencia, evaluar


def test_km_a_mano():
    t = np.array([1, 2, 2, 3, 4]); e = np.array([1, 1, 0, 1, 0])
    # S(1) = 4/5; S(2) = 4/5 · 3/4 = 0,6; S(3) = 0,6 · 1/2 = 0,3.
    assert np.isclose(km_en(t, e, 2), 0.6) and np.isclose(km_en(t, e, 3.5), 0.3)


def test_calibracion_perfecta_y_mala():
    rng = np.random.default_rng(0)
    p = rng.uniform(0.05, 0.6, 4000)
    muere = rng.random(4000) < p
    t = np.where(muere, rng.uniform(1, 59, 4000), 70.0)
    assert error_calibracion(t, muere.astype(int), p, 60) < 0.03
    assert error_calibracion(t, muere.astype(int), p * 0.3, 60) > 0.15


def test_perdida_cox_a_mano():
    """−log verosimilitud parcial con un empate de tiempo (Breslow), calculada a mano."""
    eta = torch.tensor([0.5, 0.0, -0.5, 1.0]); t = torch.tensor([1.0, 2.0, 2.0, 3.0])
    e = torch.tensor([1.0, 1.0, 0.0, 1.0]); w = torch.ones(4)
    ex = np.exp([0.5, 0.0, -0.5, 1.0])
    manual = -((0.5 - np.log(ex.sum())) + (0.0 - np.log(ex[1:].sum())) + (1.0 - np.log(ex[3]))) / 3
    assert np.isclose(float(ml.perdida_cox(eta, t, e, w)), manual, atol=1e-6)


def sintetico(n=700, semilla=0):
    rng = np.random.default_rng(semilla)
    edad = rng.uniform(50, 79, n)
    desvio = rng.normal(0, 6, n)  # edad biológica latente − edad cronológica
    d = pd.DataFrame({"SEQN": np.arange(n), "EDAD": edad, "MUJER": rng.integers(0, 2, n).astype(float),
                      "CICLO": rng.choice(["G", "H"], n), "M10": rng.normal(14, 4, n),
                      "PHENOAGE_SIN_PCR": edad + rng.normal(0, 6, n), "LOG_TAU": rng.normal(1, 0.3, n),
                      "PESO": rng.uniform(1, 3, n)})
    for c, (q, k_, s) in {"ALBUMINA_GL": (50, -0.15, 1.5), "FOSFATASA_ALC": (4, 0.008, 0.1), "BUN_MMOL": (1.4, 0.01, 0.1),
                          "CREATININA_UMOL": (4.2, 0.008, 0.08), "HBA1C": (1.6, 0.003, 0.03), "PAS": (100, 0.8, 8),
                          "COLESTEROL_MMOL": (5.5, -0.02, 0.4)}.items():
        v = q + k_ * (edad + desvio) + rng.normal(0, s, n)
        d[c] = np.exp(v) if c in {"FOSFATASA_ALC", "BUN_MMOL", "CREATININA_UMOL", "HBA1C"} else v
    lin = 0.07 * (edad - 65) - 0.12 * (d["M10"] - 14) + 3.0 * (d["LOG_TAU"] - 1)
    tev = rng.exponential(150 / np.exp(lin)); cens = rng.uniform(40, 100, n)
    d["TIEMPO_MESES"] = np.minimum(tev, cens); d["EVENTO"] = (tev <= cens).astype(int)
    return d


def test_escalera_detecta_tau_verdadero():
    """Con un τ que sí predice, M3 supera a M2; todos los peldaños corren y dan métricas válidas."""
    d = sintetico()
    m = evaluar(d, PELDANOS, pliegues=3, repeticiones=1, semilla=1, pesos="PESO", horizontes=[36.0, 60.0])
    assert set(m["modelo"]) == set(PELDANOS)
    assert m[["c", "auc_60", "ece_60", "brier_60"]].notna().all().all()
    assert diferencia(m, "M3", "M2").iloc[0] > 0.01
    assert m.groupby("modelo")["c"].mean()["M3"] > 0.6
