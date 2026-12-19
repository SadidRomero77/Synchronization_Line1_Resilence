"""U07 y U08: análisis principal preregistrado (docs/preregistro.md, ADR-0011).

Ejecuta, sobre los casos completos:
  1. Escalera Cox M0-M3 más M1T (M1 + τ), TAU_SOLO y M10_SOLO: 100 repeticiones × 10 pliegues.
  2. M4 (RSF) y M5 (DeepSurv) en las 10 primeras particiones; regla de la escalera frente a M3.
  3. H1: ΔC(M3 − M2), con IC 95 % por bootstrap de participantes (pliegues agrupados por persona).
  4. HR de log τ por desviación estándar en el Cox M3 ajustado en toda la muestra (errores robustos).
  5. Controles negativos: τ permutado dentro del ciclo (NC1) y variable de ruido (NC2).
  6. Sensibilidades S1-S6.
Escribe reports/modelos/evaluacion.md y sus .csv.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from linea1.config import cargar_config
from linea1.data.revision import a_markdown
from linea1.evaluation.concordancia import concordancia, pliegues_estratificados
from linea1.features.edad_biologica import BIOMARCADORES_KDM, ajustar_kdm, aplicar_kdm
from linea1.models import cox
from linea1.models.escalera import BASE, PELDANOS, ajustar_y_predecir, diferencia, evaluar, preparar_pliegue

EXTRA_COX = {
    "M1T": ("cox", BASE + ["M10", "LOG_TAU"]),
    "TAU_SOLO": ("cox", ["LOG_TAU"]),
    "M10_SOLO": ("cox", ["M10"]),
}
CLINICAS = ["PROBLEMA_MOVILIDAD", "SALUD_GENERAL", "TABAQUISMO", "DIABETES", "ALCOHOL", "EDUCACION", "IMC"]


def datos_analiticos(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    proc = cfg["rutas"]["processed"]
    cohorte = pd.read_parquet(proc / "cohorte_paso1.parquet")
    feats = pd.read_parquet(proc / "caracteristicas_completas.parquet")
    feats = feats.drop(columns=[c for c in feats.columns if c in cohorte.columns and c != "SEQN"])
    d = cohorte.merge(feats, on="SEQN", how="left")
    d["PESO"] = d["WTMEC2YR"] / 2
    d["EVENTO_TODAS"] = (d["MORTSTAT"] == 1).astype(int)
    flujo = [("Cohorte (ADR-0005)", len(d), int(d["EVENTO"].sum()))]
    for etiqueta, cols in (("Con M10 por minuto", ["M10"]), ("Con τ estimable", ["LOG_TAU"]),
                           ("Con PhenoAge sin PCR", ["PHENOAGE_SIN_PCR"]),
                           ("Con biomarcadores de KDM", BIOMARCADORES_KDM)):
        d = d.dropna(subset=cols)
        flujo.append((etiqueta, len(d), int(d["EVENTO"].sum())))
    return d.reset_index(drop=True), pd.DataFrame(flujo, columns=["paso", "n", "eventos"])


def resumen_modelos(m: pd.DataFrame) -> pd.DataFrame:
    """Media de pliegues por repetición; luego media e intervalo 2,5-97,5 % entre repeticiones."""
    metricas = [c for c in m.columns if c not in ("repeticion", "pliegue", "modelo")]
    por_rep = m.groupby(["modelo", "repeticion"])[metricas].mean()
    filas = []
    for modelo, sub in por_rep.groupby(level="modelo"):
        fila = {"modelo": modelo, "repeticiones": len(sub)}
        for c in metricas:
            fila[c] = round(sub[c].mean(), 4)
            fila[f"{c}_p2_5"] = round(sub[c].quantile(0.025), 4)
            fila[f"{c}_p97_5"] = round(sub[c].quantile(0.975), 4)
        filas.append(fila)
    return pd.DataFrame(filas)


def bootstrap_delta(d: pd.DataFrame, a: str, b: str, modelos: dict, *, B: int, pliegues: int, semilla: int,
                    pesos: str | None) -> np.ndarray:
    """ΔC(a − b) en B remuestreos de participantes; cada persona remuestreada cae en un solo pliegue."""
    rng = np.random.default_rng(semilla)
    deltas = []
    for _ in range(B):
        idx = rng.integers(0, len(d), len(d))
        db = d.iloc[idx].reset_index(drop=True)
        unicos = np.unique(idx)
        f_unico = pliegues_estratificados(d["EVENTO"].to_numpy()[unicos], pliegues, rng)
        mapa = dict(zip(unicos, f_unico))
        asign = np.array([mapa[i] for i in idx])
        c = {a: [], b: []}
        for f in range(pliegues):
            tr, te = preparar_pliegue(db[asign != f], db[asign == f])
            for nombre in (a, b):
                familia, pred = modelos[nombre]
                r, _ = ajustar_y_predecir(familia, tr, te, pred, pesos, semilla, [60.0])
                c[nombre].append(concordancia(te["TIEMPO_MESES"], te["EVENTO"], r, te[pesos] if pesos else None))
        deltas.append(np.mean(c[a]) - np.mean(c[b]))
    return np.array(deltas)


def permutacion_tau(d: pd.DataFrame, *, P: int, pliegues: int, semilla: int, pesos: str | None) -> np.ndarray:
    """NC1: ΔC(M3 − M2) con log τ permutado dentro del ciclo, en la partición de la repetición 0."""
    rng = np.random.default_rng(semilla + 777)
    asign = pliegues_estratificados(d["EVENTO"].to_numpy(), pliegues, np.random.default_rng(semilla))
    preparados = [preparar_pliegue(d[asign != f], d[asign == f]) for f in range(pliegues)]
    c_m2 = []
    for tr, te in preparados:
        r, _ = ajustar_y_predecir("cox", tr, te, PELDANOS["M2"][1], pesos, semilla, [60.0])
        c_m2.append(concordancia(te["TIEMPO_MESES"], te["EVENTO"], r, te[pesos] if pesos else None))
    deltas = []
    for _ in range(P):
        perm = d["LOG_TAU"].copy()
        for _ciclo, idx in d.groupby("CICLO").groups.items():
            perm.loc[idx] = rng.permutation(perm.loc[idx].to_numpy())
        c_m3 = []
        for tr, te in preparados:
            tr2, te2 = tr.assign(LOG_TAU=perm.loc[tr.index]), te.assign(LOG_TAU=perm.loc[te.index])
            r, _ = ajustar_y_predecir("cox", tr2, te2, PELDANOS["M3"][1], pesos, semilla, [60.0])
            c_m3.append(concordancia(te2["TIEMPO_MESES"], te2["EVENTO"], r, te2[pesos] if pesos else None))
        deltas.append(np.mean(c_m3) - np.mean(c_m2))
    return np.array(deltas)


def hr_tau(d: pd.DataFrame, pesos: str | None) -> dict[str, float]:
    """HR por DE de log τ en el Cox M3 ajustado en toda la muestra (KDM con toda la muestra)."""
    dd = d.assign(KDM=aplicar_kdm(ajustar_kdm(d), d))
    a = cox.ajustar(dd, PELDANOS["M3"][1], pesos=pesos, robusto=True)
    s = a.modelo.summary.loc["LOG_TAU"]
    return {"hr_por_de": float(np.exp(s["coef"])), "ic95_inf": float(np.exp(s["coef lower 95%"])),
            "ic95_sup": float(np.exp(s["coef upper 95%"])), "p": float(s["p"])}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252 y no imprime τ ni Δ
    parser = argparse.ArgumentParser(description="Análisis principal preregistrado.")
    parser.add_argument("--config", default=None)
    parser.add_argument("--rapido", action="store_true", help="Pocas repeticiones (solo para probar el código)")
    args = parser.parse_args()
    cfg = cargar_config(args.config)
    val, an = cfg["validacion"], dict(cfg["analisis"])
    if args.rapido:
        an.update(repeticiones_cox=2, repeticiones_ml=1, repeticiones_sensibilidad=1, bootstrap=3, permutaciones=3)
    pesos = "PESO" if val["ponderar_diseno"] else None
    hz = [float(h) for h in val["horizontes_meses"]]
    k, sem = val["pliegues"], val["semilla"]
    dir_rep: Path = cfg["rutas"]["reportes"] / "modelos"
    dir_rep.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()

    def paso(msg):
        print(f"[{(time.monotonic() - t0) / 60:5.1f} min] {msg}", flush=True)

    d, flujo = datos_analiticos(cfg)
    paso(f"Datos: n = {len(d)}, eventos = {int(d['EVENTO'].sum())}")

    cox_modelos = {k_: v for k_, v in PELDANOS.items() if v[0] == "cox"} | EXTRA_COX
    paso("Escalera Cox")
    m_cox = evaluar(d, cox_modelos, pliegues=k, repeticiones=an["repeticiones_cox"], semilla=sem, pesos=pesos,
                    horizontes=hz)
    paso("RSF y DeepSurv")
    m_ml = evaluar(d, {n: PELDANOS[n] for n in ("M3", "M4", "M5")}, pliegues=k, repeticiones=an["repeticiones_ml"],
                   semilla=sem, pesos=pesos, horizontes=hz)
    m_ml = m_ml[m_ml["modelo"] != "M3"]
    metricas = pd.concat([m_cox, m_ml], ignore_index=True)
    metricas.to_csv(dir_rep / "metricas_por_pliegue.csv", index=False)
    resumen = resumen_modelos(metricas)
    resumen.to_csv(dir_rep / "resumen_modelos.csv", index=False)

    h = int(max(hz))
    d_c = diferencia(m_cox, "M3", "M2")
    d_auc = diferencia(m_cox, "M3", "M2", f"auc_{h}")
    d_ece = diferencia(m_cox, "M3", "M2", f"ece_{h}")
    d_h2 = diferencia(m_cox, "M1T", "M1")
    paso("Bootstrap de ΔC(M3 − M2)")
    boot = bootstrap_delta(d, "M3", "M2", PELDANOS, B=an["bootstrap"], pliegues=k, semilla=sem, pesos=pesos)
    ic = (float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)))
    hr = hr_tau(d, pesos)

    paso("Controles negativos")
    nulos = permutacion_tau(d, P=an["permutaciones"], pliegues=k, semilla=sem, pesos=pesos)
    delta_rep0 = float(d_c.iloc[0])
    p_perm = (1 + int((nulos >= delta_rep0).sum())) / (len(nulos) + 1)
    rng = np.random.default_rng(sem + 99)
    d_ruido = d.assign(RUIDO=rng.normal(size=len(d)))
    m_nc2 = evaluar(d_ruido, {"M2": PELDANOS["M2"], "M2_RUIDO": ("cox", PELDANOS["M2"][1] + ["RUIDO"])},
                    pliegues=k, repeticiones=an["repeticiones_sensibilidad"], semilla=sem, pesos=pesos,
                    horizontes=hz, solo_c=True)
    nc2 = diferencia(m_nc2, "M2_RUIDO", "M2")

    paso("Sensibilidades")
    rs = an["repeticiones_sensibilidad"]
    m2, m3 = PELDANOS["M2"][1], PELDANOS["M3"][1]
    lm = an["landmark_meses"]
    d_lm = d[d["TIEMPO_MESES"] > lm].assign(TIEMPO_MESES=lambda x: x["TIEMPO_MESES"] - lm)
    sens_def = {
        "S1 sin pesos de diseño": (d, {"M2": ("cox", m2), "M3": ("cox", m3)}, None, "EVENTO"),
        "S2 todas las causas (accidentes como evento)": (d, {"M2": ("cox", m2), "M3": ("cox", m3)}, pesos,
                                                         "EVENTO_TODAS"),
        f"S3 landmark {lm} meses": (d_lm, {"M2": ("cox", m2), "M3": ("cox", m3)}, pesos, "EVENTO"),
        "S4 τ con ventana 06:00-22:00": (d.dropna(subset=["LOG_TAU_0622"]).assign(LOG_TAU=lambda x: x["LOG_TAU_0622"]),
                                         {"M2": ("cox", m2), "M3": ("cox", m3)}, pesos, "EVENTO"),
        "S5 M10 en log(1 + MIMS)": (d, {"M2": ("cox", [c if c != "M10" else "M10_LOG" for c in m2]),
                                        "M3": ("cox", [c if c != "M10" else "M10_LOG" for c in m3])}, pesos, "EVENTO"),
        "S6 con covariables clínicas de la referencia": (d, {"M2": ("cox", m2 + CLINICAS), "M3": ("cox", m3 + CLINICAS)},
                                                         pesos, "EVENTO"),
    }
    filas_s = []
    for nombre, (ds, mods, ps, ev) in sens_def.items():
        ms = evaluar(ds.reset_index(drop=True), mods, pliegues=k, repeticiones=rs, semilla=sem, pesos=ps,
                     horizontes=hz, solo_c=True, evento=ev)
        dd_ = diferencia(ms, "M3", "M2")
        c2 = ms[ms["modelo"] == "M2"]["c"].mean()
        filas_s.append({"sensibilidad": nombre, "n": len(ds), "eventos": int(ds[ev].sum()), "c_M2": round(c2, 4),
                        "delta_c_M3_M2": round(dd_.mean(), 4), "p2_5": round(dd_.quantile(0.025), 4),
                        "p97_5": round(dd_.quantile(0.975), 4)})
        paso(f"  {nombre}: ΔC = {dd_.mean():+.4f}")
    sens = pd.DataFrame(filas_s)
    sens.to_csv(dir_rep / "sensibilidades.csv", index=False)

    # Regla de la escalera (C, AUC y ECE en el horizonte principal), en las mismas 10 particiones.
    base_ml = m_cox[(m_cox["modelo"] == "M3") & (m_cox["repeticion"] < an["repeticiones_ml"])]
    filas_r = []
    for nombre in ("M4", "M5"):
        sub = metricas[metricas["modelo"] == nombre]
        mejor_c = sub["c"].mean() > base_ml["c"].mean()
        mejor_auc = sub[f"auc_{h}"].mean() > base_ml[f"auc_{h}"].mean()
        mejor_ece = sub[f"ece_{h}"].mean() < base_ml[f"ece_{h}"].mean()
        filas_r.append({"modelo": nombre, "c": round(sub["c"].mean(), 4), "c_M3": round(base_ml["c"].mean(), 4),
                        f"auc_{h}": round(sub[f"auc_{h}"].mean(), 4), f"auc_{h}_M3": round(base_ml[f"auc_{h}"].mean(), 4),
                        f"ece_{h}": round(sub[f"ece_{h}"].mean(), 4), f"ece_{h}_M3": round(base_ml[f"ece_{h}"].mean(), 4),
                        "se_conserva": bool(mejor_c and mejor_auc and mejor_ece)})
    regla = pd.DataFrame(filas_r)

    apoya = (ic[0] > 0) and (d_auc.mean() >= 0) and (d_ece.mean() <= 0.01)
    resultado = pd.DataFrame([
        {"cantidad": "ΔC(M3 − M2), media de 100 repeticiones", "valor": round(d_c.mean(), 4),
         "intervalo": f"{d_c.quantile(0.025):.4f} a {d_c.quantile(0.975):.4f} (entre repeticiones)"},
        {"cantidad": "ΔC(M3 − M2), IC 95 % bootstrap", "valor": round(float(np.mean(boot)), 4),
         "intervalo": f"{ic[0]:.4f} a {ic[1]:.4f}"},
        {"cantidad": f"ΔAUC {h} meses (M3 − M2)", "valor": round(d_auc.mean(), 4),
         "intervalo": f"{d_auc.quantile(0.025):.4f} a {d_auc.quantile(0.975):.4f}"},
        {"cantidad": f"ΔECE {h} meses (M3 − M2; negativo = mejor)", "valor": round(d_ece.mean(), 4),
         "intervalo": f"{d_ece.quantile(0.025):.4f} a {d_ece.quantile(0.975):.4f}"},
        {"cantidad": "H2: ΔC(M1 + τ − M1)", "valor": round(d_h2.mean(), 4),
         "intervalo": f"{d_h2.quantile(0.025):.4f} a {d_h2.quantile(0.975):.4f}"},
        {"cantidad": "HR de log τ por DE en M3 (toda la muestra)", "valor": round(hr["hr_por_de"], 3),
         "intervalo": f"{hr['ic95_inf']:.3f} a {hr['ic95_sup']:.3f}; p = {hr['p']:.4f}"},
        {"cantidad": "NC1: p de permutación de τ (repetición 0)", "valor": round(p_perm, 4),
         "intervalo": f"ΔC observado {delta_rep0:+.4f}; nulo medio {nulos.mean():+.4f}, p97,5 {np.percentile(nulos, 97.5):+.4f}"},
        {"cantidad": "NC2: ΔC(M2 + ruido − M2)", "valor": round(nc2.mean(), 4),
         "intervalo": f"{nc2.quantile(0.025):.4f} a {nc2.quantile(0.975):.4f}"},
    ])
    resultado.to_csv(dir_rep / "hipotesis.csv", index=False)

    tabla = resumen[["modelo", "repeticiones", "c", "c_p2_5", "c_p97_5"] +
                    [c for c in resumen.columns if c.startswith(("auc_", "ece_", "brier_")) and "_p" not in c]]
    orden = ["M0", "M1", "M2", "M3", "M4", "M5", "M1T", "M10_SOLO", "TAU_SOLO"]
    tabla = tabla.set_index("modelo").reindex([o for o in orden if o in set(tabla["modelo"])]).reset_index()
    md = [
        "# Evaluación preregistrada: τ frente a M10 y PhenoAge sin PCR",
        "",
        "Generado por `scripts/06_analisis_principal.py`. Preregistro: `docs/preregistro.md` (ADR-0011).",
        f"Pesos de diseño = {val['ponderar_diseno']}; {k} pliegues; semilla {sem}; horizontes {hz} meses.",
        "",
        "## Flujo de casos completos",
        a_markdown(flujo),
        "",
        "## Hipótesis principal (H1): ¿τ añade capacidad predictiva a M10 y PhenoAge sin PCR?",
        "",
        f"Criterio preregistrado: IC 95 % bootstrap de ΔC(M3 − M2) con límite inferior > 0, ΔAUC {h} ≥ 0 y "
        f"ΔECE {h} ≤ 0,01. **Resultado: {'se cumple' if apoya else 'no se cumple'}.**",
        "",
        a_markdown(resultado),
        "",
        "## Escalera de modelos",
        a_markdown(tabla),
        "",
        "Peldaños: M0 edad, sexo y ciclo; M1 + M10; M2 + PhenoAge sin PCR + KDM; M3 + log τ; M4 RSF y M5 "
        "DeepSurv con las variables de M3. M1T = M1 + log τ. `*_SOLO`: Cox univariado.",
        "",
        "## Regla de la escalera (aprendizaje automático frente a M3, en las mismas particiones)",
        a_markdown(regla),
        "",
        "## Sensibilidades (ΔC de M3 − M2)",
        a_markdown(sens),
        "",
        "## Desviaciones y notas de implementación",
        "",
        "- Pesos de diseño reescalados a media 1 dentro de cada ajuste de Cox (no cambia los coeficientes; "
        "evita desbordes numéricos). Verificado en `tests/test_evaluacion_actividad.py`.",
        f"- Ajustes de Cox en que el Newton-Raphson por defecto de lifelines no llegó al máximo y se usó el de paso "
        f"corto (mayor log-verosimilitud, mismo estimador): {cox.REINTENTOS['paso_corto']}; "
        f"con penalización ridge {cox.PENALIZACION_RESCATE}: {cox.REINTENTOS['penalizado']}.",
        "",
        "Limitaciones: PhenoAge sin PCR; KDM entrenado en la cohorte; se excluye a los de 80 años o más; "
        "mortalidad pública hasta 2019; AUC, ECE y Brier sin pesos de diseño; cambio de analizador de "
        "hemograma entre ciclos (el ciclo entra como covariable).",
    ]
    (dir_rep / "evaluacion.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    paso("Listo")
    print("\n".join(md[8:13]))


if __name__ == "__main__":
    main()
