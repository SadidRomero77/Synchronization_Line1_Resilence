---
name: analisis-supervivencia
description: Guía metodológica para M10, τ por AR(1), modelos de supervivencia (Cox, bosque aleatorio de supervivencia, DeepSurv) y su evaluación (C-index, AUC dependiente del tiempo, calibración, SHAP) dentro de las reglas de la constitución de la Línea 1.
when_to_use: Al especificar o implementar U03, U05, U07 u U08, al revisar un análisis de supervivencia o cuando haya que elegir entre opciones metodológicas.
allowed-tools: Read Grep Glob
---

# Análisis de supervivencia en la Línea 1

Antes de aplicar cualquier punto de esta guía, revisa `specs/constitucion.md`,
`specs/decisiones-abiertas.md` y, si existe, `docs/preregistro.md`. Lo que esté decidido ahí manda
sobre esta guía. Lo que esta guía presenta como opciones no está decidido.

## Desenlace

- Tiempo: PERMTH_EXM en meses. Evento: MORTSTAT = 1. Solo ELIGSTAT = 1.
- Censura administrativa al cierre del seguimiento público (31 de diciembre de 2019, ADR-0002).
- Con 416 eventos, limita el número de parámetros por modelo y justifícalo en la spec.

## Características

### M10 (U03)
Promedio de actividad de las 10 horas consecutivas más activas del perfil de 24 horas. La
especificación exacta (resolución, perfil por persona o por día, días incluidos) sale de la
publicación de referencia (DA-02). No la fijes sin ese ADR.

### τ por AR(1) (U05)
- Modelo: x_t − μ = φ (x_{t−1} − μ) + ε_t. Estimador habitual de φ: autocorrelación de rezago 1 o
  mínimos cuadrados sobre la serie centrada.
- τ = −Δt / ln φ, definido solo si 0 < φ < 1. Para φ ≤ 0, φ ≥ 1, series constantes o demasiado cortas,
  τ no es estimable: guarda el motivo en `TAU_MOTIVO_NO_ESTIMABLE`, nunca imputes en silencio.
- La serie de actividad tiene un ciclo de 24 horas fuerte. Sin quitarlo, φ mide en parte el ritmo
  circadiano y no la recuperación. Cómo quitarlo es DA-04.
- Los huecos (no uso, días no válidos) rompen la contigüidad de la serie; los pares (x_{t−1}, x_t) que
  cruzan un hueco no entran al estimador.
- Valida siempre el estimador con AR(1) simulados de φ conocido antes de usar datos reales.

### PhenoAge sin PCR y KDM (U06)
Coeficientes copiados de la fuente citada en el ADR correspondiente. Verifica unidades de cada
biomarcador contra la documentación del CDC.

## Modelos (U07)

| Familia | Uso en la escalera | Cuidado |
|---|---|---|
| Cox de riesgos proporcionales | Base | Verificar proporcionalidad (residuos de Schoenfeld) y forma funcional de las continuas |
| Bosque aleatorio de supervivencia | ML | Hiperparámetros por validación interna; semilla fija |
| DeepSurv | ML | Riesgo de sobreajuste con 416 eventos; detención temprana con partición interna |

La asignación de covariables a cada peldaño M0-M5 se fija con el grupo (U07, bolt 1). Las librerías
son DA-08.

## Evaluación (U08)

- C-index: discriminación global. Con censura alta, considera también el estimador de Uno ponderado
  por la probabilidad inversa de censura. Cuál se reporta como principal se fija en el preregistro.
- AUC dependiente del tiempo en horizontes fijados antes de ver resultados.
- Calibración: riesgo predicho frente a observado (Kaplan-Meier por grupos de riesgo) en los mismos
  horizontes.
- Intervalos por el esquema de DA-07.
- Regla de la escalera: un modelo de ML se conserva solo si mejora a la base en las tres
  dimensiones.
- SHAP solo para los modelos conservados; describe asociaciones del modelo, no causalidad.

## Fugas de información que hay que evitar

- Escalado, imputación o selección de variables ajustados con todos los datos antes de partir.
- Elegir hiperparámetros, preprocesamiento de τ o horizontes mirando el C-index del resultado
  principal.
- Usar información posterior al examen como covariable.
- Reportar el C aparente (sobre los datos de ajuste) como si fuera validado.

## Resultado nulo o contrario

Se reporta con el mismo detalle que un resultado positivo. No se agregan análisis no preregistrados
para "rescatar" la hipótesis; si se hacen, se rotulan como exploratorios.
