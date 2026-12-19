"""U07: modelos de aprendizaje automático de la escalera, con la interfaz común (ADR-0011).

- Bosque aleatorio de supervivencia (scikit-survival). Hiperparámetros fijados antes del preregistro.
- DeepSurv (Katzman et al., 2018): perceptrón multicapa con la verosimilitud parcial de Cox (Breslow,
  ponderada), implementado en PyTorch. Supervivencia con el riesgo base de Breslow del entrenamiento.

Las variables se codifican y estandarizan con la partición de entrenamiento (`cox._diseno`).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import torch
from sksurv.ensemble import RandomSurvivalForest
from sksurv.util import Surv

from linea1.models.cox import _diseno

HIPER_RSF = {"n_estimators": 300, "min_samples_leaf": 15, "max_features": "sqrt"}
HIPER_DEEPSURV = {"capas": (32, 32), "abandono": 0.2, "decaimiento": 1e-3, "tasa": 1e-3, "epocas": 300,
                  "paciencia": 20, "fraccion_validacion": 0.2}


@dataclass
class Codificador:
    numericas: list[str]
    categoricas: dict[str, list]
    medias: pd.Series
    desvios: pd.Series
    columnas: list[str]

    def transformar(self, df: pd.DataFrame) -> np.ndarray:
        x = _diseno(df, self.numericas, self.categoricas, self.medias, self.desvios)
        return x.reindex(columns=self.columnas, fill_value=0.0).to_numpy(dtype=np.float32)


def ajustar_codificador(df: pd.DataFrame, predictores: list[str]) -> Codificador:
    numericas = [c for c in predictores if pd.api.types.is_numeric_dtype(df[c])]
    categoricas = {c: sorted(df[c].dropna().unique().tolist(), key=str) for c in predictores if c not in numericas}
    medias = df[numericas].mean()
    desvios = df[numericas].std(ddof=0).replace(0, 1.0)
    columnas = list(_diseno(df.head(1), numericas, categoricas, medias, desvios).columns)
    return Codificador(numericas, categoricas, medias, desvios, columnas)


# ------------------------------------------------------------------ bosque aleatorio de supervivencia
@dataclass
class RSFAjustado:
    modelo: RandomSurvivalForest
    cod: Codificador


def ajustar_rsf(entrenamiento: pd.DataFrame, predictores: list[str], *, pesos: str | None, semilla: int,
                tiempo="TIEMPO_MESES", evento="EVENTO") -> RSFAjustado:
    cod = ajustar_codificador(entrenamiento, predictores)
    y = Surv.from_arrays(entrenamiento[evento].astype(bool), entrenamiento[tiempo].astype(float))
    m = RandomSurvivalForest(**HIPER_RSF, n_jobs=-1, random_state=semilla)
    m.fit(cod.transformar(entrenamiento), y,
          sample_weight=entrenamiento[pesos].to_numpy() / entrenamiento[pesos].mean() if pesos else None)
    return RSFAjustado(m, cod)


def riesgo_rsf(a: RSFAjustado, prueba: pd.DataFrame) -> np.ndarray:
    return a.modelo.predict(a.cod.transformar(prueba))


def supervivencia_rsf(a: RSFAjustado, prueba: pd.DataFrame, tiempos: list[float]) -> pd.DataFrame:
    fs = a.modelo.predict_survival_function(a.cod.transformar(prueba))
    tmax = a.modelo.unique_times_.max()
    return pd.DataFrame([[f(min(t, tmax)) for t in tiempos] for f in fs], index=prueba.index, columns=list(tiempos))


# ------------------------------------------------------------------ DeepSurv
class _Red(torch.nn.Module):
    def __init__(self, entradas: int, capas: tuple[int, ...], abandono: float):
        super().__init__()
        bloques, previo = [], entradas
        for n in capas:
            bloques += [torch.nn.Linear(previo, n), torch.nn.ReLU(), torch.nn.Dropout(abandono)]
            previo = n
        bloques.append(torch.nn.Linear(previo, 1, bias=False))
        self.red = torch.nn.Sequential(*bloques)

    def forward(self, x):
        return self.red(x).squeeze(-1)


def perdida_cox(eta: torch.Tensor, tiempo: torch.Tensor, evento: torch.Tensor, peso: torch.Tensor) -> torch.Tensor:
    """−log verosimilitud parcial de Cox ponderada (Breslow), normalizada por el peso de los eventos."""
    orden = torch.argsort(tiempo, descending=True)
    eta, tiempo, evento, peso = eta[orden], tiempo[orden], evento[orden], peso[orden]
    # Suma acumulada de w·exp(η) sobre los que tienen tiempo ≥ t (orden descendente).
    log_riesgo = torch.logcumsumexp(eta + torch.log(peso), dim=0)
    # Con empates de tiempo, el conjunto de riesgo incluye a todos los empatados: se toma el último índice.
    t_np = tiempo.detach().cpu().numpy()
    ultimo = np.searchsorted(-t_np, -t_np, side="right") - 1
    log_riesgo = log_riesgo[torch.as_tensor(ultimo)]
    w_ev = peso * evento
    return -((eta - log_riesgo) * w_ev).sum() / w_ev.sum().clamp(min=1e-8)


@dataclass
class DeepSurvAjustado:
    red: _Red
    cod: Codificador
    tiempos_base: np.ndarray
    riesgo_acum_base: np.ndarray


def ajustar_deepsurv(entrenamiento: pd.DataFrame, predictores: list[str], *, pesos: str | None, semilla: int,
                     tiempo="TIEMPO_MESES", evento="EVENTO") -> DeepSurvAjustado:
    h = HIPER_DEEPSURV
    torch.manual_seed(semilla)
    rng = np.random.default_rng(semilla)
    cod = ajustar_codificador(entrenamiento, predictores)
    x = torch.as_tensor(cod.transformar(entrenamiento))
    t = torch.as_tensor(entrenamiento[tiempo].to_numpy(dtype=np.float32))
    e = torch.as_tensor(entrenamiento[evento].to_numpy(dtype=np.float32))
    w_np = entrenamiento[pesos].to_numpy(dtype=np.float32) if pesos else np.ones(len(entrenamiento), np.float32)
    w = torch.as_tensor(w_np / w_np.mean())
    val = rng.random(len(entrenamiento)) < h["fraccion_validacion"]
    tr, va = torch.as_tensor(~val), torch.as_tensor(val)

    red = _Red(x.shape[1], h["capas"], h["abandono"])
    opt = torch.optim.Adam(red.parameters(), lr=h["tasa"], weight_decay=h["decaimiento"])
    mejor, mejor_estado, sin_mejora = float("inf"), None, 0
    for _ in range(h["epocas"]):
        red.train()
        opt.zero_grad()
        perdida = perdida_cox(red(x[tr]), t[tr], e[tr], w[tr])
        perdida.backward()
        opt.step()
        red.eval()
        with torch.no_grad():
            pv = float(perdida_cox(red(x[va]), t[va], e[va], w[va]))
        if pv < mejor - 1e-4:
            mejor, sin_mejora = pv, 0
            mejor_estado = {k: v.clone() for k, v in red.state_dict().items()}
        else:
            sin_mejora += 1
            if sin_mejora >= h["paciencia"]:
                break
    if mejor_estado is not None:
        red.load_state_dict(mejor_estado)
    red.eval()
    with torch.no_grad():
        eta = red(x).numpy().astype(float)
    # Riesgo acumulado base de Breslow con pesos.
    tt, ee, ww = t.numpy(), e.numpy(), w.numpy()
    tiempos = np.unique(tt[ee == 1])
    pe = ww * np.exp(eta)
    h0 = np.array([(ww[(tt == u) & (ee == 1)]).sum() / pe[tt >= u].sum() for u in tiempos])
    return DeepSurvAjustado(red, cod, tiempos, np.cumsum(h0))


def riesgo_deepsurv(a: DeepSurvAjustado, prueba: pd.DataFrame) -> np.ndarray:
    with torch.no_grad():
        return a.red(torch.as_tensor(a.cod.transformar(prueba))).numpy().astype(float)


def supervivencia_deepsurv(a: DeepSurvAjustado, prueba: pd.DataFrame, tiempos: list[float]) -> pd.DataFrame:
    eta = riesgo_deepsurv(a, prueba)
    h0 = [a.riesgo_acum_base[a.tiempos_base <= t][-1] if (a.tiempos_base <= t).any() else 0.0 for t in tiempos]
    s = np.exp(-np.outer(np.exp(eta), h0))
    return pd.DataFrame(s, index=prueba.index, columns=list(tiempos))
