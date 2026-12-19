"""Pruebas de U03: concordancia, validación cruzada, Cox con pesos y M10/L5 (valores calculados a mano)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from linea1.evaluation.concordancia import c_validacion_cruzada, concordancia, pliegues_estratificados
from linea1.features.actividad import resumen_por_persona, ventanas_extremas
from linea1.models.cox import ajustar, ajustar_predecir, predecir_riesgo, predecir_supervivencia


def test_concordancia_a_mano():
    """REQ-EVA-001: C de Harrell con empates de tiempo y de riesgo, sin y con pesos."""
    tiempo = [1, 2, 2, 3]
    evento = [1, 1, 0, 0]
    riesgo = [0.9, 0.5, 0.5, 0.1]
    # Pares comparables: (0,1), (0,2), (0,3), (1,2) empate de tiempo con j censurado, (1,3).
    # Concordantes: (0,1), (0,2), (0,3), (1,3) = 4; (1,2) empate de riesgo = 0,5. C = 4,5 / 5.
    assert np.isclose(concordancia(tiempo, evento, riesgo), 0.9)
    # Con pesos w = [1, 2, 1, 1]: pares (0,1) w=2, (0,2) 1, (0,3) 1, (1,2) 2, (1,3) 2.
    # Concordante: 2 + 1 + 1 + 0,5*2 + 2 = 7 de 8.
    assert np.isclose(concordancia(tiempo, evento, riesgo, [1, 2, 1, 1]), 7 / 8)
    # Riesgo invertido: 1 - C.
    assert np.isclose(concordancia(tiempo, evento, [-r for r in riesgo]), 0.1)


def test_pliegues_estratificados():
    ev = np.array([1] * 20 + [0] * 80)
    f = pliegues_estratificados(ev, 10, np.random.default_rng(0))
    for k in range(10):
        assert (ev[f == k] == 1).sum() == 2 and (f == k).sum() == 10


def datos_sinteticos(n=600, semilla=0):
    rng = np.random.default_rng(semilla)
    x = rng.normal(size=n)
    grupo = rng.choice(["a", "b", "c"], n)
    lin = 0.8 * x + np.where(grupo == "c", 0.7, 0.0)
    t_ev = rng.exponential(60 / np.exp(lin))
    cens = rng.uniform(20, 100, n)
    return pd.DataFrame({"X": x, "G": grupo, "TIEMPO_MESES": np.minimum(t_ev, cens),
                         "EVENTO": (t_ev <= cens).astype(int), "PESO": rng.uniform(1, 3, n)})


def test_cox_recupera_coeficiente():
    """REQ-MOD-001: Cox recupera un log-HR conocido y la supervivencia baja con el riesgo."""
    d = datos_sinteticos(3000)
    m = ajustar(d, ["X", "G"], pesos="PESO")
    beta_x = m.modelo.params_["X"] / m.desvios["X"]  # deshace la estandarización
    assert abs(beta_x - 0.8) < 0.1
    assert abs(m.modelo.params_["G=c"] - 0.7) < 0.15
    r = predecir_riesgo(m, d.head(5))
    s = predecir_supervivencia(m, d.head(5), [12.0, 36.0])
    assert (np.argsort(r.to_numpy()) == np.argsort(-s[36.0].to_numpy())).all()


def test_validacion_cruzada_coherente():
    """La C con validación cruzada queda cerca de la C aparente con un predictor verdadero."""
    d = datos_sinteticos(800, 1)
    r = c_validacion_cruzada(d, ajustar_predecir(["X"], "PESO"), tiempo="TIEMPO_MESES", evento="EVENTO",
                             pesos="PESO", pliegues=5, repeticiones=2, semilla=3).resumen()
    aparente = concordancia(d["TIEMPO_MESES"], d["EVENTO"], d["X"], d["PESO"])
    assert abs(r["c"] - aparente) < 0.03 and r["c"] > 0.6


def test_ventanas_extremas_circular():
    """REQ-FEA-001: M10 y L5 con ventana circular sobre 24 horas."""
    perfil = np.zeros((1, 24))
    perfil[0, 8:18] = 10.0       # 10 horas activas de 8 a 17
    perfil[0, 22:24] = 2.0       # actividad que cruza la medianoche
    perfil[0, 0:2] = 2.0
    m10, _ = ventanas_extremas(perfil, 10)
    _, l5 = ventanas_extremas(perfil, 5)
    assert m10[0] == 10.0 and l5[0] == 0.0
    _, l4 = ventanas_extremas(perfil, 4)
    m4, _ = ventanas_extremas(np.roll(perfil, 0), 4)
    assert l4[0] == 0.0 and m4[0] == 10.0
    # Ventana circular: la mayor ventana de 4 horas con solo la actividad nocturna es 22-01 = 2.
    noche = np.zeros((1, 24)); noche[0, [22, 23, 0, 1]] = 2.0
    assert ventanas_extremas(noche, 4)[0][0] == 2.0


def test_resumen_por_persona_hora_y_minuto():
    """M10 en MIMS por minuto: igual con perfiles por hora y por minuto equivalentes."""
    hora = np.zeros((2, 24)); hora[:, 9:19] = 600.0  # 600 MIMS por hora = 10 por minuto
    hora[1, 9:19] = 1200.0
    r = resumen_por_persona(np.array([1, 1]), hora, 1, 10, 5)
    assert np.isclose(r.loc[0, "M10"], 15.0) and r.loc[0, "DIAS_PERFIL"] == 2
    assert np.isclose(r.loc[0, "TMIMS"], (6000 + 12000) / 2)
    minuto = np.repeat(hora / 60, 60, axis=1)
    rm = resumen_por_persona(np.array([1, 1]), minuto, 60, 10, 5)
    assert np.isclose(rm.loc[0, "M10"], 15.0) and np.isclose(rm.loc[0, "TMIMS"], r.loc[0, "TMIMS"])
    assert np.isclose(rm.loc[0, "RA"], 1.0)


def test_perfiles_desde_paxmin_xpt(tmp_path):
    """REQ-FEA-001: lectura de PAXMIN con PAXDAYM y PAXPREDM como texto (como en los XPT reales)."""
    import pyreadstat
    from linea1.features.actividad import perfiles_desde_paxmin

    filas = []
    for dia in (2, 3):
        for m in range(1440):
            filas.append({"SEQN": 101.0, "PAXDAYM": str(dia), "PAXSSNMP": float(m * 4800 + (dia - 2) * 1440 * 4800),
                          "PAXMTSM": 10.0 if 540 <= m < 1140 else 1.0, "PAXQFM": 1.0 if (dia, m) == (2, 600) else 0.0,
                          "PAXPREDM": "3" if (dia == 3 and m == 700) else "1"})
    pyreadstat.write_xport(pd.DataFrame(filas), tmp_path / "PAXMIN_G.xpt", table_name="PAXMIN", file_format_version=5)
    dias = pd.DataFrame({"SEQN": [101, 101], "PAXDAYD": [2, 3], "PAXSSNDP": [0.0, 1440 * 4800.0],
                         "PAXMSTD": ["00:00:00", "00:00:00"]})
    p = perfiles_desde_paxmin([tmp_path / "PAXMIN_G.xpt"], dias, tam_bloque=1000)
    assert p["mims"].shape == (2, 1440)
    assert p["imputado"].sum() == 2 and p["imputado"][0, 600] and p["imputado"][1, 700]
    # Minuto imputado = media del mismo minuto en el otro día.
    assert p["mims"][0, 600] == 10.0 and p["mims"][0, 100] == 1.0
    r = resumen_por_persona(p["seqn"], p["mims"].astype(float), 60, 10, 5)
    assert np.isclose(r.loc[0, "M10"], 10.0)


def test_cox_invariante_a_escala_de_pesos():
    """Los coeficientes no dependen de la escala de los pesos (se normalizan a media 1)."""
    d = datos_sinteticos(800, 4)
    a = ajustar(d, ["X", "G"], pesos="PESO")
    b = ajustar(d.assign(PESO=d["PESO"] * 30000), ["X", "G"], pesos="PESO")
    assert np.allclose(a.modelo.params_, b.modelo.params_, atol=1e-6)


def test_cox_conserva_maxima_verosimilitud(monkeypatch):
    """Si el Newton-Raphson por defecto se detiene en un punto peor, se conserva el de mayor verosimilitud."""
    from lifelines import CoxPHFitter
    from linea1.models import cox as modulo

    d = datos_sinteticos(600, 5)
    referencia = ajustar(d, ["X", "G"], pesos="PESO")
    fit_original = CoxPHFitter.fit

    def fit_saboteado(self, *a, fit_options=None, **k):
        if fit_options is None:  # simula la falsa convergencia: se detiene tras un paso
            return fit_original(self, *a, fit_options={"max_steps": 1}, **k)
        return fit_original(self, *a, fit_options=fit_options, **k)

    monkeypatch.setattr(CoxPHFitter, "fit", fit_saboteado)
    antes = modulo.REINTENTOS["paso_corto"]
    a = ajustar(d, ["X", "G"], pesos="PESO")
    assert np.allclose(a.modelo.params_, referencia.modelo.params_, atol=1e-4)
    assert modulo.REINTENTOS["paso_corto"] == antes + 1
