# Decisiones abiertas

Decisiones que el repositorio todavía no tiene. Ningún agente las toma por su cuenta: se proponen
con la skill `registrar-decision` y se cierran con un ADR aprobado. Al cerrarse, se mueven a la
tabla final con el número de ADR.

| ID | Decisión | Unidad que la necesita | Opciones conocidas | Quién decide |
|---|---|---|---|---|
| DA-06 | Uso del diseño muestral en los modelos (pesos, estratos, PSU) | U07 | Sin pesos, con pesos WTMEC2YR/2, análisis de sensibilidad | Responsable de la parte estadística |
| DA-09 | Controles negativos del preregistro | U04 | Por definir | Grupo |
| DA-10 | Dónde se preregistra la hipótesis y fecha del primer hito | U04 | Pendiente de la reunión del grupo | Grupo |
| DA-11 | Responsables de la parte estadística y de la parte clínica y biológica | Todas | Pendiente de la reunión del grupo | Grupo |

## Cerradas

| ID | Decisión | ADR |
|---|---|---|
| — | Datos fuera del repositorio | ADR-0001 |
| — | Mortalidad pública versión 2019 | ADR-0002 |
| — | Repositorio público en GitHub | ADR-0003 |
| — | Hora de reloj derivada en PAXHR (validada con datos reales) | ADR-0004 |
| DA-01 | Cohorte con los criterios de la referencia (50-79, uso ≥ 1368 con desconocido, ≥ 3 días, covariables completas, accidentes censurados) | ADR-0005 |
| DA-02 | Referencia: Leroux et al., MSSE 2024; especificación de M10 y del C | ADR-0006 |
| — | Delegación de decisiones y commits en Claude como líder | ADR-0007 |
| DA-05 | PhenoAge sin PCR (Levine 2018, ln PCR fijo) y KDM con 7 biomarcadores, entrenado en el pliegue | ADR-0009 |
| DA-03, DA-04 | τ por minuto sobre log(1 + MIMS) sin ritmo propio, 08:00-20:00 | ADR-0010 |
| DA-07, DA-08 | Validación cruzada 10 × 100, C promedio por pliegue ponderada; lifelines y scikit-survival | ADR-0008 |
