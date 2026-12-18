# Intención (Inception)

Estado: aprobada (propuesta defendida y aprobada por el grupo Synchronisation, diciembre de 2026).

## Problema

La actividad física medida con acelerómetro predice mortalidad. La métrica de nivel M10 (actividad
promedio de las 10 horas más activas) alcanza C = 0,697 en la referencia. La pregunta es si una
métrica de dinámica, la resiliencia, añade información que el nivel no contiene.

## Pregunta

¿La resiliencia fisiológica, medida como el tiempo de recuperación τ de la actividad registrada con
acelerómetro, predice mortalidad por encima de M10 y de PhenoAge?

## Definiciones operativas

- **τ**: tiempo característico de un proceso AR(1) ajustado a la serie de actividad de cada persona.
  Con coeficiente φ (0 < φ < 1) y paso de muestreo Δt, τ = −Δt / ln φ. La resolución de la serie
  (minuto u hora) está abierta: ver `specs/decisiones-abiertas.md`.
- **M10**: actividad promedio del periodo de 10 horas consecutivas más activo. La especificación
  exacta se toma de la publicación de referencia del C = 0,697 (por identificar).
- **PhenoAge sin PCR**: edad fenotípica calculada sin proteína C reactiva, que NHANES no publica en
  2011-2014. Se declara como limitación.
- **KDM**: edad biológica de Klemera-Doubal. Biomarcadores por definir.

## Alcance

- NHANES 2011-2012 y 2013-2014, adultos de 50 a 80 años con acelerómetro válido y vinculación de
  mortalidad. Cohorte de referencia: n = 3653, muertes = 416.
- Desenlace: mortalidad por todas las causas (MORTSTAT), tiempo desde el examen MEC (PERMTH_EXM).
- Escalera de modelos M0 a M5: modelos base estadísticos y físicos (Cox, AR(1), PhenoAge sin PCR, KDM)
  y modelos de ML (Random Survival Forest, DeepSurv) con SHAP.

## Fuera de alcance

- Datos de laboratorio propios, datos restringidos del NCHS (vinculación 2022) o cualquier fuente con
  costo.
- Inferencia causal. El estudio es predictivo.

## Riesgos declarados en la propuesta

- NHANES no trae PCR en estos ciclos.
- El resultado puede salir en dirección contraria a la hipótesis.
- Mitigación: hipótesis preregistrada y controles negativos.

## Criterio de éxito

1. Pipeline que reproduce la cohorte y el C ≈ 0,70 de M10.
2. Comparación preregistrada de τ frente a M10 y PhenoAge sin PCR, con C-index, AUC dependiente del
   tiempo y calibración, reportada sea cual sea el resultado.
