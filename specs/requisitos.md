# Requisitos

Formato EARS (Easy Approach to Requirements Syntax):

- Ubicuo: «El sistema deberá ...»
- Por evento: «Cuando <evento>, el sistema deberá ...»
- Por estado: «Mientras <estado>, el sistema deberá ...»
- No deseado: «Si <condición>, entonces el sistema deberá ...»

Estados: `implementado` (código y prueba en el repo), `pendiente`, `bloqueado` (espera una decisión
de `specs/decisiones-abiertas.md`). La columna «Verificación» nombra la prueba o el reporte que lo
demuestra.

## Datos (REQ-DAT)

| ID | Requisito | Estado | Verificación |
|---|---|---|---|
| REQ-DAT-001 | El sistema deberá descargar DEMO, PAXHD, PAXDAY y PAXHR de ambos ciclos y los archivos públicos de mortalidad 2019 desde las URL de `config/config.yaml`. | implementado | `src/linea1/data/descarga.py` |
| REQ-DAT-002 | Cuando se descargue un archivo, el sistema deberá registrar URL, tamaño, SHA-256 y fecha en `data/raw/manifest.json`. | implementado | `descarga.py`, prueba manual con servidor local |
| REQ-DAT-003 | Si un archivo ya existe con el mismo tamaño y está en el manifiesto, entonces el sistema deberá omitir la descarga salvo con `--forzar`. | implementado | `descarga.py` |
| REQ-DAT-004 | Cuando se pida `--minuto`, el sistema deberá descargar PAXMIN_G y PAXMIN_H. | implementado | `descarga.py` |
| REQ-DAT-005 | El sistema deberá leer los XPT y guardar una copia Parquet en `data/interim/`. | implementado | `lectura.leer_xpt` |
| REQ-DAT-006 | Si pandas devuelve valores de magnitud menor que 1e-70 en columnas numéricas, entonces el sistema deberá convertirlos en 0. | implementado | `lectura.limpiar_ceros_sas` |
| REQ-DAT-007 | El sistema deberá leer el archivo de mortalidad de ancho fijo con las posiciones del NCHS y crear SEQN desde PUBLICID. | implementado | `tests/test_paso1.py::test_lectura_mortalidad` |
| REQ-DAT-008 | Si menos del 90 % de los SEQN de DEMO aparecen en el archivo de mortalidad, entonces el sistema deberá detenerse con un error que muestre el cruce. | implementado | `revision.chequeo_union_mortalidad` |
| REQ-DAT-010 | El sistema deberá descargar y leer los archivos de `fuentes.nhanes_covariables` (BMX, DIQ, MCQ, SMQ, ALQ, PFQ, HUQ). | implementado | `descarga.lista_de_archivos`, `covariables.cargar_covariables` |
| REQ-DAT-009 | El sistema deberá validar cada archivo contra `src/linea1/data/diccionario.py` y reportar columnas faltantes, columnas no documentadas, códigos no documentados y valores fuera de rango. | implementado | `tests/test_exploratorio.py` |

## Cohorte (REQ-COH)

| ID | Requisito | Estado | Verificación |
|---|---|---|---|
| REQ-COH-001 | El sistema deberá construir la cohorte en este orden: RIDSTATR = 2, edad en el rango de la configuración, PAXSTS = 1, mínimo de días válidos, ELIGSTAT = 1, MORTSTAT y PERMTH_EXM no faltantes. | implementado | `tests/test_paso1.py::test_cohorte_conocida` |
| REQ-COH-002 | El sistema deberá reportar el embudo de inclusión con n, muertes y excluidos en cada paso. | implementado | `reports/embudo.csv` |
| REQ-COH-003 | El sistema deberá calcular n y muertes para las 28 combinaciones de regla de día válido, mínimo de días y días completos, ordenadas por cercanía a la referencia. | implementado | `reports/sensibilidad.csv` |
| REQ-COH-004 | Cuando el investigador elija la regla de día válido (DA-01), el sistema deberá reproducir n = 3653 y 416 muertes, o documentar la diferencia. | implementado (ADR-0005: 3653 y 416 exactos) | `reports/revision_inicial.md` |
| REQ-COH-005 | El sistema deberá ofrecer la regla de día válido `uso_1368_con_desconocido`: PAXWWMD + PAXSWMD + PAXUMD ≥ 1368. | implementado | `tests/test_cohorte_referencia.py::test_regla_uso_con_desconocido` |
| REQ-COH-006 | Cuando `excluir_covariables_faltantes` sea verdadero, el sistema deberá excluir a quien tenga faltante, «no sabe» o «se negó» en las covariables requeridas de la referencia, conservando el alcohol con categoría «faltante». | implementado | `tests/test_cohorte_referencia.py::test_covariables_faltantes` |
| REQ-COH-007 | El sistema deberá crear `EVENTO` y tratar como censura las muertes con UCOD_LEADING en `causas_censuradas`. | implementado | `tests/test_cohorte_referencia.py::test_censura_accidentes` |

## Exploratorio (REQ-EXP)

| ID | Requisito | Estado | Verificación |
|---|---|---|---|
| REQ-EXP-001 | El sistema deberá derivar la hora de reloj de cada fila de PAXHR como PAXMSTD + (PAXSSNHP − PAXSSNDP) / 80 segundos. | implementado (provisional, ADR-0004) | `tests/test_exploratorio.py::test_exploratorio_completo` |
| REQ-EXP-002 | El sistema deberá reportar por persona las horas registradas, las horas completas y la racha más larga de horas completas consecutivas. | implementado | `tests/test_exploratorio.py::test_rachas_de_horas` |
| REQ-EXP-003 | El sistema deberá producir tablas descriptivas por estado vital, tasas crudas por 1000 personas-año y Kaplan-Meier crudo por tercil de actividad y grupo de edad. | implementado | `tests/test_exploratorio.py::test_kaplan_meier_a_mano` |
| REQ-EXP-004 | Cuando se pida `--minuto`, el sistema deberá perfilar PAXMIN por bloques hasta un máximo de filas configurable. | implementado | `tests/test_exploratorio.py::test_perfil_minuto` |

## Características (REQ-FEA)

| ID | Requisito | Estado | Verificación |
|---|---|---|---|
| REQ-FEA-001 | El sistema deberá calcular M10 por persona según la especificación de la publicación de referencia. | implementado | `tests/test_evaluacion_actividad.py::test_ventanas_extremas_circular` |
| REQ-FEA-002 | El sistema deberá estimar φ y τ = −Δt / ln φ por persona a partir de la serie definida en DA-03 y DA-04. | implementado (ADR-0010) | `tests/test_resiliencia_edad.py::test_tau_recupera_ar1_con_ritmo` |
| REQ-FEA-003 | Si φ ≤ 0 o φ ≥ 1, o la serie no tiene datos suficientes, entonces el sistema deberá marcar τ como no estimable con el motivo, sin imputarlo en silencio. | implementado | `tests/test_resiliencia_edad.py::test_tau_no_estimable` |
| REQ-FEA-004 | El sistema deberá calcular PhenoAge sin PCR por persona con los biomarcadores disponibles en NHANES 2011-2014. | implementado (ADR-0009) | `tests/test_resiliencia_edad.py::test_phenoage_lineal_en_xb` |
| REQ-FEA-005 | El sistema deberá calcular la edad biológica KDM con los biomarcadores que se definan en DA-05. | implementado (ADR-0009) | `tests/test_resiliencia_edad.py::test_kdm_sigue_la_edad` |

## Modelos y evaluación (REQ-MOD, REQ-EVA)

| ID | Requisito | Estado | Verificación |
|---|---|---|---|
| REQ-MOD-001 | El sistema deberá ajustar los modelos de la escalera M0 a M5 con la misma cohorte, el mismo desenlace y el mismo esquema de validación. | implementado (ADR-0011) | `tests/test_escalera.py::test_escalera_detecta_tau_verdadero` |
| REQ-MOD-002 | El sistema deberá ajustar toda transformación aprendida (imputación, escalado, hiperparámetros) solo con la partición de entrenamiento de cada pliegue. | implementado | `escalera.preparar_pliegue`, `cox.ajustar`, `ml.ajustar_codificador` |
| REQ-EVA-001 | El sistema deberá reportar C-index, AUC dependiente del tiempo y calibración para cada modelo, con intervalos de incertidumbre. | implementado | `tests/test_evaluacion_actividad.py::test_concordancia_a_mano`, `tests/test_escalera.py` |
| REQ-EVA-002 | El sistema deberá marcar un modelo de ML como conservado solo si supera al modelo base en las tres métricas. | implementado | `analisis_principal.main` (regla de la escalera) |
| REQ-EVA-003 | Cuando un modelo de ML se conserve, el sistema deberá calcular valores SHAP para explicar la ganancia. | no aplica: ningún modelo de ML se conservó (docs/resultados.md) | `analisis_principal.main` |
| REQ-EVA-004 | El sistema deberá ejecutar los controles negativos definidos en el preregistro. | implementado (ADR-0011) | `analisis_principal.permutacion_tau`, NC2 |

## No funcionales (REQ-NFR)

| ID | Requisito | Estado | Verificación |
|---|---|---|---|
| REQ-NFR-001 | El sistema deberá correr en Python 3.11 o superior con las dependencias de `pyproject.toml`. | implementado | Instalación limpia |
| REQ-NFR-002 | El sistema deberá procesar PAXMIN sin cargar el archivo completo en memoria. | implementado | `exploratorio.perfil_minuto` |
| REQ-NFR-003 | El sistema deberá fijar semillas de aleatoriedad desde la configuración. | implementado | `config.yaml` (`validacion.semilla`) |
| REQ-NFR-004 | El sistema no deberá versionar datos de NHANES ni de mortalidad. | implementado | `.gitignore` |
