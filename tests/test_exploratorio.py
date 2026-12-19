"""Prueba del paso 2 (análisis exploratorio) con datos sintéticos.

Reutiliza los datos del paso 1 y reemplaza PAXHD, PAXDAY y PAXHR por versiones con todas
las columnas documentadas, con un patrón de actividad conocido por hora de reloj.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat

from linea1.data import diccionario as dic
from linea1.data.exploratorio import a_segundos, fuera_de_dominio, horas_por_persona, kaplan_meier
from test_paso1 import config_temporal, crear_datos

RAIZ_REPO = Path(__file__).resolve().parents[1]


def hms(segundos: float) -> str:
    s = int(segundos)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def completar_acelerometro(dir_raw: Path, rng: np.random.Generator) -> None:
    """Reescribe PAXHD, PAXDAY y PAXHR con todas las columnas y horas alineadas al reloj."""
    for ciclo in ("G", "H"):
        demo = pd.read_sas(dir_raw / f"DEMO_{ciclo}.xpt", format="xport")
        paxday_v = pd.read_sas(dir_raw / f"PAXDAY_{ciclo}.xpt", format="xport")
        seqn = demo["SEQN"].to_numpy()
        inicio = 14 * 3600  # el registro empieza a las 14:00:00

        hd = pd.DataFrame({
            "SEQN": seqn, "PAXSTS": np.where(np.arange(len(seqn)) == 1, 2, 1).astype(float),
            "PAXSENID": [f"NEO{int(s):011d}" for s in seqn], "PAXFDAY": 3.0, "PAXLDAY": 9.0,
            "PAXFTIME": hms(inicio), "PAXETLDY": "10:00:00", "PAXHAND": 1.0, "PAXORENT": 1.0,
        })
        pyreadstat.write_xport(hd, dir_raw / f"PAXHD_{ciclo}.xpt", table_name=f"PAXHD_{ciclo}", file_format_version=5)

        dias, horas = [], []
        for _, fila in paxday_v.iterrows():
            s, d = fila["SEQN"], int(fila["PAXDAYD"])
            transcurrido_dia = 0 if d == 1 else (24 * 3600 - inicio) + (d - 2) * 24 * 3600
            # El equipo pierde 1 muestra por minuto respecto del reloj nominal.
            ssn_dia = transcurrido_dia * 80 - transcurrido_dia // 60
            hora_ini = 14 if d == 1 else 0
            hora_fin = 10 if d == 9 else 24
            dias.append({**fila.to_dict(), "PAXDAYWD": float((2 + d) % 7 + 1), "PAXSSNDP": float(ssn_dia),
                         "PAXMSTD": hms(inicio if d == 1 else 0), "PAXAISMD": 0.0, "PAXLXSD": 1000.0,
                         "PAXQFD": 0.0})
            for hora in range(hora_ini, hora_fin):
                transcurrido = transcurrido_dia + (hora - hora_ini) * 3600
                activo = 8 <= hora <= 20
                horas.append({"SEQN": s, "PAXDAYH": float(d), "PAXDAYWH": float((2 + d) % 7 + 1),
                              "PAXSSNHP": float(transcurrido * 80 - transcurrido // 60), "PAXTMH": 60.0,
                              "PAXAISMH": 0.0, "PAXVMH": 60.0 if hora != 3 else 0.0,
                              "PAXMTSH": (1500.0 if activo else 200.0) + rng.normal(0, 20) if hora != 3 else np.nan,
                              "PAXWWMH": 60.0 if activo else 0.0, "PAXSWMH": 0.0 if activo else 60.0,
                              "PAXNWMH": 0.0, "PAXUMH": 0.0, "PAXLXSH": 100.0, "PAXQFH": 0.0})
        pyreadstat.write_xport(pd.DataFrame(dias), dir_raw / f"PAXDAY_{ciclo}.xpt", table_name=f"PAXDAY{ciclo}",
                               file_format_version=5)
        pyreadstat.write_xport(pd.DataFrame(horas), dir_raw / f"PAXHR_{ciclo}.xpt", table_name=f"PAXHR_{ciclo}",
                               file_format_version=5)


def test_a_segundos():
    s = a_segundos(pd.Series(["00:00:00", "14:23:05", b"23:59:59", None, "malo"]))
    assert s.iloc[0] == 0 and s.iloc[1] == 14 * 3600 + 23 * 60 + 5 and s.iloc[2] == 86399
    assert s.iloc[3:].isna().all()


def test_fuera_de_dominio():
    v = dic.buscar("DEMO", "RIDRETH3")
    assert fuera_de_dominio(pd.Series([1.0, 2.0, 5.0, np.nan]), v) == 1
    v = dic.buscar("PAXMIN", "PAXMTSM")
    assert fuera_de_dominio(pd.Series([-0.01, 0.0, 12.5, -3.0]), v) == 1


def test_kaplan_meier_a_mano():
    km = kaplan_meier(pd.Series([1, 2, 2, 3, 4]), pd.Series([1, 1, 0, 1, 0]))
    s = km.set_index("meses")["supervivencia"]
    # S(1) = 4/5; S(2) = 4/5 * 3/4; S(3) = 0.6 * 1/2.
    assert np.isclose(s[1.0], 0.8) and np.isclose(s[2.0], 0.6) and np.isclose(s[3.0], 0.3) and np.isclose(s[4.0], 0.3)


def test_rachas_de_horas():
    h = pd.DataFrame({"SEQN": [1] * 6 + [2] * 3, "HORA_COMPLETA": [True, True, False, True, True, True, True, False, True],
                      "VALIDO": True})
    r = horas_por_persona(h)
    assert r.loc[1, "racha_max_horas_completas"] == 3 and r.loc[2, "racha_max_horas_completas"] == 1


def test_exploratorio_completo(tmp_path):
    rng = np.random.default_rng(3)
    cfg_path = config_temporal(tmp_path)
    crear_datos(tmp_path / "raw", rng)
    completar_acelerometro(tmp_path / "raw", rng)

    r = subprocess.run([sys.executable, str(RAIZ_REPO / "scripts" / "03_analisis_exploratorio.py"),
                        "--config", str(cfg_path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    out = tmp_path / "reportes" / "exploratorio"
    for nombre in ("exploratorio.md", "columnas.csv", "perfil_variables.csv", "frecuencias.csv", "descriptiva.csv",
                   "uso_por_dia.csv", "horas_por_persona.csv", "perfil_horario.csv", "tasas.csv", "kaplan_meier.csv"):
        assert (out / nombre).exists(), nombre
    assert len(list((out / "figuras").glob("*.png"))) == 8

    # Columnas: PAXHD, PAXDAY y PAXHR quedan completas frente al diccionario.
    col = pd.read_csv(out / "columnas.csv", dtype=str, keep_default_na=False)
    for base in ("PAXHD", "PAXDAY", "PAXHR", "MORT"):
        assert (col.loc[col["archivo"] == base, "documentadas_que_faltan"] == "").all(), base

    # La hora de reloj derivada recupera el patrón: activo de 8 a 20, sin dato a las 3.
    ph = pd.read_csv(out / "perfil_horario.csv")
    vivos = ph[ph["estado"] == "Vivo"].set_index("hora")["mims_media"]
    assert set(vivos.index) == set(range(24)) - {3}
    assert (vivos.loc[8:20] > 1400).all() and (vivos.drop(range(8, 21)) < 300).all()

    # Horas por persona: 10 + 7 x 24 + 10 = 188 horas registradas, 8 de ellas sin datos (las 3 a. m. de los días 2 a 9).
    hp = pd.read_csv(out / "horas_por_persona.csv")
    assert (hp["horas_registradas"] == 188).all() and (hp["horas_completas"] == 180).all()

    m = pd.read_parquet(tmp_path / "processed" / "metricas_persona_paso2.parquet")
    tasas = pd.read_csv(out / "tasas.csv")
    total_tercil = tasas[tasas["agrupacion"] == "Tercil de MIMS diario"]
    assert total_tercil["n"].sum() == len(m) and total_tercil["muertes"].sum() == int((m["MORTSTAT"] == 1).sum())


def test_perfil_minuto(tmp_path):
    from linea1.data.exploratorio import perfil_minuto

    n = 1200
    pm = pd.DataFrame({
        "SEQN": np.repeat([62161.0, 62162.0], n // 2), "PAXDAYM": 1.0, "PAXDAYWM": 3.0,
        "PAXSSNMP": np.arange(n) * 4800.0, "PAXTSM": 60.0, "PAXAISMM": 0.0,
        "PAXMTSM": np.where(np.arange(n) % 100 == 0, -0.01, 10.0), "PAXMXM": 3.0, "PAXMYM": 3.0, "PAXMZM": 4.0,
        "PAXPREDM": np.where(np.arange(n) % 4 == 0, 2.0, 1.0), "PAXTRANM": 0.0, "PAXLXMM": 10.0, "PAXLXSDM": 1.0,
        "PAXQFM": np.where(np.arange(n) % 200 == 1, 1.0, 0.0), "PAXFLGSM": "",
    })
    ruta = tmp_path / "PAXMIN_G.xpt"
    pyreadstat.write_xport(pm, ruta, table_name="PAXMIN_G", file_format_version=5)
    res = perfil_minuto([ruta], max_filas=10_000, tam_bloque=500).iloc[0]
    assert res["filas_leidas"] == n and res["personas"] == 2
    assert np.isclose(res["pct_mims_no_calculable"], 1.0) and np.isclose(res["pct_minutos_con_bandera"], 0.5)
    assert np.isclose(res["mims_media_minutos_validos"], 10.0) and res["columnas_documentadas_que_faltan"] == ""
    assert np.isclose(res["pct_Uso en sueño"], 25.0)
    # El límite de filas corta la lectura por bloques.
    assert perfil_minuto([ruta], max_filas=500, tam_bloque=500).iloc[0]["filas_leidas"] == 500


def test_normalizar_texto():
    """REQ-DAT-009: los códigos guardados como texto en los XPT reales se validan como números."""
    from linea1.data.exploratorio import normalizar_texto
    r = normalizar_texto(pd.Series(["7", "1", "", " 2 "], dtype=object))
    assert r.tolist()[:2] == [7, 1] and pd.isna(r.iloc[2]) and r.iloc[3] == 2
    mixto = normalizar_texto(pd.Series(["A", "", "3"], dtype=object))
    assert mixto.iloc[0] == "A" and pd.isna(mixto.iloc[1])
    v = dic.buscar("PAXHD", "PAXFDAY")
    from linea1.data.exploratorio import fuera_de_dominio
    assert fuera_de_dominio(pd.Series(["7", "1", ""], dtype=object), v) == 0
