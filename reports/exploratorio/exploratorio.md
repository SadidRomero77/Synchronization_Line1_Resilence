# Análisis exploratorio: NHANES 2011-2014 y mortalidad vinculada (2019)

Cohorte del paso 1: n = 3653, muertes = 424. Criterios: edad 50-79, regla `uso_1368_con_desconocido`, mínimo 3 días válidos, solo días completos = False.

Análisis descriptivo sin pesos muestrales ni ajuste por covariables. Diccionario de variables en `docs/diccionario_variables.md`.

## 1. Columnas de cada archivo frente al diccionario
| archivo | ciclo | columnas | documentadas_presentes | documentadas_que_faltan | no_documentadas | ejemplos_no_documentadas |
|---|---|---|---|---|---|---|
| DEMO | 2011-2012 | 48 | 13 |  | 35 | SDDSRVYR, RIDAGEMN, RIDEXAGY, RIDEXAGM, DMQMILIZ, DMQADFC, DMDBORN4, DMDCITZN, DMDYRSUS, DMDEDUC3, DMDMARTL, RIDEXPRG, SIALANG, SIAPROXY, SIAINTRP |
| DEMO | 2013-2014 | 48 | 13 |  | 35 | SDDSRVYR, RIDAGEMN, RIDEXAGY, RIDEXAGM, DMQMILIZ, DMQADFC, DMDBORN4, DMDCITZN, DMDYRSUS, DMDEDUC3, DMDMARTL, RIDEXPRG, SIALANG, SIAPROXY, SIAINTRP |
| PAXHD | 2011-2012 | 9 | 9 |  | 0 |  |
| PAXHD | 2013-2014 | 9 | 9 |  | 0 |  |
| PAXDAY | 2011-2012 | 15 | 15 |  | 0 |  |
| PAXDAY | 2013-2014 | 15 | 15 |  | 0 |  |
| PAXHR | 2011-2012 | 14 | 14 |  | 0 |  |
| PAXHR | 2013-2014 | 14 | 14 |  | 0 |  |
| MORT | 2011-2012 | 8 | 8 |  | 0 |  |
| MORT | 2013-2014 | 8 | 8 |  | 0 |  |

## 2. Valores fuera del dominio documentado
Ninguna variable documentada tiene valores fuera de su dominio.

Códigos no documentados en variables categóricas:

Ninguno.

Perfil completo de cada variable en `perfil_variables.csv` y frecuencias en `frecuencias.csv`.

## 3. Uso del acelerómetro según el día de registro (rango de edad de la cohorte, con PAM)
| dia_de_registro | personas | minutos_con_datos | vigilia | sueno | no_uso | desconocido | pct_dias_validos | pct_dias_con_banderas |
|---|---|---|---|---|---|---|---|---|
| 1 | 4078 | 515.0 | 374.3 | 106.2 | 10.8 | 23.2 | 0.0 | 3.2 |
| 2 | 4072 | 1438.5 | 861.8 | 461.4 | 54.9 | 59.0 | 89.5 | 8.0 |
| 3 | 4060 | 1438.0 | 868.6 | 448.4 | 59.2 | 59.6 | 89.7 | 7.8 |
| 4 | 4049 | 1437.7 | 861.2 | 448.3 | 65.7 | 59.7 | 89.2 | 8.5 |
| 5 | 4034 | 1436.2 | 853.0 | 447.5 | 73.2 | 59.3 | 88.2 | 7.8 |
| 6 | 4014 | 1437.6 | 852.0 | 445.9 | 76.8 | 59.2 | 87.9 | 8.2 |
| 7 | 3995 | 1435.1 | 831.7 | 452.8 | 87.1 | 59.5 | 86.5 | 8.3 |
| 8 | 3964 | 1435.4 | 773.7 | 461.0 | 139.1 | 57.2 | 78.2 | 8.4 |
| 9 | 3933 | 932.7 | 139.1 | 360.7 | 405.5 | 24.8 | 0.0 | 3.4 |

## 4. Cohorte por estado vital
| variable | categoria | Vivo | Fallecido | Total |
|---|---|---|---|---|
| n |  | 3229 | 424 | 3653 |
| Ciclo | 2011-2012 | 1552 (48.1 %) | 250 (59.0 %) | 1802 (49.3 %) |
| Ciclo | 2013-2014 | 1677 (51.9 %) | 174 (41.0 %) | 1851 (50.7 %) |
| Ciclo | Faltante | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| Edad (años) | media (DE); mediana [RIC] | 62.0 (7.8); 62.0 [55.0-68.0] | 67.6 (8.1); 69.0 [61.0-75.0] | 62.7 (8.0); 62.0 [56.0-69.0] |
| Sexo | Hombre | 1501 (46.5 %) | 238 (56.1 %) | 1739 (47.6 %) |
| Sexo | Mujer | 1728 (53.5 %) | 186 (43.9 %) | 1914 (52.4 %) |
| Sexo | Faltante | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| Raza y origen | Mexicano-americano | 350 (10.8 %) | 33 (7.8 %) | 383 (10.5 %) |
| Raza y origen | Otro hispano | 355 (11.0 %) | 29 (6.8 %) | 384 (10.5 %) |
| Raza y origen | Blanco no hispano | 1273 (39.4 %) | 199 (46.9 %) | 1472 (40.3 %) |
| Raza y origen | Negro no hispano | 844 (26.1 %) | 128 (30.2 %) | 972 (26.6 %) |
| Raza y origen | Asiático no hispano | 352 (10.9 %) | 27 (6.4 %) | 379 (10.4 %) |
| Raza y origen | Otra raza o multirracial | 55 (1.7 %) | 8 (1.9 %) | 63 (1.7 %) |
| Raza y origen | Faltante | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| Nivel educativo | Menos de 9.º grado | 372 (11.5 %) | 66 (15.6 %) | 438 (12.0 %) |
| Nivel educativo | 9.º a 11.º grado (incluye 12.º sin diploma) | 434 (13.4 %) | 83 (19.6 %) | 517 (14.2 %) |
| Nivel educativo | Bachiller o equivalente (GED) | 729 (22.6 %) | 99 (23.3 %) | 828 (22.7 %) |
| Nivel educativo | Universidad incompleta o título asociado | 930 (28.8 %) | 113 (26.7 %) | 1043 (28.6 %) |
| Nivel educativo | Universitario o superior | 764 (23.7 %) | 63 (14.9 %) | 827 (22.6 %) |
| Nivel educativo | Se negó a responder | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| Nivel educativo | No sabe | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| Nivel educativo | Faltante | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) |
| Razón ingreso/pobreza | media (DE); mediana [RIC] | 2.62 (1.66); 2.26 [1.13-4.34] | 2.03 (1.44); 1.46 [0.97-2.84] | 2.55 (1.64); 2.15 [1.10-4.19] |
| Días válidos | media (DE); mediana [RIC] | 6.5 (1.0); 7.0 [6.0-7.0] | 6.4 (1.0); 7.0 [6.0-7.0] | 6.5 (1.0); 7.0 [6.0-7.0] |
| MIMS diario medio | media (DE); mediana [RIC] | 12968 (3622); 12757 [10434-15232] | 10317 (3641); 10030 [7709-12368] | 12661 (3722); 12454 [10122-14981] |
| Coeficiente de variación del MIMS diario | media (DE); mediana [RIC] | 0.165 (0.092); 0.147 [0.108-0.200] | 0.161 (0.082); 0.142 [0.107-0.198] | 0.165 (0.091); 0.146 [0.107-0.200] |
| Minutos de vigilia por día | media (DE); mediana [RIC] | 900 (105); 914 [844-970] | 841 (138); 856 [771-932] | 894 (111); 907 [836-967] |
| Minutos de sueño por día | media (DE); mediana [RIC] | 477 (99); 467 [413-528] | 528 (130); 505 [448-600] | 483 (104); 471 [415-536] |
| Minutos de no uso por día | media (DE); mediana [RIC] | 1 (3); 0 [0-0] | 1 (3); 0 [0-0] | 1 (3); 0 [0-0] |
| Seguimiento desde el MEC (meses) | media (DE); mediana [RIC] | 83.7 (13.5); 83.0 [72.0-95.0] | 50.6 (25.2); 53.0 [31.0-70.0] | 79.8 (18.6); 81.0 [69.0-94.0] |

## 5. Horas disponibles por persona (insumo para τ con AR(1))
| medida | count | mean | std | min | 5% | 25% | 50% | 75% | max |
|---|---|---|---|---|---|---|---|---|---|
| horas_registradas | 3653.0 | 191.5 | 10.0 | 80.0 | 193.0 | 193.0 | 193.0 | 193.0 | 194.0 |
| horas_completas | 3653.0 | 188.7 | 10.5 | 78.0 | 187.0 | 190.0 | 191.0 | 191.0 | 192.0 |
| horas_en_dias_validos | 3653.0 | 155.8 | 23.1 | 72.0 | 96.0 | 144.0 | 168.0 | 168.0 | 168.0 |
| racha_max_horas_completas | 3653.0 | 163.8 | 38.0 | 32.0 | 88.0 | 137.0 | 191.0 | 191.0 | 192.0 |

`racha_max_horas_completas` es la secuencia más larga de horas consecutivas con 60 minutos válidos.

## 6. Mortalidad

Causa básica de muerte (UCOD_LEADING):

| codigo | causa | muertes | pct |
|---|---|---|---|
| 2 | Neoplasias malignas | 128 | 30.2 |
| 10 | Todas las demás causas | 98 | 23.1 |
| 1 | Enfermedades del corazón | 88 | 20.8 |
| 7 | Diabetes mellitus | 27 | 6.4 |
| 3 | Enfermedades crónicas de vías respiratorias inferiores | 26 | 6.1 |
| 5 | Enfermedades cerebrovasculares | 24 | 5.7 |
| 9 | Nefritis, síndrome nefrótico y nefrosis | 14 | 3.3 |
| 8 | Influenza y neumonía | 9 | 2.1 |
| 4 | Accidentes (lesiones no intencionales) | 8 | 1.9 |
| 6 | Enfermedad de Alzheimer | 2 | 0.5 |

Tasas crudas:

| agrupacion | grupo | n | muertes | pct_muertes | personas_año | tasa_por_1000_pa |
|---|---|---|---|---|---|---|
| Tercil de MIMS diario | T1 (menor) | 1218 | 251 | 20.6 | 7743.8 | 32.41 |
| Tercil de MIMS diario | T2 | 1217 | 110 | 9.0 | 8198.9 | 13.42 |
| Tercil de MIMS diario | T3 (mayor) | 1218 | 63 | 5.2 | 8354.7 | 7.54 |
| Grupo de edad | 50-59 | 1374 | 88 | 6.4 | 9360.9 | 9.4 |
| Grupo de edad | 60-69 | 1433 | 131 | 9.1 | 9619.6 | 13.62 |
| Grupo de edad | 70-80 | 846 | 205 | 24.2 | 5316.9 | 38.56 |
| Sexo | Hombre | 1739 | 238 | 13.7 | 11459.8 | 20.77 |
| Sexo | Mujer | 1914 | 186 | 9.7 | 12837.7 | 14.49 |
| Ciclo | 2011-2012 | 1802 | 250 | 13.9 | 13592.8 | 18.39 |
| Ciclo | 2013-2014 | 1851 | 174 | 9.4 | 10704.6 | 16.25 |

## Figuras

### Días válidos por persona antes de aplicar el mínimo de días

![Días válidos por persona antes de aplicar el mínimo de días](figuras/01_dias_validos.png)

### Vigilia, sueño y no uso por día de registro (el primero y el último son parciales)

![Vigilia, sueño y no uso por día de registro (el primero y el último son parciales)](figuras/02_uso_por_dia.png)

### Distribución del MIMS diario medio en vivos y fallecidos

![Distribución del MIMS diario medio en vivos y fallecidos](figuras/03_mims_por_estado.png)

### Perfil de actividad a lo largo del día en vivos y fallecidos

![Perfil de actividad a lo largo del día en vivos y fallecidos](figuras/04_perfil_horario.png)

### Kaplan-Meier crudo por tercil de MIMS diario

![Kaplan-Meier crudo por tercil de MIMS diario](figuras/05_km_tercil_mims.png)

### Kaplan-Meier crudo por grupo de edad

![Kaplan-Meier crudo por grupo de edad](figuras/06_km_grupo_edad.png)

### Tiempo de seguimiento: hasta la muerte o hasta el cierre

![Tiempo de seguimiento: hasta la muerte o hasta el cierre](figuras/07_seguimiento.png)

### Actividad diaria según el día de la semana

![Actividad diaria según el día de la semana](figuras/08_mims_semana.png)

Notas:
- El MIMS por hora se normaliza a 60 minutos válidos (PAXMTSH / PAXVMH × 60) y se usan horas con al menos 30.
- La hora de reloj de PAXHR se deriva de PAXMSTD y de la diferencia de muestras con el inicio del día.
- Las tasas y curvas son crudas; no sustituyen los modelos de Cox de la escalera M0-M5.
