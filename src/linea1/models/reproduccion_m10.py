"""U03: reproducción del C de M10 de la referencia (Leroux et al., 2024; ADR-0006).

Calcula las características de actividad por hora (PAXHR) y, si se pide y PAXMIN está descargado,
por minuto; ajusta un Cox univariado ponderado por cada predictor y estima su C con validación
cruzada repetida (ADR-0008). Escribe:
  data/processed/perfiles_minuto.npz        perfiles por minuto de los días válidos (no se versiona)
  data/processed/caracteristicas.parquet    M10, L5, RA, TMIMS por persona (no se versiona)
  reports/modelos/reproduccion_m10.md       C de cada predictor frente a la referencia (--minuto)
  reports/modelos/reproduccion_m10_hora.md  lo mismo con PAXHR (sin --minuto)
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

from linea1.config import cargar_config
from linea1.data.lectura import leer_xpt
from linea1.data.revision import a_markdown, marcar_dias_validos
from linea1.evaluation.concordancia import c_validacion_cruzada
from linea1.features.actividad import (actividad_desde_paxhr, actividad_desde_perfiles_minuto, guardar_perfiles,
                                       leer_perfiles, perfiles_desde_paxmin)
from linea1.models.cox import ajustar_predecir

# C univariados de la referencia (tabla 2 de Leroux et al., 2024), para comparar.
REFERENCIA = {
    "M10": 0.697, "TMIMS": 0.686, "M10_LOG": 0.684, "EDAD": 0.676, "PROBLEMA_MOVILIDAD": 0.672,
    "SALUD_GENERAL": 0.657, "TLOG": 0.653, "RA": 0.652, "RA_LOG": 0.647, "L5_LOG": 0.593, "DIABETES": 0.592,
    "TABAQUISMO": 0.588, "EDUCACION": 0.568, "L5": 0.565, "ENF_CORONARIA": 0.554, "INFARTO": 0.548,
    "ALCOHOL": 0.546, "MUJER": 0.544, "ICC": 0.543, "CANCER": 0.537, "ACV": 0.536, "RAZA": 0.523, "IMC": 0.522,
}
TOLERANCIA = 0.01


def preparar_cohorte(cfg: dict) -> pd.DataFrame:
    ruta = cfg["rutas"]["processed"] / "cohorte_paso1.parquet"
    if not ruta.exists():
        raise FileNotFoundError(f"Falta {ruta}. Ejecute primero scripts/02_revision_inicial.py")
    c = pd.read_parquet(ruta)
    c["EDAD"] = c["RIDAGEYR"].astype(float)
    c["PESO"] = c["WTMEC2YR"] / 2
    return c


def dias_validos_cohorte(cfg: dict, cohorte: pd.DataFrame) -> pd.DataFrame:
    raw, interim = cfg["rutas"]["raw"], cfg["rutas"]["interim"]
    dias = pd.concat([leer_xpt(raw / f"PAXDAY_{c}.xpt", interim) for c in ("G", "H")], ignore_index=True)
    dias = dias[dias["SEQN"].isin(cohorte["SEQN"])].copy()
    coh = cfg["cohorte"]
    dias["VALIDO"] = marcar_dias_validos(dias, coh["regla_dia_valido"], coh["solo_dias_completos"])
    return dias


def caracteristicas(cfg: dict, cohorte: pd.DataFrame, minuto: bool) -> pd.DataFrame:
    raw, interim, proc = cfg["rutas"]["raw"], cfg["rutas"]["interim"], cfg["rutas"]["processed"]
    coh, act = cfg["cohorte"], cfg["actividad"]
    dias = dias_validos_cohorte(cfg, cohorte)
    paxhr = pd.concat([leer_xpt(raw / f"PAXHR_{c}.xpt", interim) for c in ("G", "H")], ignore_index=True)
    hora = actividad_desde_paxhr(paxhr, dias, cohorte["SEQN"], coh, act)
    hora = hora.rename(columns={c: f"{c}_HORA" for c in hora.columns if c != "SEQN"})
    res = cohorte[["SEQN"]].merge(hora, on="SEQN", how="left")

    if minuto:
        ruta_perfiles = proc / "perfiles_minuto.npz"
        if ruta_perfiles.exists():
            p = leer_perfiles(ruta_perfiles)
        else:
            rutas = [raw / "PAXMIN_G.xpt", raw / "PAXMIN_H.xpt"]
            faltan = [r for r in rutas if not r.exists()]
            if faltan:
                raise FileNotFoundError(f"Faltan {faltan}. Ejecute scripts/01_descargar_datos.py --minuto")
            t0 = time.monotonic()
            print("Leyendo PAXMIN por bloques (puede tardar)...", flush=True)
            p = perfiles_desde_paxmin(rutas, dias[dias["VALIDO"]])
            guardar_perfiles(p, ruta_perfiles)
            print(f"  perfiles listos en {(time.monotonic() - t0) / 60:.1f} min", flush=True)
        res = res.merge(actividad_desde_perfiles_minuto(p, act), on="SEQN", how="left")
    res.to_parquet(proc / "caracteristicas.parquet", index=False)
    return res


def tabla_c(datos: pd.DataFrame, predictores: list[str], val: dict) -> pd.DataFrame:
    filas = []
    pesos = "PESO" if val["ponderar_diseno"] else None
    for p in predictores:
        t0 = time.monotonic()
        r = c_validacion_cruzada(datos, ajustar_predecir([p], pesos), tiempo="TIEMPO_MESES", evento="EVENTO",
                                 pesos=pesos, pliegues=val["pliegues"], repeticiones=val["repeticiones"],
                                 semilla=val["semilla"]).resumen()
        ref = REFERENCIA.get(p.removesuffix("_HORA"))
        filas.append({"predictor": p, **{k: round(v, 4) for k, v in r.items()},
                      "c_referencia": ref, "diferencia": round(r["c"] - ref, 4) if ref else pd.NA})
        print(f"  {p:20s} C = {r['c']:.4f}  ({time.monotonic() - t0:.0f} s)", flush=True)
    return pd.DataFrame(filas).sort_values("c", ascending=False).reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="U03: reproducción del C de M10.")
    parser.add_argument("--config", default=None)
    parser.add_argument("--minuto", action="store_true", help="Usa PAXMIN (resolución de la referencia)")
    parser.add_argument("--repeticiones", type=int, default=None, help="Sobrescribe validacion.repeticiones")
    args = parser.parse_args()

    cfg = cargar_config(args.config)
    val = dict(cfg["validacion"])
    if args.repeticiones:
        val["repeticiones"] = args.repeticiones
    cohorte = preparar_cohorte(cfg)
    print(f"Cohorte: n = {len(cohorte)}, eventos = {int(cohorte['EVENTO'].sum())}", flush=True)
    feats = caracteristicas(cfg, cohorte, args.minuto)
    datos = cohorte.merge(feats, on="SEQN", how="left")
    if args.minuto:
        actividad = ["M10", "TMIMS", "M10_LOG", "TLOG", "RA", "RA_LOG", "L5", "L5_LOG"]
    else:
        actividad = []
    actividad += ["M10_HORA", "TMIMS_HORA", "RA_HORA", "L5_HORA"]
    clinicas = ["EDAD", "PROBLEMA_MOVILIDAD", "SALUD_GENERAL", "DIABETES", "TABAQUISMO", "MUJER", "IMC"]
    faltan = datos[actividad].isna().any(axis=1).sum()
    if faltan:
        raise RuntimeError(f"{faltan} personas sin características de actividad")

    print("C con validación cruzada:", flush=True)
    tabla = tabla_c(datos, actividad + clinicas, val)

    dir_rep: Path = cfg["rutas"]["reportes"] / "modelos"
    dir_rep.mkdir(parents=True, exist_ok=True)
    sufijo = "" if args.minuto else "_hora"
    tabla.to_csv(dir_rep / f"reproduccion_m10{sufijo}.csv", index=False)

    principal = "M10" if args.minuto else "M10_HORA"
    fila = tabla[tabla["predictor"] == principal].iloc[0]
    dentro = abs(fila["c"] - REFERENCIA["M10"]) <= TOLERANCIA
    act_sin_hora = [p for p in tabla["predictor"] if p in ("M10", "TMIMS", "EDAD")] if args.minuto else \
        [p for p in tabla["predictor"] if p in ("M10_HORA", "TMIMS_HORA", "EDAD")]
    m10_primero = act_sin_hora[0] == principal
    md = [
        "# U03. Reproducción del C de M10",
        "",
        f"Generado por `scripts/04_reproduccion_m10.py{' --minuto' if args.minuto else ''}`. Referencia: "
        "Leroux et al., MSSE 2024 (ADR-0006). Cohorte: ADR-0005. Validación: ADR-0008.",
        "",
        f"- Cohorte: n = {len(datos)}, eventos = {int(datos['EVENTO'].sum())} (muertes accidentales censuradas).",
        f"- Validación cruzada: {val['pliegues']} pliegues estratificados por evento, {val['repeticiones']} "
        f"repeticiones, semilla {val['semilla']}; pesos de diseño = {val['ponderar_diseno']} (WTMEC2YR / 2).",
        "- `c`: C de Harrell ponderada de cada pliegue de prueba, promediada entre pliegues (como la referencia); "
        "media de las repeticiones e intervalo 2,5-97,5 % entre repeticiones. `c_agrupada`: C sobre las "
        "predicciones fuera de pliegue juntas (secundaria; sesgada hacia 0,5 con predictores discretos).",
        "- Sufijo `_HORA`: calculado con PAXHR (perfil de 24 horas); sin sufijo: con PAXMIN, como la referencia.",
        "- Diseño muestral: los pesos se usan en el ajuste y en la C; estratos y PSU no intervienen en la C "
        "(tampoco en la referencia).",
        "",
        "## Resultado del primer hito",
        "",
        f"C de `{principal}` = **{fila['c']:.3f}** (intervalo {fila['c_p2_5']:.3f}-{fila['c_p97_5']:.3f}); "
        f"referencia 0,697; diferencia {fila['c'] - 0.697:+.3f}.",
        "",
        f"- Dentro de ± {TOLERANCIA} de la referencia: **{'sí' if dentro else 'no'}**.",
        f"- {principal} es el predictor con mayor C entre M10, TMIMS y edad: **{'sí' if m10_primero else 'no'}**.",
        "",
        "## C univariados frente a la referencia",
        "",
        a_markdown(tabla),
        "",
        "Limitaciones: la referencia imputa el no uso con FPCA en escala logarítmica; aquí se imputa con la media "
        "del mismo minuto en los otros días válidos de la persona (ADR-0006). Se excluye a los de 80 años o más. "
        "Mortalidad pública con seguimiento hasta 2019.",
    ]
    (dir_rep / f"reproduccion_m10{sufijo}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[13:20]))


if __name__ == "__main__":
    main()
