# Diccionario de variables: Línea 1

Generado con `python -m linea1.data.diccionario`. Fuente: documentación oficial de cada archivo
de NHANES 2011-2012 (G) y 2013-2014 (H) y diccionario de los archivos públicos de mortalidad
vinculada del NCHS. Los dos ciclos comparten nombres de variables.

Notas generales:

- En los XPT, un faltante aparece como `.` y pandas lo lee como NaN.
- El primer y el último día de acelerometría son parciales (el uso empieza después del examen MEC).
- PAXHR no trae la hora de reloj; se deriva como `PAXMSTD + (PAXSSNHP - PAXSSNDP) / 80` segundos,
  usando la fila de PAXDAY del mismo día.
- El archivo de mortalidad es de ancho fijo: SEQN 1-14, ELIGSTAT 15, MORTSTAT 16, UCOD_LEADING 17-19,
  DIABETES 20, HYPERTEN 21, PERMTH_INT 43-45, PERMTH_EXM 46-48. Es la versión pública 2019; la
  vinculación de 2022 solo está disponible en uso restringido (centros de datos del NCHS).
- DEMO tiene más variables que las listadas; aquí solo están las que usa la Línea 1.

## DEMO

Demografía (DEMO_G, DEMO_H). Una fila por participante de la encuesta.

| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |
|---|---|---|---|---|---|
| SEQN | Número de secuencia del participante | identificador |  |  | Llave de unión entre todos los archivos |
| RIDSTATR | Estado de entrevista y examen | categórica |  | 1 = Solo entrevistado; 2 = Entrevistado y examinado en el MEC | Filtro de inclusión (= 2) |
| RIAGENDR | Sexo | categórica |  | 1 = Hombre; 2 = Mujer | Covariable |
| RIDAGEYR | Edad en años al momento del cribado | continua | años | 0 a 80; 80 = 80 años o más (truncada) | Filtro 50-80 y covariable |
| RIDRETH3 | Raza y origen hispano, con asiático no hispano | categórica |  | 1 = Mexicano-americano; 2 = Otro hispano; 3 = Blanco no hispano; 4 = Negro no hispano; 6 = Asiático no hispano; 7 = Otra raza o multirracial | Covariable |
| DMDEDUC2 | Nivel educativo, adultos de 20 años o más | categórica |  | 1 = Menos de 9.º grado; 2 = 9.º a 11.º grado (incluye 12.º sin diploma); 3 = Bachiller o equivalente (GED); 4 = Universidad incompleta o título asociado; 5 = Universitario o superior; 7 = Se negó a responder; 9 = No sabe | Covariable; 7 y 9 se tratan como faltantes |
| INDFMPIR | Razón entre ingreso familiar y umbral de pobreza | continua |  | 0 a 5; 5 = 5 o más (truncada) | Covariable socioeconómica |
| RIDEXMON | Semestre del examen | categórica |  | 1 = 1 de noviembre a 30 de abril; 2 = 1 de mayo a 31 de octubre | Control de estacionalidad |
| WTINT2YR | Peso muestral de entrevista, 2 años | continua |  | ≥ 0 | No se usa: la cohorte es del MEC |
| WTMEC2YR | Peso muestral del examen MEC, 2 años | continua |  | ≥ 0; 0 = No examinado | Peso de 4 años = WTMEC2YR / 2 |
| SDMVPSU | Unidad primaria de muestreo enmascarada (varianza) | categórica |  | 1 = PSU 1; 2 = PSU 2; 3 = PSU 3 (solo algunos estratos de 2011-2012) | Diseño muestral |
| SDMVSTRA | Estrato enmascarado (varianza) | continua |  | 90 a 118 | Diseño muestral; 90-103 en 2011-2012 y 104-118 en 2013-2014 |
| RIDRETH1 | Raza y origen hispano (5 categorías) | categórica |  | 1 = Mexicano-americano; 2 = Otro hispano; 3 = Blanco no hispano; 4 = Negro no hispano; 5 = Otra | No se usa: la referencia distingue asiáticos (RIDRETH3) |

## PAXHD

Encabezado del acelerómetro (PAXHD_G, PAXHD_H). Una fila por participante con PAM.

| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |
|---|---|---|---|---|---|
| SEQN | Número de secuencia del participante | identificador |  |  |  |
| PAXSTS | Estado de los datos del monitor de actividad | categórica |  | 1 = Con datos; 2 = Sin datos | Filtro de inclusión (= 1) |
| PAXSENID | Identificador del dispositivo | texto |  |  | Control de calidad por equipo |
| PAXFDAY | Día de la semana en que empezó la medición | categórica |  | 1 = Domingo; 2 = Lunes; 3 = Martes; 4 = Miércoles; 5 = Jueves; 6 = Viernes; 7 = Sábado |  |
| PAXLDAY | Último día con mediciones | categórica |  | 1 = Día 1 de uso; 2 = Día 2 de uso; 3 = Día 3 de uso; 4 = Día 4 de uso; 5 = Día 5 de uso; 6 = Día 6 de uso; 7 = Día 7 de uso; 8 = Día 8 de uso; 9 = Día 9 de uso | Duración del registro |
| PAXFTIME | Hora del primer dato en el archivo GT3X | hora | HH:MM:SS |  |  |
| PAXETLDY | Hora de fin del último día | hora | HH:MM:SS |  |  |
| PAXHAND | Monitor en la mano no dominante | categórica |  | 1 = Sí, no dominante; 2 = No, dominante; 9 = Desconocido | Sensibilidad |
| PAXORENT | Orientación del monitor en la muñeca | categórica |  | 1 = Dorsal; 2 = Palmar | Sensibilidad |

## PAXDAY

Resumen diario del acelerómetro (PAXDAY_G, PAXDAY_H). Hasta 9 filas por participante.

| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |
|---|---|---|---|---|---|
| SEQN | Número de secuencia del participante | identificador |  |  |  |
| PAXDAYD | Día de uso al que corresponde la fila | categórica |  | 1 = Día 1 de uso; 2 = Día 2 de uso; 3 = Día 3 de uso; 4 = Día 4 de uso; 5 = Día 5 de uso; 6 = Día 6 de uso; 7 = Día 7 de uso; 8 = Día 8 de uso; 9 = Día 9 de uso | El día 1 y el último son parciales |
| PAXDAYWD | Día de la semana | categórica |  | 1 = Domingo; 2 = Lunes; 3 = Martes; 4 = Miércoles; 5 = Jueves; 6 = Viernes; 7 = Sábado | Efecto fin de semana |
| PAXSSNDP | Número de muestra (80 Hz) del inicio del día | continua |  | ≥ 0 | Ancla para derivar la hora de reloj de PAXHR |
| PAXMSTD | Hora de inicio del día | hora | HH:MM:SS |  | 00:00:00 salvo el primer día |
| PAXTMD | Minutos con datos en el día | continua | min | 0 a 1440 | Día completo si = 1440 |
| PAXAISMD | Muestras de 80 Hz en modo de reposo del equipo | continua | muestras | ≥ 0 |  |
| PAXVMD | Minutos válidos sin bandera de calidad | continua | min | 0 a 1440 | Suma de vigilia, sueño, no uso y desconocido |
| PAXMTSD | Suma diaria de MIMS triaxial (minutos válidos) | continua | MIMS | ≥ 0 | Actividad diaria total |
| PAXWWMD | Minutos válidos de uso en vigilia | continua | min | 0 a 1440 | Regla de día válido vigilia_600 |
| PAXSWMD | Minutos válidos de uso en sueño | continua | min | 0 a 1440 | Regla de día válido uso_1368 |
| PAXNWMD | Minutos válidos de no uso | continua | min | 0 a 1440 |  |
| PAXUMD | Minutos válidos de estado desconocido | continua | min | 0 a 1440 |  |
| PAXLXSD | Suma diaria de lux en minutos válidos | continua | lux | ≥ 0 |  |
| PAXQFD | Conteo diario de banderas de calidad | continua |  | ≥ 0 | 0 = sin banderas; no es un conteo de minutos |

## PAXHR

Resumen por hora del acelerómetro (PAXHR_G, PAXHR_H). Hasta 194 filas por participante.

| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |
|---|---|---|---|---|---|
| SEQN | Número de secuencia del participante | identificador |  |  |  |
| PAXDAYH | Día de uso al que corresponde la hora | categórica |  | 1 = Día 1 de uso; 2 = Día 2 de uso; 3 = Día 3 de uso; 4 = Día 4 de uso; 5 = Día 5 de uso; 6 = Día 6 de uso; 7 = Día 7 de uso; 8 = Día 8 de uso; 9 = Día 9 de uso |  |
| PAXDAYWH | Día de la semana de la hora | categórica |  | 1 = Domingo; 2 = Lunes; 3 = Martes; 4 = Miércoles; 5 = Jueves; 6 = Viernes; 7 = Sábado |  |
| PAXSSNHP | Número de muestra (80 Hz) del inicio de la hora | continua |  | ≥ 0 | Hora de reloj = PAXMSTD + (PAXSSNHP - PAXSSNDP) / 80 s |
| PAXTMH | Minutos con datos en la hora | continua | min | 1 a 60 |  |
| PAXAISMH | Muestras de 80 Hz en modo de reposo del equipo | continua | muestras | ≥ 0 |  |
| PAXVMH | Minutos válidos sin bandera de calidad | continua | min | 0 a 60 |  |
| PAXMTSH | Suma horaria de MIMS triaxial (minutos válidos) | continua | MIMS | ≥ 0 | Serie horaria para τ (AR(1)) y para M10 |
| PAXWWMH | Minutos válidos de uso en vigilia | continua | min | 0 a 60 |  |
| PAXSWMH | Minutos válidos de uso en sueño | continua | min | 0 a 60 |  |
| PAXNWMH | Minutos válidos de no uso | continua | min | 0 a 60 |  |
| PAXUMH | Minutos válidos de estado desconocido | continua | min | 0 a 60 |  |
| PAXLXSH | Suma horaria de lux en minutos válidos | continua | lux | ≥ 0 |  |
| PAXQFH | Conteo horario de banderas de calidad | continua |  | ≥ 0 |  |

## PAXMIN

Minuto a minuto del acelerómetro (PAXMIN_G, PAXMIN_H). Unas 11.500 filas por participante.

| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |
|---|---|---|---|---|---|
| SEQN | Número de secuencia del participante | identificador |  |  |  |
| PAXDAYM | Día de uso del minuto | categórica |  | 1 = Día 1 de uso; 2 = Día 2 de uso; 3 = Día 3 de uso; 4 = Día 4 de uso; 5 = Día 5 de uso; 6 = Día 6 de uso; 7 = Día 7 de uso; 8 = Día 8 de uso; 9 = Día 9 de uso |  |
| PAXDAYWM | Día de la semana del minuto | categórica |  | 1 = Domingo; 2 = Lunes; 3 = Martes; 4 = Miércoles; 5 = Jueves; 6 = Viernes; 7 = Sábado |  |
| PAXSSNMP | Número de muestra (80 Hz) del inicio del minuto | continua |  | ≥ 0 |  |
| PAXTSM | Segundos con datos en el minuto | continua | s | 0 a 60 |  |
| PAXAISMM | Muestras de 80 Hz en modo de reposo del equipo | continua |  | 0 a 4800 |  |
| PAXMTSM | MIMS triaxial del minuto | continua | MIMS | ≥ 0; -0.01 = No calculable (se excluye) | Serie minuto a minuto para τ |
| PAXMXM | MIMS del eje X | continua | MIMS | ≥ 0; -0.01 = No calculable |  |
| PAXMYM | MIMS del eje Y | continua | MIMS | ≥ 0; -0.01 = No calculable |  |
| PAXMZM | MIMS del eje Z | continua | MIMS | ≥ 0; -0.01 = No calculable |  |
| PAXPREDM | Predicción de vigilia, sueño o no uso | categórica |  | 1 = Uso en vigilia; 2 = Uso en sueño; 3 = No uso; 4 = Desconocido |  |
| PAXTRANM | Minuto de transición entre estados | categórica |  | 0 = No; 1 = Sí |  |
| PAXLXMM | Lux medio del minuto | continua | lux | 0 a 2500; 2500 = 2500 o más (truncado) |  |
| PAXLXSDM | Desviación estándar de lux en el minuto | continua | lux | ≥ 0 |  |
| PAXQFM | Conteo de banderas de calidad del minuto | continua |  | ≥ 0 | > 0 = minuto inválido |
| PAXFLGSM | Banderas de calidad activadas (letras A-Y concatenadas) | texto |  |  |  |

## MORT

Mortalidad vinculada, archivo público versión 2019 (ancho fijo, una fila por SEQN).

| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |
|---|---|---|---|---|---|
| SEQN | Número de secuencia (columnas 1-14 del archivo, PUBLICID) | identificador |  |  |  |
| ELIGSTAT | Elegibilidad para el seguimiento de mortalidad | categórica |  | 1 = Elegible; 2 = Menor de 18 años, no publicado; 3 = Inelegible | Filtro de inclusión (= 1) |
| MORTSTAT | Estado vital al cierre del seguimiento | categórica |  | 0 = Se asume vivo; 1 = Se asume fallecido | Evento del modelo de supervivencia |
| UCOD_LEADING | Causa básica de muerte, recodificación de causas principales | categórica |  | 1 = Enfermedades del corazón; 2 = Neoplasias malignas; 3 = Enfermedades crónicas de vías respiratorias inferiores; 4 = Accidentes (lesiones no intencionales); 5 = Enfermedades cerebrovasculares; 6 = Enfermedad de Alzheimer; 7 = Diabetes mellitus; 8 = Influenza y neumonía; 9 = Nefritis, síndrome nefrótico y nefrosis; 10 = Todas las demás causas | Análisis por causa; el NCHS publica menos códigos para ciclos recientes |
| DIABETES | Diabetes mencionada entre las causas múltiples de muerte | categórica |  | 0 = No; 1 = Sí |  |
| HYPERTEN | Hipertensión mencionada entre las causas múltiples de muerte | categórica |  | 0 = No; 1 = Sí |  |
| PERMTH_INT | Meses de seguimiento desde la entrevista | continua | meses | ≥ 0 |  |
| PERMTH_EXM | Meses de seguimiento desde el examen MEC | continua | meses | ≥ 0 | Tiempo del modelo (la actigrafía empieza después del MEC) |

## COV

Cuestionarios y examen para las covariables de la referencia (BMX, DIQ, MCQ, SMQ, ALQ, PFQ, HUQ; ciclos G y H). Derivación en src/linea1/data/covariables.py (ADR-0006).

| Variable | Etiqueta | Tipo | Unidad | Dominio | Uso en la Línea 1 |
|---|---|---|---|---|---|
| BMXBMI | Índice de masa corporal (BMX) | continua | kg/m2 | 10 a 90 | Covariable IMC; faltante excluye |
| DIQ010 | Diabetes diagnosticada por un médico (DIQ) | categórica |  | 1 = Sí; 2 = No; 3 = Limítrofe; 7 = Se negó; 9 = No sabe | DIABETES (3 cuenta como no); 7/9 excluye |
| MCQ160B | Insuficiencia cardíaca congestiva (MCQ) | categórica |  | 1 = Sí; 2 = No | ICC; 7/9 excluye |
| MCQ160C | Enfermedad coronaria (MCQ) | categórica |  | 1 = Sí; 2 = No | ENF_CORONARIA; 7/9 excluye |
| MCQ160E | Infarto de miocardio (MCQ) | categórica |  | 1 = Sí; 2 = No | INFARTO; 7/9 excluye |
| MCQ160F | Accidente cerebrovascular (MCQ) | categórica |  | 1 = Sí; 2 = No | ACV; 7/9 excluye |
| MCQ220 | Algún cáncer o neoplasia maligna (MCQ) | categórica |  | 1 = Sí; 2 = No | CANCER; 7/9 excluye |
| SMQ020 | Fumó al menos 100 cigarrillos en la vida (SMQ) | categórica |  | 1 = Sí; 2 = No | TABAQUISMO |
| SMQ040 | Fuma cigarrillos actualmente (SMQ) | categórica |  | 1 = Todos los días; 2 = Algunos días; 3 = No fuma | TABAQUISMO: actual o exfumador |
| ALQ101 | Al menos 12 tragos en algún año (ALQ) | categórica |  | 1 = Sí; 2 = No | ALCOHOL |
| ALQ110 | Al menos 12 tragos en la vida (ALQ) | categórica |  | 1 = Sí; 2 = No | ALCOHOL |
| ALQ120Q | Frecuencia de consumo en los últimos 12 meses (ALQ) | continua |  | 0 a 365; 777 = Se negó; 999 = No sabe | ALCOHOL |
| ALQ120U | Unidad de ALQ120Q (ALQ) | categórica |  | 1 = Semana; 2 = Mes; 3 = Año | ALCOHOL |
| ALQ130 | Tragos promedio por día de consumo (ALQ) | continua |  | 1 a 25; 777 = Se negó; 999 = No sabe | ALCOHOL: moderado ≤ 14 (h) o ≤ 7 (m) por semana |
| PFQ054 | Necesita equipo especial para caminar (PFQ) | categórica |  | 1 = Sí; 2 = No; 7 = Se negó; 9 = No sabe | PROBLEMA_MOVILIDAD si 1 |
| PFQ061B | Dificultad para caminar un cuarto de milla (PFQ) | categórica |  | 1 = Ninguna; 2 = Alguna; 3 = Mucha; 4 = No puede; 5 = No lo hace; 7 = Se negó; 9 = No sabe | PROBLEMA_MOVILIDAD si 2-5; salto del cuestionario = sin problema |
| PFQ061C | Dificultad para subir 10 escalones (PFQ) | categórica |  | 1 = Ninguna; 2 = Alguna; 3 = Mucha; 4 = No puede; 5 = No lo hace; 7 = Se negó; 9 = No sabe | PROBLEMA_MOVILIDAD si 2-5 |
| HUQ010 | Salud general autorreportada (HUQ) | categórica |  | 1 = Excelente; 2 = Muy buena; 3 = Buena; 4 = Regular; 5 = Mala; 7 = Se negó; 9 = No sabe | SALUD_GENERAL; 7/9 excluye |
