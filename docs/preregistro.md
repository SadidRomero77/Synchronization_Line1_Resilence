# Preregistro. Línea 1: resiliencia τ y mortalidad en NHANES 2011-2014

| Campo | Valor |
|---|---|
| Versión | 1.0 |
| Fecha | 2026-12-19 |
| Autor | Claude como líder del proyecto, por delegación de Sadid (ADR-0007) |
| Depósito | Commit con etiqueta `preregistro-v1` en `SadidRomero77/Synchronization_Line1_Resilence` (público), publicado antes de ejecutar `scripts/06_analisis_principal.py`. Cierra DA-10. |
| Estado del conocimiento al registrar | Cohorte reproducida (ADR-0005); C de M10 reproducido con PAXHR (U03); distribuciones de τ, PhenoAge y KDM revisadas **sin desenlace** (`reports/caracteristicas/caracteristicas.md`). τ estimable en 3653 de 3653; 3354 casos completos para el análisis principal. Ningún análisis ha relacionado τ con la mortalidad. |

## 1. Hipótesis

**H1 (principal).** La resiliencia, medida como el tiempo de recuperación τ de un AR(1) ajustado a la
actividad diurna minuto a minuto, añade capacidad predictiva de mortalidad por todas las causas (sin
accidentes) sobre M10 y la edad biológica (PhenoAge sin PCR y KDM), con edad, sexo y ciclo.

Dirección esperada: τ mayor (recuperación más lenta, «enlentecimiento crítico») se asocia con mayor
riesgo: HR por desviación estándar de log τ > 1.

**H2 (secundaria).** τ añade capacidad predictiva sobre M10 con edad, sexo y ciclo (M1 + τ frente a M1).

**H3 (descriptiva).** C univariado de τ frente al de M10.

## 2. Datos y cohorte

- NHANES 2011-2012 y 2013-2014; mortalidad pública vinculada 2019 (ADR-0002).
- Cohorte de la referencia (ADR-0005): 50-79 años, día válido con vigilia + sueño + desconocido ≥ 1368
  minutos, ≥ 3 días válidos, covariables completas; n = 3653, 416 eventos. Evento = muerte no accidental
  (UCOD_LEADING ≠ 4); tiempo = PERMTH_EXM.
- Análisis principal en casos completos de M10 por minuto, τ estimable, PhenoAge sin PCR y los 7
  biomarcadores de KDM. El flujo de exclusiones se reporta.

## 3. Variables

| Variable | Definición | Fuente |
|---|---|---|
| τ | AR(1) por minuto sobre log(1 + MIMS) sin el ritmo circadiano propio (media móvil de 61 min), 08:00-20:00, sin minutos imputados; τ = −1 / ln φ; ≥ 1000 pares. Entra como **log τ** | ADR-0010 |
| M10 | Media de MIMS por minuto en las 10 horas consecutivas más activas de cada día válido, promediada entre días; PAXMIN con no uso imputado por la media del mismo minuto en otros días | ADR-0006 |
| PhenoAge sin PCR | Levine 2018 con ln PCR = 0 | ADR-0009 |
| KDM | Klemera-Doubal con albúmina, fosfatasa alcalina, BUN, creatinina, HbA1c, PAS y colesterol total; entrenado en cada partición de entrenamiento | ADR-0009 |
| Edad, sexo, ciclo | RIDAGEYR, RIAGENDR, ciclo G/H (el ciclo corrige el cambio de analizador de hemograma) | ADR-0009 |

## 4. Modelos (escalera)

| Peldaño | Familia | Predictores |
|---|---|---|
| M0 | Cox | edad, sexo, ciclo |
| M1 | Cox | M0 + M10 |
| M2 | Cox | M1 + PhenoAge sin PCR + KDM (**base de H1**) |
| M3 | Cox | M2 + log τ (**H1: M3 frente a M2**) |
| M4 | Bosque aleatorio de supervivencia (300 árboles, hoja mínima 15, `sqrt`) | variables de M3 |
| M5 | DeepSurv (2 × 32, abandono 0,2, decaimiento 1e-3, Adam 1e-3, parada temprana con 20 % interno) | variables de M3 |
| M1T | Cox | M1 + log τ (H2) |
| TAU_SOLO, M10_SOLO | Cox univariado | H3 |

Hiperparámetros fijados aquí, sin búsqueda. Variables numéricas estandarizadas y categorías
codificadas con la partición de entrenamiento. Código: `src/linea1/models/escalera.py`, `cox.py`, `ml.py`.

**Diseño muestral (cierra DA-06):** pesos WTMEC2YR / 2 en el ajuste y en la C, como la referencia; sin
estratos ni PSU. Sensibilidad sin pesos (S1).

## 5. Validación (ADR-0008)

10 pliegues estratificados por evento, semilla 20261219 + r para la repetición r. Cox: 100
repeticiones. RSF y DeepSurv: 10 repeticiones (las mismas 10 primeras particiones), por costo.

## 6. Métricas

- C de Harrell ponderada por pliegue, promediada entre pliegues (como la referencia).
- AUC dependiente del tiempo (IPCW) a 36 y 60 meses.
- Calibración a 60 meses: error por deciles (ECE; menor es mejor). Brier IPCW a 60 meses.
- AUC, ECE y Brier sin pesos de diseño.

## 7. Criterio de decisión

**H1 se considera apoyada si se cumplen las tres:**

1. IC 95 % bootstrap de ΔC(M3 − M2) con límite inferior > 0 (200 remuestreos de participantes; cada
   persona remuestreada en un solo pliegue; una partición de 10 pliegues por remuestreo).
2. ΔAUC a 60 meses (M3 − M2, media de 100 repeticiones) ≥ 0.
3. ΔECE a 60 meses (M3 − M2) ≤ 0,01 (τ no empeora la calibración en más de un punto).

Se reportan además ΔC entre repeticiones, el HR de log τ por desviación estándar en M3 ajustado en toda
la muestra (errores robustos) y su dirección. Si el HR es < 1 con IC que excluye 1, se reporta como
resultado en dirección contraria.

**Regla de la escalera:** M4 o M5 se conservan solo si superan a M3 en C, AUC a 60 meses y ECE a 60
meses (medias en las mismas 10 particiones). Si se conserva alguno, se calculan valores SHAP.

## 8. Controles negativos (cierra DA-09)

- **NC1, τ permutado:** 200 permutaciones de log τ entre participantes dentro de cada ciclo; ΔC(M3 − M2)
  en la partición de la repetición 0. p de permutación = (1 + #{nulo ≥ observado}) / 201. Esperado:
  ΔC nulo centrado en ≤ 0.
- **NC2, ruido:** M2 + una variable N(0, 1) independiente; ΔC esperado ≤ 0. Si fuera > 0 de forma
  sistemática, la validación cruzada tendría optimismo y H1 no se interpretaría.

## 9. Sensibilidades (ΔC de M3 − M2, 10 repeticiones)

S1 sin pesos de diseño; S2 accidentes como evento; S3 landmark de 24 meses (se excluyen eventos y
censuras antes de 24 meses y el tiempo empieza ahí); S4 τ con ventana 06:00-22:00; S5 M10 en
log(1 + MIMS); S6 M2 y M3 con las covariables clínicas de la referencia (movilidad, salud general,
tabaquismo, diabetes, alcohol, educación, IMC).

## 10. Qué se reporta

Todo lo anterior, cualquiera sea el resultado, en `reports/modelos/evaluacion.md`. Un resultado nulo o
contrario es un resultado válido (C3.2). Cualquier desviación de este preregistro se declara en una
sección «Desviaciones» del reporte con su motivo.

## 11. Limitaciones conocidas

PhenoAge sin PCR; KDM entrenado en la propia cohorte; exclusión de 80 años o más; seguimiento hasta
2019; no uso imputado con la media por minuto en vez de FPCA; AUC y calibración sin pesos; cambio de
analizador de hemograma entre ciclos.
