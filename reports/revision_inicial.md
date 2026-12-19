# Revisión inicial de datos: NHANES 2011-2014 y mortalidad vinculada (2019)

Criterios aplicados: edad 50-79, regla de día válido `uso_1368_con_desconocido`, mínimo 3 días válidos, solo días completos = False, excluir covariables faltantes = True. Especificación: Leroux et al., 2024 (ADR-0005, ADR-0006).

Resultado: **n = 3653**, **muertes = 424**, **eventos = 416** (muertes sin las causas censuradas [4]; referencia: n = 3653, eventos = 416).

## Inventario de archivos
| archivo | filas | columnas | participantes |
|---|---|---|---|
| DEMO_G | 9756 | 48 | 9756 |
| DEMO_H | 10175 | 48 | 10175 |
| PAXHD_G | 7821 | 9 | 7821 |
| PAXHD_H | 8913 | 9 | 8913 |
| PAXDAY_G | 61168 | 15 | 6917 |
| PAXDAY_H | 69018 | 15 | 7776 |
| PAXHR_G | 1307994 | 14 | 6917 |
| PAXHR_H | 1477045 | 14 | 7776 |
| MORT_2011-2012 | 9756 | 8 | 9756 |
| MORT_2013-2014 | 10175 | 8 | 10175 |

## Cruce DEMO con mortalidad
| ciclo | seqn_demo | seqn_mortalidad | en_ambos | pct_demo_con_registro_mortalidad |
|---|---|---|---|---|
| 2011-2012 | 9756 | 9756 | 9756 | 100.0 |
| 2013-2014 | 10175 | 10175 | 10175 | 100.0 |

## Embudo de inclusión
| paso | n | muertes | eventos | excluidos |
|---|---|---|---|---|
| Registros en DEMO (ambos ciclos) | 19931 |  |  | 0 |
| Entrevistados y examinados en el MEC (RIDSTATR = 2) | 19151 |  |  | 780 |
| Edad 50-79 (RIDAGEYR) | 4609 |  |  | 14542 |
| Con datos del acelerómetro (PAXSTS = 1) | 4078 |  |  | 531 |
| Con al menos 3 días válidos (uso_1368_con_desconocido) | 3740 |  |  | 338 |
| Elegibles para la vinculación de mortalidad (ELIGSTAT = 1) | 3731 | 455 | 447 | 9 |
| Con estado vital y meses de seguimiento desde el MEC | 3731 | 455 | 447 | 0 |
| Con covariables completas (EDUCACION, IMC, DIABETES, ICC, ENF_CORONARIA, INFARTO, ACV, CANCER, TABAQUISMO, SALUD_GENERAL, PROBLEMA_MOVILIDAD) | 3653 | 424 | 416 | 78 |

## Seguimiento y composición de la cohorte
| ciclo | n | muertes | seguimiento_mediana_meses | seguimiento_min_meses | seguimiento_max_meses | edad_media | pct_mujeres |
|---|---|---|---|---|---|---|---|
| 2011-2012 | 1802 | 250 | 94.0 | 1 | 111 | 62.6 | 51.8 |
| 2013-2014 | 1851 | 174 | 72.0 | 0 | 85 | 62.7 | 52.9 |
| Total | 3653 | 424 | 81.0 | 0 | 111 | 62.7 | 52.4 |

## Causa básica de muerte (UCOD_LEADING, código del NCHS)
| UCOD_LEADING | muertes |
|---|---|
| 2 | 128 |
| 10 | 98 |
| 1 | 88 |
| 7 | 27 |
| 3 | 26 |
| 5 | 24 |
| 9 | 14 |
| 8 | 9 |
| 4 | 8 |
| 6 | 2 |

## Faltantes en la cohorte (%)
| variable | pct_faltante |
|---|---|
| RIAGENDR | 0.0 |
| RIDAGEYR | 0.0 |
| RIDRETH3 | 0.0 |
| DMDEDUC2 | 0.0 |
| INDFMPIR | 7.72 |
| WTMEC2YR | 0.0 |
| SDMVPSU | 0.0 |
| SDMVSTRA | 0.0 |
| DMDEDUC2 (incluye 7 y 9) | 0.0 |
| PAXMTSD (días de la cohorte) | 0.0 |

## Sensibilidad de la cohorte a los criterios (10 combinaciones más cercanas a la referencia)
| regla_dia_valido | min_dias_validos | solo_dias_completos | n | muertes | eventos | dif_n_vs_referencia | dif_eventos_vs_referencia |
|---|---|---|---|---|---|---|---|
| uso_1368_con_desconocido | 3 | False | 3653 | 424 | 416 | 0 | 0 |
| uso_1368_con_desconocido | 3 | True | 3652 | 424 | 416 | -1 | 0 |
| vigilia_600 | 4 | True | 3684 | 397 | 391 | 31 | -25 |
| vigilia_600 | 4 | False | 3700 | 401 | 395 | 47 | -21 |
| vigilia_600 | 5 | False | 3589 | 376 | 370 | -64 | -46 |
| vigilia_600 | 5 | True | 3574 | 374 | 368 | -79 | -48 |
| uso_1368_con_desconocido | 2 | False | 3748 | 433 | 425 | 95 | 9 |
| uso_1368_con_desconocido | 2 | True | 3748 | 433 | 425 | 95 | 9 |
| uso_1368_con_desconocido | 4 | True | 3554 | 407 | 399 | -99 | -17 |
| uso_1368_con_desconocido | 4 | False | 3554 | 407 | 399 | -99 | -17 |

Tabla completa en `reports/sensibilidad.csv`.

Notas:
- Al combinar dos ciclos, el peso del MEC para cuatro años es WTMEC2YR / 2.
- RIDAGEYR está truncada en 80: el valor 80 agrupa a todos los de 80 años o más.
