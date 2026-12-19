"""Diccionario de variables de los archivos usados en la Línea 1.

Fuente: documentación oficial de cada archivo de NHANES 2011-2012 (sufijo G) y 2013-2014
(sufijo H) y diccionario de los archivos públicos de mortalidad vinculada del NCHS.
Los dos ciclos comparten nombres de variables; los rangos numéricos pueden cambiar un
poco entre ciclos, por eso aquí se registran límites amplios que sirven para detectar
valores imposibles, no para reproducir el máximo exacto de cada ciclo.

Se usa en dos lugares:
  - exploratorio.py valida columnas presentes, códigos y rangos contra este diccionario.
  - `python -m linea1.data.diccionario` regenera docs/diccionario_variables.md.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field

import pandas as pd


@dataclass(frozen=True)
class Variable:
    archivo: str
    nombre: str
    etiqueta: str
    tipo: str  # id, categorica, continua, hora, texto
    codigos: dict[int, str] = field(default_factory=dict)
    minimo: float | None = None
    maximo: float | None = None
    valores_especiales: dict[float, str] = field(default_factory=dict)
    unidad: str = ""
    uso: str = ""


ARCHIVOS = {
    "DEMO": "Demografía (DEMO_G, DEMO_H). Una fila por participante de la encuesta.",
    "PAXHD": "Encabezado del acelerómetro (PAXHD_G, PAXHD_H). Una fila por participante con PAM.",
    "PAXDAY": "Resumen diario del acelerómetro (PAXDAY_G, PAXDAY_H). Hasta 9 filas por participante.",
    "PAXHR": "Resumen por hora del acelerómetro (PAXHR_G, PAXHR_H). Hasta 194 filas por participante.",
    "PAXMIN": "Minuto a minuto del acelerómetro (PAXMIN_G, PAXMIN_H). Unas 11.500 filas por participante.",
    "MORT": "Mortalidad vinculada, archivo público versión 2019 (ancho fijo, una fila por SEQN).",
    "COV": "Cuestionarios y examen para las covariables de la referencia (BMX, DIQ, MCQ, SMQ, ALQ, PFQ, HUQ; "
           "ciclos G y H). Derivación en src/linea1/data/covariables.py (ADR-0006).",
}

SEMANA = {1: "Domingo", 2: "Lunes", 3: "Martes", 4: "Miércoles", 5: "Jueves", 6: "Viernes", 7: "Sábado"}
DIA_USO = {i: f"Día {i} de uso" for i in range(1, 10)}
SI_NO_01 = {0: "No", 1: "Sí"}

TIPOS = {"id": "identificador", "categorica": "categórica", "continua": "continua", "hora": "hora", "texto": "texto"}

V = Variable
VARIABLES: list[Variable] = [
    # ---------------------------------------------------------------- DEMO
    V("DEMO", "SEQN", "Número de secuencia del participante", "id", uso="Llave de unión entre todos los archivos"),
    V("DEMO", "RIDSTATR", "Estado de entrevista y examen", "categorica",
      {1: "Solo entrevistado", 2: "Entrevistado y examinado en el MEC"}, uso="Filtro de inclusión (= 2)"),
    V("DEMO", "RIAGENDR", "Sexo", "categorica", {1: "Hombre", 2: "Mujer"}, uso="Covariable"),
    V("DEMO", "RIDAGEYR", "Edad en años al momento del cribado", "continua", minimo=0, maximo=80, unidad="años",
      valores_especiales={80: "80 años o más (truncada)"}, uso="Filtro 50-80 y covariable"),
    V("DEMO", "RIDRETH3", "Raza y origen hispano, con asiático no hispano", "categorica",
      {1: "Mexicano-americano", 2: "Otro hispano", 3: "Blanco no hispano", 4: "Negro no hispano",
       6: "Asiático no hispano", 7: "Otra raza o multirracial"}, uso="Covariable"),
    V("DEMO", "DMDEDUC2", "Nivel educativo, adultos de 20 años o más", "categorica",
      {1: "Menos de 9.º grado", 2: "9.º a 11.º grado (incluye 12.º sin diploma)",
       3: "Bachiller o equivalente (GED)", 4: "Universidad incompleta o título asociado",
       5: "Universitario o superior", 7: "Se negó a responder", 9: "No sabe"},
      uso="Covariable; 7 y 9 se tratan como faltantes"),
    V("DEMO", "INDFMPIR", "Razón entre ingreso familiar y umbral de pobreza", "continua", minimo=0, maximo=5,
      valores_especiales={5: "5 o más (truncada)"}, uso="Covariable socioeconómica"),
    V("DEMO", "RIDEXMON", "Semestre del examen", "categorica",
      {1: "1 de noviembre a 30 de abril", 2: "1 de mayo a 31 de octubre"}, uso="Control de estacionalidad"),
    V("DEMO", "WTINT2YR", "Peso muestral de entrevista, 2 años", "continua", minimo=0, uso="No se usa: la cohorte es del MEC"),
    V("DEMO", "WTMEC2YR", "Peso muestral del examen MEC, 2 años", "continua", minimo=0,
      valores_especiales={0: "No examinado"}, uso="Peso de 4 años = WTMEC2YR / 2"),
    V("DEMO", "SDMVPSU", "Unidad primaria de muestreo enmascarada (varianza)", "categorica", {1: "PSU 1", 2: "PSU 2", 3: "PSU 3 (solo algunos estratos de 2011-2012)"},
      uso="Diseño muestral"),
    V("DEMO", "SDMVSTRA", "Estrato enmascarado (varianza)", "continua", minimo=90, maximo=118,
      uso="Diseño muestral; 90-103 en 2011-2012 y 104-118 en 2013-2014"),
    # --------------------------------------------------------------- PAXHD
    V("PAXHD", "SEQN", "Número de secuencia del participante", "id"),
    V("PAXHD", "PAXSTS", "Estado de los datos del monitor de actividad", "categorica", {1: "Con datos", 2: "Sin datos"},
      uso="Filtro de inclusión (= 1)"),
    V("PAXHD", "PAXSENID", "Identificador del dispositivo", "texto", uso="Control de calidad por equipo"),
    V("PAXHD", "PAXFDAY", "Día de la semana en que empezó la medición", "categorica", SEMANA),
    V("PAXHD", "PAXLDAY", "Último día con mediciones", "categorica", DIA_USO, uso="Duración del registro"),
    V("PAXHD", "PAXFTIME", "Hora del primer dato en el archivo GT3X", "hora", unidad="HH:MM:SS"),
    V("PAXHD", "PAXETLDY", "Hora de fin del último día", "hora", unidad="HH:MM:SS"),
    V("PAXHD", "PAXHAND", "Monitor en la mano no dominante", "categorica",
      {1: "Sí, no dominante", 2: "No, dominante", 9: "Desconocido"}, uso="Sensibilidad"),
    V("PAXHD", "PAXORENT", "Orientación del monitor en la muñeca", "categorica", {1: "Dorsal", 2: "Palmar"},
      uso="Sensibilidad"),
    # -------------------------------------------------------------- PAXDAY
    V("PAXDAY", "SEQN", "Número de secuencia del participante", "id"),
    V("PAXDAY", "PAXDAYD", "Día de uso al que corresponde la fila", "categorica", DIA_USO,
      uso="El día 1 y el último son parciales"),
    V("PAXDAY", "PAXDAYWD", "Día de la semana", "categorica", SEMANA, uso="Efecto fin de semana"),
    V("PAXDAY", "PAXSSNDP", "Número de muestra (80 Hz) del inicio del día", "continua", minimo=0,
      uso="Ancla para derivar la hora de reloj de PAXHR"),
    V("PAXDAY", "PAXMSTD", "Hora de inicio del día", "hora", unidad="HH:MM:SS",
      uso="00:00:00 salvo el primer día"),
    V("PAXDAY", "PAXTMD", "Minutos con datos en el día", "continua", minimo=0, maximo=1440, unidad="min",
      uso="Día completo si = 1440"),
    V("PAXDAY", "PAXAISMD", "Muestras de 80 Hz en modo de reposo del equipo", "continua", minimo=0, unidad="muestras"),
    V("PAXDAY", "PAXVMD", "Minutos válidos sin bandera de calidad", "continua", minimo=0, maximo=1440, unidad="min",
      uso="Suma de vigilia, sueño, no uso y desconocido"),
    V("PAXDAY", "PAXMTSD", "Suma diaria de MIMS triaxial (minutos válidos)", "continua", minimo=0, unidad="MIMS",
      uso="Actividad diaria total"),
    V("PAXDAY", "PAXWWMD", "Minutos válidos de uso en vigilia", "continua", minimo=0, maximo=1440, unidad="min",
      uso="Regla de día válido vigilia_600"),
    V("PAXDAY", "PAXSWMD", "Minutos válidos de uso en sueño", "continua", minimo=0, maximo=1440, unidad="min",
      uso="Regla de día válido uso_1368"),
    V("PAXDAY", "PAXNWMD", "Minutos válidos de no uso", "continua", minimo=0, maximo=1440, unidad="min"),
    V("PAXDAY", "PAXUMD", "Minutos válidos de estado desconocido", "continua", minimo=0, maximo=1440, unidad="min"),
    V("PAXDAY", "PAXLXSD", "Suma diaria de lux en minutos válidos", "continua", minimo=0, unidad="lux"),
    V("PAXDAY", "PAXQFD", "Conteo diario de banderas de calidad", "continua", minimo=0,
      uso="0 = sin banderas; no es un conteo de minutos"),
    # --------------------------------------------------------------- PAXHR
    V("PAXHR", "SEQN", "Número de secuencia del participante", "id"),
    V("PAXHR", "PAXDAYH", "Día de uso al que corresponde la hora", "categorica", DIA_USO),
    V("PAXHR", "PAXDAYWH", "Día de la semana de la hora", "categorica", SEMANA),
    V("PAXHR", "PAXSSNHP", "Número de muestra (80 Hz) del inicio de la hora", "continua", minimo=0,
      uso="Hora de reloj = PAXMSTD + (PAXSSNHP - PAXSSNDP) / 80 s"),
    V("PAXHR", "PAXTMH", "Minutos con datos en la hora", "continua", minimo=1, maximo=60, unidad="min"),
    V("PAXHR", "PAXAISMH", "Muestras de 80 Hz en modo de reposo del equipo", "continua", minimo=0, unidad="muestras"),
    V("PAXHR", "PAXVMH", "Minutos válidos sin bandera de calidad", "continua", minimo=0, maximo=60, unidad="min"),
    V("PAXHR", "PAXMTSH", "Suma horaria de MIMS triaxial (minutos válidos)", "continua", minimo=0, unidad="MIMS",
      uso="Serie horaria para τ (AR(1)) y para M10"),
    V("PAXHR", "PAXWWMH", "Minutos válidos de uso en vigilia", "continua", minimo=0, maximo=60, unidad="min"),
    V("PAXHR", "PAXSWMH", "Minutos válidos de uso en sueño", "continua", minimo=0, maximo=60, unidad="min"),
    V("PAXHR", "PAXNWMH", "Minutos válidos de no uso", "continua", minimo=0, maximo=60, unidad="min"),
    V("PAXHR", "PAXUMH", "Minutos válidos de estado desconocido", "continua", minimo=0, maximo=60, unidad="min"),
    V("PAXHR", "PAXLXSH", "Suma horaria de lux en minutos válidos", "continua", minimo=0, unidad="lux"),
    V("PAXHR", "PAXQFH", "Conteo horario de banderas de calidad", "continua", minimo=0),
    # -------------------------------------------------------------- PAXMIN
    V("PAXMIN", "SEQN", "Número de secuencia del participante", "id"),
    V("PAXMIN", "PAXDAYM", "Día de uso del minuto", "categorica", DIA_USO),
    V("PAXMIN", "PAXDAYWM", "Día de la semana del minuto", "categorica", SEMANA),
    V("PAXMIN", "PAXSSNMP", "Número de muestra (80 Hz) del inicio del minuto", "continua", minimo=0),
    V("PAXMIN", "PAXTSM", "Segundos con datos en el minuto", "continua", minimo=0, maximo=60, unidad="s"),
    V("PAXMIN", "PAXAISMM", "Muestras de 80 Hz en modo de reposo del equipo", "continua", minimo=0, maximo=4800),
    V("PAXMIN", "PAXMTSM", "MIMS triaxial del minuto", "continua", minimo=0, unidad="MIMS",
      valores_especiales={-0.01: "No calculable (se excluye)"}, uso="Serie minuto a minuto para τ"),
    V("PAXMIN", "PAXMXM", "MIMS del eje X", "continua", minimo=0, unidad="MIMS", valores_especiales={-0.01: "No calculable"}),
    V("PAXMIN", "PAXMYM", "MIMS del eje Y", "continua", minimo=0, unidad="MIMS", valores_especiales={-0.01: "No calculable"}),
    V("PAXMIN", "PAXMZM", "MIMS del eje Z", "continua", minimo=0, unidad="MIMS", valores_especiales={-0.01: "No calculable"}),
    V("PAXMIN", "PAXPREDM", "Predicción de vigilia, sueño o no uso", "categorica",
      {1: "Uso en vigilia", 2: "Uso en sueño", 3: "No uso", 4: "Desconocido"}),
    V("PAXMIN", "PAXTRANM", "Minuto de transición entre estados", "categorica", {0: "No", 1: "Sí"}),
    V("PAXMIN", "PAXLXMM", "Lux medio del minuto", "continua", minimo=0, maximo=2500, unidad="lux",
      valores_especiales={2500: "2500 o más (truncado)"}),
    V("PAXMIN", "PAXLXSDM", "Desviación estándar de lux en el minuto", "continua", minimo=0, unidad="lux"),
    V("PAXMIN", "PAXQFM", "Conteo de banderas de calidad del minuto", "continua", minimo=0,
      uso="> 0 = minuto inválido"),
    V("PAXMIN", "PAXFLGSM", "Banderas de calidad activadas (letras A-Y concatenadas)", "texto"),
    # ---------------------------------------------------------------- MORT
    V("MORT", "SEQN", "Número de secuencia (columnas 1-14 del archivo, PUBLICID)", "id"),
    V("MORT", "ELIGSTAT", "Elegibilidad para el seguimiento de mortalidad", "categorica",
      {1: "Elegible", 2: "Menor de 18 años, no publicado", 3: "Inelegible"}, uso="Filtro de inclusión (= 1)"),
    V("MORT", "MORTSTAT", "Estado vital al cierre del seguimiento", "categorica",
      {0: "Se asume vivo", 1: "Se asume fallecido"}, uso="Evento del modelo de supervivencia"),
    V("MORT", "UCOD_LEADING", "Causa básica de muerte, recodificación de causas principales", "categorica",
      {1: "Enfermedades del corazón", 2: "Neoplasias malignas", 3: "Enfermedades crónicas de vías respiratorias inferiores",
       4: "Accidentes (lesiones no intencionales)", 5: "Enfermedades cerebrovasculares", 6: "Enfermedad de Alzheimer",
       7: "Diabetes mellitus", 8: "Influenza y neumonía", 9: "Nefritis, síndrome nefrótico y nefrosis",
       10: "Todas las demás causas"},
      uso="Análisis por causa; el NCHS publica menos códigos para ciclos recientes"),
    V("MORT", "DIABETES", "Diabetes mencionada entre las causas múltiples de muerte", "categorica", SI_NO_01),
    V("MORT", "HYPERTEN", "Hipertensión mencionada entre las causas múltiples de muerte", "categorica", SI_NO_01),
    V("MORT", "PERMTH_INT", "Meses de seguimiento desde la entrevista", "continua", minimo=0, unidad="meses"),
    V("MORT", "PERMTH_EXM", "Meses de seguimiento desde el examen MEC", "continua", minimo=0, unidad="meses",
      uso="Tiempo del modelo (la actigrafía empieza después del MEC)"),
    # ---------------------------------------------------------------- COV (covariables de la referencia)
    V("DEMO", "RIDRETH1", "Raza y origen hispano (5 categorías)", "categorica",
      {1: "Mexicano-americano", 2: "Otro hispano", 3: "Blanco no hispano", 4: "Negro no hispano", 5: "Otra"},
      uso="No se usa: la referencia distingue asiáticos (RIDRETH3)"),
    V("COV", "BMXBMI", "Índice de masa corporal (BMX)", "continua", minimo=10, maximo=90, unidad="kg/m2",
      uso="Covariable IMC; faltante excluye"),
    V("COV", "DIQ010", "Diabetes diagnosticada por un médico (DIQ)", "categorica",
      {1: "Sí", 2: "No", 3: "Limítrofe", 7: "Se negó", 9: "No sabe"}, uso="DIABETES (3 cuenta como no); 7/9 excluye"),
    V("COV", "MCQ160B", "Insuficiencia cardíaca congestiva (MCQ)", "categorica", {1: "Sí", 2: "No"}, uso="ICC; 7/9 excluye"),
    V("COV", "MCQ160C", "Enfermedad coronaria (MCQ)", "categorica", {1: "Sí", 2: "No"}, uso="ENF_CORONARIA; 7/9 excluye"),
    V("COV", "MCQ160E", "Infarto de miocardio (MCQ)", "categorica", {1: "Sí", 2: "No"}, uso="INFARTO; 7/9 excluye"),
    V("COV", "MCQ160F", "Accidente cerebrovascular (MCQ)", "categorica", {1: "Sí", 2: "No"}, uso="ACV; 7/9 excluye"),
    V("COV", "MCQ220", "Algún cáncer o neoplasia maligna (MCQ)", "categorica", {1: "Sí", 2: "No"}, uso="CANCER; 7/9 excluye"),
    V("COV", "SMQ020", "Fumó al menos 100 cigarrillos en la vida (SMQ)", "categorica", {1: "Sí", 2: "No"}, uso="TABAQUISMO"),
    V("COV", "SMQ040", "Fuma cigarrillos actualmente (SMQ)", "categorica",
      {1: "Todos los días", 2: "Algunos días", 3: "No fuma"}, uso="TABAQUISMO: actual o exfumador"),
    V("COV", "ALQ101", "Al menos 12 tragos en algún año (ALQ)", "categorica", {1: "Sí", 2: "No"}, uso="ALCOHOL"),
    V("COV", "ALQ110", "Al menos 12 tragos en la vida (ALQ)", "categorica", {1: "Sí", 2: "No"}, uso="ALCOHOL"),
    V("COV", "ALQ120Q", "Frecuencia de consumo en los últimos 12 meses (ALQ)", "continua", minimo=0, maximo=365,
      valores_especiales={777: "Se negó", 999: "No sabe"}, uso="ALCOHOL"),
    V("COV", "ALQ120U", "Unidad de ALQ120Q (ALQ)", "categorica", {1: "Semana", 2: "Mes", 3: "Año"}, uso="ALCOHOL"),
    V("COV", "ALQ130", "Tragos promedio por día de consumo (ALQ)", "continua", minimo=1, maximo=25,
      valores_especiales={777: "Se negó", 999: "No sabe"}, uso="ALCOHOL: moderado ≤ 14 (h) o ≤ 7 (m) por semana"),
    V("COV", "PFQ054", "Necesita equipo especial para caminar (PFQ)", "categorica",
      {1: "Sí", 2: "No", 7: "Se negó", 9: "No sabe"}, uso="PROBLEMA_MOVILIDAD si 1"),
    V("COV", "PFQ061B", "Dificultad para caminar un cuarto de milla (PFQ)", "categorica",
      {1: "Ninguna", 2: "Alguna", 3: "Mucha", 4: "No puede", 5: "No lo hace", 7: "Se negó", 9: "No sabe"},
      uso="PROBLEMA_MOVILIDAD si 2-5; salto del cuestionario = sin problema"),
    V("COV", "PFQ061C", "Dificultad para subir 10 escalones (PFQ)", "categorica",
      {1: "Ninguna", 2: "Alguna", 3: "Mucha", 4: "No puede", 5: "No lo hace", 7: "Se negó", 9: "No sabe"},
      uso="PROBLEMA_MOVILIDAD si 2-5"),
    V("COV", "HUQ010", "Salud general autorreportada (HUQ)", "categorica",
      {1: "Excelente", 2: "Muy buena", 3: "Buena", 4: "Regular", 5: "Mala", 7: "Se negó", 9: "No sabe"},
      uso="SALUD_GENERAL; 7/9 excluye"),
]

POR_ARCHIVO: dict[str, list[Variable]] = {}
for _v in VARIABLES:
    POR_ARCHIVO.setdefault(_v.archivo, []).append(_v)


def buscar(archivo: str, nombre: str) -> Variable | None:
    for v in POR_ARCHIVO.get(archivo, []):
        if v.nombre == nombre:
            return v
    return None


def como_tabla() -> pd.DataFrame:
    filas = []
    for v in VARIABLES:
        if v.codigos:
            dominio = "; ".join(f"{k} = {e}" for k, e in v.codigos.items())
        elif v.minimo is not None and v.maximo is not None:
            dominio = f"{v.minimo:g} a {v.maximo:g}"
        elif v.minimo is not None:
            dominio = f"≥ {v.minimo:g}"
        elif v.maximo is not None:
            dominio = f"≤ {v.maximo:g}"
        else:
            dominio = ""
        if v.valores_especiales:
            dominio += ("; " if dominio else "") + "; ".join(f"{k:g} = {e}" for k, e in v.valores_especiales.items())
        filas.append({"archivo": v.archivo, "variable": v.nombre, "etiqueta": v.etiqueta, "tipo": TIPOS[v.tipo],
                      "unidad": v.unidad, "dominio": dominio, "uso_en_linea1": v.uso})
    return pd.DataFrame(filas)


def a_markdown() -> str:
    tabla = como_tabla()
    lineas = [
        "# Diccionario de variables: Línea 1",
        "",
        "Generado con `python -m linea1.data.diccionario`. Fuente: documentación oficial de cada archivo",
        "de NHANES 2011-2012 (G) y 2013-2014 (H) y diccionario de los archivos públicos de mortalidad",
        "vinculada del NCHS. Los dos ciclos comparten nombres de variables.",
        "",
        "Notas generales:",
        "",
        "- En los XPT, un faltante aparece como `.` y pandas lo lee como NaN.",
        "- El primer y el último día de acelerometría son parciales (el uso empieza después del examen MEC).",
        "- PAXHR no trae la hora de reloj; se deriva como `PAXMSTD + (PAXSSNHP - PAXSSNDP) / 80` segundos,",
        "  usando la fila de PAXDAY del mismo día.",
        "- El archivo de mortalidad es de ancho fijo: SEQN 1-14, ELIGSTAT 15, MORTSTAT 16, UCOD_LEADING 17-19,",
        "  DIABETES 20, HYPERTEN 21, PERMTH_INT 43-45, PERMTH_EXM 46-48. Es la versión pública 2019; la",
        "  vinculación de 2022 solo está disponible en uso restringido (centros de datos del NCHS).",
        "- DEMO tiene más variables que las listadas; aquí solo están las que usa la Línea 1.",
        "",
    ]
    for archivo, descripcion in ARCHIVOS.items():
        sub = tabla[tabla["archivo"] == archivo].drop(columns="archivo")
        lineas += [f"## {archivo}", "", descripcion, "", "| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |",
                   "|---|---|---|---|---|---|"]
        for _, f in sub.iterrows():
            lineas.append(f"| {f['variable']} | {f['etiqueta']} | {f['tipo']} | {f['unidad']} | {f['dominio']} | {f['uso_en_linea1']} |")
        lineas.append("")
    return "\n".join(lineas)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(a_markdown())
