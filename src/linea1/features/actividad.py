"""Características de actividad por persona: M10, L5, amplitud relativa y MIMS total diario.

Definición (ADR-0006): en cada día válido se toma el perfil de MIMS del día (por hora o por minuto),
se busca la ventana de `horas_m10` horas consecutivas con mayor MIMS medio (M10) y la de `horas_l5`
con menor MIMS medio (L5), de forma circular sobre las 24 horas, y luego se promedia entre los días
válidos de la persona. M10 y L5 se expresan en MIMS por minuto. RA = (M10 − L5) / (M10 + L5).
TMIMS es el MIMS total del día, promediado entre días válidos.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from linea1.data.exploratorio import horas_con_reloj
from linea1.data.revision import marcar_dias_validos


def ventanas_extremas(perfiles: np.ndarray, ancho: int) -> tuple[np.ndarray, np.ndarray]:
    """Máximo y mínimo de la media móvil circular de `ancho` columnas, para cada fila.

    `perfiles` tiene una fila por día y una columna por intervalo del día (24 horas o 1440 minutos).
    Las filas con faltantes devuelven NaN.
    """
    n = perfiles.shape[1]
    if not 0 < ancho <= n:
        raise ValueError(f"ancho {ancho} fuera de 1..{n}")
    extendido = np.concatenate([perfiles, perfiles[:, : ancho - 1]], axis=1)
    acumulado = np.concatenate([np.zeros((perfiles.shape[0], 1)), np.cumsum(extendido, axis=1)], axis=1)
    medias = (acumulado[:, ancho:ancho + n] - acumulado[:, :n]) / ancho
    return medias.max(axis=1), medias.min(axis=1)


def resumen_por_persona(seqn: np.ndarray, perfiles: np.ndarray, intervalos_por_hora: int,
                        horas_m10: int, horas_l5: int) -> pd.DataFrame:
    """M10, L5, RA y TMIMS por persona a partir de perfiles diarios (MIMS por intervalo)."""
    m10, _ = ventanas_extremas(perfiles, horas_m10 * intervalos_por_hora)
    _, l5 = ventanas_extremas(perfiles, horas_l5 * intervalos_por_hora)
    minutos_por_intervalo = 60 / intervalos_por_hora
    dia = pd.DataFrame({
        "SEQN": seqn,
        "M10": m10 / minutos_por_intervalo,
        "L5": l5 / minutos_por_intervalo,
        "TMIMS": perfiles.sum(axis=1),
    })
    dia = dia.dropna()
    p = dia.groupby("SEQN").mean()
    p["RA"] = (p["M10"] - p["L5"]) / (p["M10"] + p["L5"])
    p["DIAS_PERFIL"] = dia.groupby("SEQN").size()
    return p.reset_index()


def perfiles_desde_paxhr(paxhr: pd.DataFrame, paxday: pd.DataFrame, seqn: pd.Series,
                         coh: dict) -> tuple[np.ndarray, np.ndarray]:
    """Perfiles de 24 horas (MIMS por hora) de los días válidos de las personas en `seqn`.

    El MIMS de cada hora se normaliza a 60 minutos válidos (ADR-0004). Las horas sin minutos válidos
    se imputan con la media de esa hora de reloj en los otros días válidos de la persona.
    """
    dias = paxday[paxday["SEQN"].isin(seqn)].copy()
    dias["VALIDO"] = marcar_dias_validos(dias, coh["regla_dia_valido"], coh["solo_dias_completos"])
    h = horas_con_reloj(paxhr, dias, seqn)
    h = h[h["VALIDO"].fillna(False).astype(bool) & h["HORA"].notna()]
    tabla = h.pivot_table(index=["SEQN", "PAXDAYH"], columns="HORA", values="MIMS_HORA", aggfunc="mean")
    tabla = tabla.reindex(columns=range(24))
    media_persona = tabla.groupby(level="SEQN").transform("mean")
    tabla = tabla.fillna(media_persona)
    return tabla.index.get_level_values("SEQN").to_numpy(), tabla.to_numpy(dtype=float)


def actividad_desde_paxhr(paxhr: pd.DataFrame, paxday: pd.DataFrame, seqn: pd.Series, coh: dict,
                          act: dict) -> pd.DataFrame:
    """M10, L5, RA y TMIMS por persona con resolución horaria (verificación de bajo costo)."""
    ids, perfiles = perfiles_desde_paxhr(paxhr, paxday, seqn, coh)
    return resumen_por_persona(ids, perfiles, 1, act["horas_m10"], act["horas_l5"])


def actividad_desde_paxmin(rutas: list[Path], dias_validos: pd.DataFrame, act: dict,
                           tam_bloque: int = 2_000_000) -> pd.DataFrame:
    """M10, L5, RA y TMIMS por persona con resolución de minuto, leyendo PAXMIN por bloques.

    `dias_validos` tiene SEQN, PAXDAYD y PAXMSTD de los días válidos de la cohorte. Cada minuto se
    ubica en el día por su hora de reloj (PAXMSTD + (PAXSSNMP − PAXSSNDP) / 80), igual que en ADR-0004.
    Minutos con MIMS faltante (−0,01, «no calculable»), con bandera de calidad (PAXQFM > 0) o
    predichos como no uso (PAXPREDM = 3) se imputan con la media del mismo minuto del día en los
    otros días válidos de la persona (ADR-0006, punto 3).
    """
    p = perfiles_desde_paxmin(rutas, dias_validos, tam_bloque)
    return actividad_desde_perfiles_minuto(p, act)


def actividad_desde_perfiles_minuto(p: dict[str, np.ndarray], act: dict) -> pd.DataFrame:
    """M10, L5, RA y TMIMS en MIMS y en log(1 + MIMS) (como la referencia) desde perfiles por minuto."""
    lineal = resumen_por_persona(p["seqn"], p["mims"].astype(float), 60, act["horas_m10"], act["horas_l5"])
    log = resumen_por_persona(p["seqn"], np.log1p(p["mims"].astype(float)), 60, act["horas_m10"], act["horas_l5"])
    log = log.rename(columns={"M10": "M10_LOG", "L5": "L5_LOG", "TMIMS": "TLOG", "RA": "RA_LOG"})
    return lineal.merge(log.drop(columns="DIAS_PERFIL"), on="SEQN")


def perfiles_desde_paxmin(rutas: list[Path], dias_validos: pd.DataFrame,
                          tam_bloque: int = 2_000_000) -> dict[str, np.ndarray]:
    """Perfiles de 1440 minutos de los días válidos (MIMS por minuto), con no uso imputado.

    Devuelve un diccionario con `seqn` y `dia` (una entrada por día válido), `mims` (días × 1440,
    float32, imputado) e `imputado` (días × 1440, booleano: True si el minuto se imputó).
    """
    from linea1.data.exploratorio import a_segundos

    clave = dias_validos[["SEQN", "PAXDAYD", "PAXSSNDP", "PAXMSTD"]].copy()
    clave["INICIO_S"] = a_segundos(clave["PAXMSTD"])
    clave = clave.rename(columns={"PAXDAYD": "PAXDAYM"})
    clave["SEQN"] = clave["SEQN"].astype("int64")
    clave["PAXDAYM"] = clave["PAXDAYM"].astype("int64")
    clave["FILA"] = np.arange(len(clave))
    perfiles = np.full((len(clave), 1440), np.nan)
    personas = set(clave["SEQN"].astype(int))
    columnas = ["SEQN", "PAXDAYM", "PAXSSNMP", "PAXMTSM", "PAXQFM", "PAXPREDM"]

    for ruta in rutas:
        # pandas lee el XPT de forma secuencial. pyreadstat.read_file_in_chunks vuelve a recorrer el
        # archivo desde el inicio en cada bloque (costo cuadrático: horas con PAXMIN).
        lector = pd.read_sas(ruta, format="xport", chunksize=tam_bloque, encoding="latin-1")
        for i, bloque in enumerate(lector):
            if i % 10 == 0:
                print(f"    {ruta.name}: {i * tam_bloque / 1e6:,.0f} de {lector.nobs / 1e6:,.0f} millones de filas",
                      flush=True)
            b = bloque[columnas]
            b = b[b["SEQN"].astype("int64").isin(personas)]
            if b.empty:
                continue
            b = b.assign(SEQN=b["SEQN"].astype("int64"), PAXDAYM=pd.to_numeric(b["PAXDAYM"]).astype("int64"))
            b = b.merge(clave[["SEQN", "PAXDAYM", "PAXSSNDP", "INICIO_S", "FILA"]], on=["SEQN", "PAXDAYM"],
                        how="inner")
            if b.empty:
                continue
            segundos = b["INICIO_S"] + (b["PAXSSNMP"] - b["PAXSSNDP"]) / 80
            minuto = (np.floor((segundos + 30) / 60) % 1440).astype(int).to_numpy()
            mims = b["PAXMTSM"].astype(float).to_numpy()
            # Los ceros de SAS llegan como ~5,4e-79 (REQ-DAT-006): una bandera cuenta solo si PAXQFM >= 1.
            malo = ((mims < 0) | (pd.to_numeric(b["PAXQFM"]).fillna(0).to_numpy() >= 1)
                    | (pd.to_numeric(b["PAXPREDM"]).to_numpy() == 3))
            mims[malo] = np.nan
            filas = b["FILA"].to_numpy()
            perfiles[filas, minuto] = mims

    seqn = clave["SEQN"].to_numpy()
    imputado = np.isnan(perfiles)
    df = pd.DataFrame(perfiles)
    df.insert(0, "SEQN", seqn)
    media_persona = df.groupby("SEQN").transform("mean")
    df = df.drop(columns="SEQN").fillna(media_persona)
    # Si en ningún día de la persona hubo un valor para ese minuto, se usa la media de los minutos vecinos.
    matriz = df.to_numpy(dtype=float)
    if np.isnan(matriz).any():
        matriz = pd.DataFrame(matriz).T.interpolate(limit_direction="both").T.to_numpy()
    return {"seqn": seqn, "dia": clave["PAXDAYM"].to_numpy(), "mims": matriz.astype(np.float32),
            "imputado": imputado}


def guardar_perfiles(p: dict[str, np.ndarray], ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(ruta, **p)


def leer_perfiles(ruta: Path) -> dict[str, np.ndarray]:
    with np.load(ruta) as z:
        return {k: z[k] for k in z.files}
