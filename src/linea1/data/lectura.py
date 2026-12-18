"""Lectura de los archivos crudos: XPT de NHANES y .dat de mortalidad vinculada.

Los XPT se convierten una sola vez a Parquet en data/interim/ para acelerar las lecturas
siguientes. El archivo de mortalidad es de ancho fijo; las posiciones de columna son las
del programa de lectura oficial del NCHS para los archivos públicos de 2019.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# Posiciones (base 0, extremo derecho excluido) del archivo público de mortalidad 2019.
COLUMNAS_MORTALIDAD = {
    "PUBLICID": (0, 14),
    "ELIGSTAT": (14, 15),
    "MORTSTAT": (15, 16),
    "UCOD_LEADING": (16, 19),
    "DIABETES": (19, 20),
    "HYPERTEN": (20, 21),
    "PERMTH_INT": (42, 45),
    "PERMTH_EXM": (45, 48),
}


def limpiar_ceros_sas(df: pd.DataFrame) -> pd.DataFrame:
    """Convierte en 0 los valores de magnitud ~5.4e-79.

    Al leer XPT de NHANES, pandas puede devolver 5.397605e-79 donde el archivo guarda 0.
    """
    for col in df.select_dtypes(include="number").columns:
        diminutos = df[col].abs().lt(1e-70) & df[col].ne(0)
        if diminutos.any():
            df.loc[diminutos, col] = 0.0
    return df


def leer_xpt(ruta_xpt: Path, dir_interim: Path) -> pd.DataFrame:
    """Lee un XPT (SAS transport) y lo cachea en Parquet. SEQN queda como entero."""
    dir_interim.mkdir(parents=True, exist_ok=True)
    ruta_parquet = dir_interim / f"{ruta_xpt.stem}.parquet"
    if ruta_parquet.exists() and ruta_parquet.stat().st_mtime >= ruta_xpt.stat().st_mtime:
        return limpiar_ceros_sas(pd.read_parquet(ruta_parquet))

    df = pd.read_sas(ruta_xpt, format="xport", encoding="latin-1")
    if "SEQN" in df.columns:
        df["SEQN"] = df["SEQN"].astype("int64")
    df = limpiar_ceros_sas(df)
    df.to_parquet(ruta_parquet, index=False)
    return df


def leer_mortalidad(ruta_dat: Path, ciclo: str) -> pd.DataFrame:
    """Lee el archivo público de mortalidad vinculada y crea SEQN a partir de PUBLICID."""
    nombres = list(COLUMNAS_MORTALIDAD)
    df = pd.read_fwf(
        ruta_dat,
        colspecs=list(COLUMNAS_MORTALIDAD.values()),
        names=nombres,
        dtype=str,
        header=None,
    )
    for col in nombres:
        df[col] = df[col].str.strip().replace({".": pd.NA, "": pd.NA})
    df["SEQN"] = pd.to_numeric(df["PUBLICID"], errors="raise").astype("int64")
    for col in nombres[1:]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    df["CICLO"] = ciclo
    return df.drop(columns="PUBLICID")
