"""U05 y U06: τ, PhenoAge sin PCR y biomarcadores de KDM por persona, sin mirar el desenlace.

Entradas: `data/processed/perfiles_minuto.npz` y `caracteristicas.parquet` (de scripts/04 --minuto),
cohorte y laboratorio. Escribe:
  data/processed/caracteristicas_completas.parquet  (no se versiona)
  reports/caracteristicas/caracteristicas.md        distribuciones, no estimables, correlaciones
Este script no lee MORTSTAT ni EVENTO (constitución C3.1; specs/unidades/U05).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from linea1.config import cargar_config
from linea1.data.revision import a_markdown
from linea1.features.actividad import leer_perfiles
from linea1.features.edad_biologica import BIOMARCADORES_KDM, cargar_laboratorio, phenoage_sin_pcr
from linea1.features.resiliencia import tau_desde_perfiles

COLUMNAS_SIN_DESENLACE = ["SEQN", "CICLO", "RIDAGEYR", "RIAGENDR", "WTMEC2YR"]


def construir(cfg: dict) -> pd.DataFrame:
    proc = cfg["rutas"]["processed"]
    cohorte = pd.read_parquet(proc / "cohorte_paso1.parquet", columns=COLUMNAS_SIN_DESENLACE)
    cohorte["EDAD"] = cohorte["RIDAGEYR"].astype(float)
    act = pd.read_parquet(proc / "caracteristicas.parquet")
    if "M10" not in act:
        raise RuntimeError("Faltan las características por minuto. Ejecute scripts/04_reproduccion_m10.py --minuto")
    p = leer_perfiles(proc / "perfiles_minuto.npz")
    res = cfg["resiliencia"]
    tau = tau_desde_perfiles(p, res)
    tau_amplia = tau_desde_perfiles(p, dict(res, ventana_inicio_min=360, ventana_fin_min=1320))
    tau_amplia = tau_amplia[["SEQN", "TAU"]].rename(columns={"TAU": "TAU_0622"})
    imputados = pd.DataFrame({"SEQN": p["seqn"], "PCT_IMPUTADO": p["imputado"].mean(axis=1) * 100})
    imputados = imputados.groupby("SEQN").mean().reset_index()

    lab = cargar_laboratorio(cfg)
    d = cohorte.merge(act, on="SEQN", how="left").merge(tau, on="SEQN", how="left")
    d = d.merge(tau_amplia, on="SEQN", how="left").merge(imputados, on="SEQN", how="left")
    d = d.merge(lab, on="SEQN", how="left")
    d["PHENOAGE_SIN_PCR"] = phenoage_sin_pcr(d)
    d["LOG_TAU"] = np.log(d["TAU"])
    d["LOG_TAU_0622"] = np.log(d["TAU_0622"])
    d.to_parquet(proc / "caracteristicas_completas.parquet", index=False)
    return d


def reporte(d: pd.DataFrame, cfg: dict) -> str:
    n = len(d)
    motivos = d["TAU_MOTIVO_NO_ESTIMABLE"].replace("", "estimable").value_counts().rename_axis("motivo")
    motivos = motivos.reset_index(name="n")
    motivos["pct"] = (100 * motivos["n"] / n).round(2)
    cols = ["PHI", "TAU", "LOG_TAU", "TAU_0622", "N_PARES", "PCT_IMPUTADO", "M10", "M10_HORA", "TMIMS",
            "PHENOAGE_SIN_PCR", "EDAD"]
    desc = d[cols].describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.99]).T.round(3).reset_index(names="variable")
    corr = d[["LOG_TAU", "LOG_TAU_0622", "M10", "TMIMS", "RA", "PHENOAGE_SIN_PCR", "EDAD", "PCT_IMPUTADO",
              "N_PARES"]].corr(method="spearman").round(3).reset_index(names="variable")
    completos = d.dropna(subset=["M10", "LOG_TAU", "PHENOAGE_SIN_PCR"] + BIOMARCADORES_KDM)
    tau_ciclo = d.groupby("CICLO")["LOG_TAU"].describe().round(3).reset_index()
    md = [
        "# Características de U05 y U06 (sin desenlace)",
        "",
        "Generado por `scripts/05_caracteristicas.py`. No usa el estado vital (constitución C3.1).",
        f"Definición de τ: ADR-0010 (ventana {cfg['resiliencia']['ventana_inicio_min'] // 60:02d}:00-"
        f"{cfg['resiliencia']['ventana_fin_min'] // 60:02d}:00). PhenoAge sin PCR y KDM: ADR-0009.",
        "",
        f"- Cohorte: n = {n}.",
        f"- Casos completos para el análisis principal (M10, τ, PhenoAge y biomarcadores de KDM): "
        f"**{len(completos)}**.",
        "",
        "## τ estimable y motivos",
        a_markdown(motivos),
        "",
        "## Distribuciones",
        a_markdown(desc),
        "",
        "## log τ por ciclo",
        a_markdown(tau_ciclo),
        "",
        "## Correlaciones de Spearman",
        a_markdown(corr),
        "",
    ]
    return "\n".join(md)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252 y no imprime τ ni Δ
    parser = argparse.ArgumentParser(description="U05 y U06: características sin desenlace.")
    parser.add_argument("--config", default=None)
    args = parser.parse_args()
    cfg = cargar_config(args.config)
    d = construir(cfg)
    dir_rep: Path = cfg["rutas"]["reportes"] / "caracteristicas"
    dir_rep.mkdir(parents=True, exist_ok=True)
    md = reporte(d, cfg)
    (dir_rep / "caracteristicas.md").write_text(md + "\n", encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
