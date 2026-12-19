"""Pruebas de U05 (τ por AR(1)) y U06 (PhenoAge sin PCR, KDM) con valores conocidos."""

from __future__ import annotations

import numpy as np
import pandas as pd

from linea1.features.edad_biologica import (COEF_PHENOAGE, GAMMA, INTERCEPTO_PHENOAGE, NUMERADOR_M,
                                            ajustar_kdm, aplicar_kdm, phenoage_sin_pcr, BIOMARCADORES_KDM)
from linea1.features.resiliencia import media_movil_circular, phi_ar1, tau_de_phi, tau_desde_perfiles

RES = {"ventana_inicio_min": 480, "ventana_fin_min": 1200, "suavizado_min": 61, "min_pares": 1000}


def ar1(phi, n_dias, rng, sigma=0.3):
    e = rng.normal(0, sigma, (n_dias, 1440))
    x = np.zeros_like(e)
    for t in range(1, 1440):
        x[:, t] = phi * x[:, t - 1] + e[:, t]
    return x


def test_tau_a_mano():
    """REQ-FEA-002: τ = −Δt / ln φ."""
    assert np.isclose(tau_de_phi(np.exp(-1 / 5)), 5.0)
    assert np.isnan(tau_de_phi(0.0)) and np.isnan(tau_de_phi(1.0))


def test_phi_pares_dentro_del_dia():
    r = np.array([[1.0, 0.5, np.nan, 2.0, 1.0], [2.0, 1.0, 0.5, np.nan, np.nan]])
    # Pares: (1, .5), (2, 1), (2, 1), (1, .5) → Σ r_t r_{t-1} = .5 + 2 + 2 + .5 = 5; Σ r_{t-1}² = 1+4+4+1 = 10.
    phi, n = phi_ar1(r)
    assert n == 4 and np.isclose(phi, 0.5)


def test_media_movil_circular():
    v = np.arange(10, dtype=float)
    m = media_movil_circular(v, 3)
    assert np.isclose(m[0], (9 + 0 + 1) / 3) and np.isclose(m[5], 5.0)


def test_tau_recupera_ar1_con_ritmo():
    """Un AR(1) conocido sobre un ritmo circadiano fuerte: τ estimado cerca del verdadero."""
    rng = np.random.default_rng(0)
    minutos = np.arange(1440)
    ritmo = 1.5 + 1.2 * np.sin(2 * np.pi * (minutos - 420) / 1440)
    filas = []
    for seqn, phi in ((1, np.exp(-1 / 3)), (2, np.exp(-1 / 10))):
        x = ritmo[None, :] + ar1(phi, 5, rng)
        mims = np.expm1(np.clip(x, 0, None)).astype(np.float32)
        filas.append((seqn, mims))
    seqn = np.concatenate([[s] * 5 for s, _ in filas])
    mims = np.concatenate([m for _, m in filas])
    imputado = np.zeros_like(mims, dtype=bool)
    imputado[0, 600:700] = True
    t = tau_desde_perfiles({"seqn": seqn, "mims": mims, "imputado": imputado}, RES).set_index("SEQN")
    assert abs(t.loc[1, "TAU"] - 3) < 0.6 and abs(t.loc[2, "TAU"] - 10) < 2.0
    assert t.loc[1, "TAU_MOTIVO_NO_ESTIMABLE"] == ""


def test_tau_no_estimable():
    """REQ-FEA-003: serie corta y φ ≤ 0 se marcan con su motivo."""
    rng = np.random.default_rng(1)
    mims = np.expm1(np.abs(rng.normal(1, 0.1, (1, 1440)))).astype(np.float32)
    imputado = np.ones_like(mims, dtype=bool)
    imputado[0, 500:600] = False
    t = tau_desde_perfiles({"seqn": np.array([7]), "mims": mims, "imputado": imputado}, RES)
    assert t.loc[0, "TAU_MOTIVO_NO_ESTIMABLE"] == "pares_insuficientes" and np.isnan(t.loc[0, "TAU"])
    alterna = np.tile([0.0, 3.0], 720)[None, :].repeat(3, axis=0)  # φ ≈ −1
    t2 = tau_desde_perfiles({"seqn": np.array([8, 8, 8]), "mims": np.expm1(alterna).astype(np.float32),
                             "imputado": np.zeros_like(alterna, dtype=bool)}, dict(RES, suavizado_min=1))
    assert t2.loc[0, "TAU_MOTIVO_NO_ESTIMABLE"] == "phi_no_positivo"


def test_phenoage_lineal_en_xb():
    """REQ-FEA-004: PhenoAge con la forma estable coincide con la fórmula de Levine en rango normal."""
    d = pd.DataFrame({"ALBUMINA_GL": [42.0, 38.0], "CREATININA_UMOL": [80.0, 110.0], "GLUCOSA_MMOL": [5.2, 7.5],
                      "LINFOCITOS_PCT": [30.0, 22.0], "VCM_FL": [90.0, 95.0], "ADE_PCT": [13.0, 14.5],
                      "FOSFATASA_ALC": [70.0, 95.0], "LEUCOCITOS": [6.0, 8.5], "EDAD": [60.0, 70.0]})
    pa = phenoage_sin_pcr(d)
    xb = INTERCEPTO_PHENOAGE + sum(c * d[v] for v, c in COEF_PHENOAGE.items())
    m = 1 - np.exp(NUMERADOR_M * np.exp(xb) / GAMMA)
    directo = np.log(-0.0055305 * np.log(1 - m)) / 0.090165 + 141.50225
    assert np.allclose(pa, directo, atol=1e-6)
    assert pa.iloc[1] > pa.iloc[0]
    # Un aumento de 0,090165 en xb suma 1 año.
    d2 = d.copy(); d2["EDAD"] = d2["EDAD"] + 0.090165 / COEF_PHENOAGE["EDAD"]
    assert np.allclose(phenoage_sin_pcr(d2) - pa, 1.0)


def test_kdm_sigue_la_edad():
    """KDM con biomarcadores lineales en la edad: correlación alta con la edad y media cercana."""
    rng = np.random.default_rng(2)
    n = 2000
    edad = rng.uniform(50, 80, n)
    d = pd.DataFrame({"EDAD": edad})
    base = {"ALBUMINA_GL": (50, -0.1, 3), "FOSFATASA_ALC": (np.log(60), 0.004, 0.25), "BUN_MMOL": (np.log(4), 0.008, 0.3),
            "CREATININA_UMOL": (np.log(70), 0.004, 0.2), "HBA1C": (np.log(5.2), 0.002, 0.1),
            "PAS": (100, 0.6, 15), "COLESTEROL_MMOL": (5.5, -0.01, 1)}
    logs = {"FOSFATASA_ALC", "BUN_MMOL", "CREATININA_UMOL", "HBA1C"}
    for c, (q, k, s) in base.items():
        v = q + k * edad + rng.normal(0, s, n)
        d[c] = np.exp(v) if c in logs else v
    p = ajustar_kdm(d)
    kdm = aplicar_kdm(p, d)
    assert set(p.q.index) == set(BIOMARCADORES_KDM)
    assert kdm.corr(d["EDAD"]) > 0.8 and abs(kdm.mean() - edad.mean()) < 1.0
    # Sin desviación biológica, s_BA² puede salir ≤ 0: se usa BA_E y el resultado es finito.
    assert np.isfinite(kdm).all()
