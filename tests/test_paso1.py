"""Prueba del paso 1 con datos sintéticos que imitan la estructura de los archivos del CDC.

No descarga nada: genera XPT y .dat de ancho fijo en una carpeta temporal y ejecuta
la lectura, la construcción de la cohorte y la revisión completa.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat
import yaml

from linea1.config import cargar_config
from linea1.data.lectura import leer_mortalidad
from linea1.data.revision import cargar_todo, construir_cohorte

RAIZ_REPO = Path(__file__).resolve().parents[1]


def linea_mortalidad(seqn: int, elig: int, mort: str, ucod: str, permth_int: str, permth_exm: str) -> str:
    linea = f"{seqn:<14}{elig}{mort}{ucod:>3}..{' ' * 21}{permth_int:>3}{permth_exm:>3}"
    assert len(linea) == 48
    return linea


def crear_datos(dir_raw: Path, rng: np.random.Generator) -> dict[int, dict]:
    """Crea 2 ciclos x 40 personas. Devuelve la verdad conocida por SEQN."""
    verdad: dict[int, dict] = {}
    for ciclo, inicio in (("G", 62161), ("H", 73557)):
        seqn = np.arange(inicio, inicio + 40)
        edad = np.where(np.arange(40) < 30, rng.integers(50, 81, 40), rng.integers(20, 49, 40))
        demo = pd.DataFrame({
            "SEQN": seqn.astype(float),
            "RIDSTATR": np.where(np.arange(40) == 0, 1, 2).astype(float),
            "RIAGENDR": rng.integers(1, 3, 40).astype(float),
            "RIDAGEYR": edad.astype(float),
            "RIDRETH3": rng.choice([1, 2, 3, 4, 6, 7], 40).astype(float),
            "DMDEDUC2": rng.choice([1, 2, 3, 4, 5, 9], 40).astype(float),
            "INDFMPIR": np.where(np.arange(40) % 10 == 0, np.nan, rng.uniform(0, 5, 40)),
            "WTMEC2YR": rng.uniform(4000, 170000, 40),
            "SDMVPSU": rng.integers(1, 3, 40).astype(float),
            "SDMVSTRA": rng.integers(104, 119, 40).astype(float),
        })
        pyreadstat.write_xport(demo, dir_raw / f"DEMO_{ciclo}.xpt", table_name=f"DEMO_{ciclo}", file_format_version=5)

        # Persona en posición 1 sin datos de acelerómetro.
        paxhd = pd.DataFrame({"SEQN": seqn.astype(float),
                              "PAXSTS": np.where(np.arange(40) == 1, 2, 1).astype(float)})
        pyreadstat.write_xport(paxhd, dir_raw / f"PAXHD_{ciclo}.xpt", table_name=f"PAXHD_{ciclo}", file_format_version=5)

        filas = []
        for i, s in enumerate(seqn):
            n_validos = i % 8  # 0 a 7 días con >= 600 min de vigilia
            for dia in range(1, 10):
                vigilia = 700 if dia - 1 <= n_validos and 2 <= dia <= 8 else 300
                filas.append({"SEQN": float(s), "PAXDAYD": float(dia), "PAXTMD": 1440.0 if 2 <= dia <= 8 else 600.0,
                              "PAXVMD": 1400.0, "PAXMTSD": rng.uniform(5000, 20000),
                              "PAXWWMD": float(vigilia), "PAXSWMD": 480.0, "PAXNWMD": 0.0, "PAXUMD": 0.0})
        paxday = pd.DataFrame(filas)
        pyreadstat.write_xport(paxday, dir_raw / f"PAXDAY_{ciclo}.xpt", table_name=f"PAXDAY{ciclo}", file_format_version=5)

        paxhr = paxday[["SEQN"]].copy()
        pyreadstat.write_xport(paxhr, dir_raw / f"PAXHR_{ciclo}.xpt", table_name=f"PAXHR_{ciclo}", file_format_version=5)

        lineas = []
        for i, s in enumerate(seqn):
            if i == 2:  # inelegible para vinculación
                lineas.append(linea_mortalidad(s, 2, ".", "", "", ""))
                verdad[int(s)] = {"elig": 2}
                continue
            murio = i % 5 == 0
            lineas.append(linea_mortalidad(s, 1, "1" if murio else "0", "001" if murio else "",
                                           str(60 + i), str(59 + i)))
            verdad[int(s)] = {"elig": 1, "mort": int(murio), "permth_exm": 59 + i}
        nombre = "NHANES_2011_2012_MORT_2019_PUBLIC.dat" if ciclo == "G" else "NHANES_2013_2014_MORT_2019_PUBLIC.dat"
        (dir_raw / nombre).write_text("\n".join(lineas) + "\n", encoding="ascii")
    return verdad


def config_temporal(tmp_path: Path) -> Path:
    cfg = yaml.safe_load((RAIZ_REPO / "config" / "config.yaml").read_text(encoding="utf-8"))
    for clave in ("raw", "interim", "processed", "reportes"):
        cfg["rutas"][clave] = str(tmp_path / clave)
    # Los datos sintéticos de esta prueba se diseñaron con estos criterios (verdad calculada a mano).
    cfg["cohorte"].update({"edad_max": 80, "regla_dia_valido": "vigilia_600", "min_dias_validos": 4,
                           "solo_dias_completos": False, "excluir_covariables_faltantes": False,
                           "causas_censuradas": []})
    (tmp_path / "raw").mkdir()
    ruta = tmp_path / "config.yaml"
    ruta.write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    return ruta


def test_lectura_mortalidad(tmp_path):
    rng = np.random.default_rng(0)
    cfg_path = config_temporal(tmp_path)
    verdad = crear_datos(tmp_path / "raw", rng)
    mort = leer_mortalidad(tmp_path / "raw" / "NHANES_2011_2012_MORT_2019_PUBLIC.dat", "G")
    assert len(mort) == 40
    for _, fila in mort.iterrows():
        v = verdad[fila["SEQN"]]
        assert fila["ELIGSTAT"] == v["elig"]
        if v["elig"] == 1:
            assert fila["MORTSTAT"] == v["mort"]
            assert fila["PERMTH_EXM"] == v["permth_exm"]
        else:
            assert pd.isna(fila["MORTSTAT"]) and pd.isna(fila["PERMTH_EXM"])
    assert cfg_path.exists()


def test_cohorte_conocida(tmp_path):
    rng = np.random.default_rng(1)
    cfg_path = config_temporal(tmp_path)
    crear_datos(tmp_path / "raw", rng)
    cfg = cargar_config(cfg_path)
    t = cargar_todo(cfg)
    cohorte, embudo = construir_cohorte(t, cfg["cohorte"])

    # Verdad calculada a mano: por ciclo, personas 0..29 tienen 50-80 años; se excluyen
    # la 0 (no examinada), la 1 (sin acelerómetro), la 2 (inelegible) y las que tienen < 4 días.
    esperado = [i for i in range(30) if i not in (0, 1, 2) and (i % 8) >= 4]
    assert len(cohorte) == 2 * len(esperado)
    assert int((cohorte["MORTSTAT"] == 1).sum()) == 2 * sum(1 for i in esperado if i % 5 == 0)
    assert embudo["n"].is_monotonic_decreasing


def test_revision_completa(tmp_path):
    rng = np.random.default_rng(2)
    cfg_path = config_temporal(tmp_path)
    crear_datos(tmp_path / "raw", rng)
    r = subprocess.run([sys.executable, str(RAIZ_REPO / "scripts" / "02_revision_inicial.py"),
                        "--config", str(cfg_path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    for nombre in ("revision_inicial.md", "inventario.csv", "embudo.csv", "sensibilidad.csv", "faltantes.csv"):
        assert (tmp_path / "reportes" / nombre).exists()
    assert (tmp_path / "processed" / "cohorte_paso1.parquet").exists()
