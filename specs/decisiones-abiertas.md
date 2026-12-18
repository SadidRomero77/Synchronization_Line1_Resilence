# Decisiones abiertas

Decisiones que el repositorio todavía no tiene. Ningún agente las toma por su cuenta: se proponen
con la skill `registrar-decision` y se cierran con un ADR aprobado. Al cerrarse, se mueven a la
tabla final con el número de ADR.

| ID | Decisión | Unidad que la necesita | Opciones conocidas | Quién decide |
|---|---|---|---|---|
| DA-01 | Regla de día válido y mínimo de días que reproducen n = 3653 y 416 muertes | U01, U03 | `vigilia_600` o `uso_1368`; 1 a 7 días; días completos sí o no (tabla `reports/sensibilidad.csv`) | Investigador, con la tabla de sensibilidad |
| DA-02 | Publicación de referencia del C = 0,697 de M10 y su especificación (covariables, ventana de M10, resolución) | U03 | Por identificar | Investigador y grupo |
| DA-03 | Resolución de la serie para τ | U05 | Minuto (PAXMIN) u hora (PAXHR) | Grupo, antes del preregistro |
| DA-04 | Tratamiento de la serie antes del AR(1): días válidos, no uso, sueño, tendencia circadiana | U05 | Por definir en la spec de U05 | Grupo, antes del preregistro |
| DA-05 | Biomarcadores de KDM | U06 | Por definir | Responsable de la parte clínica |
| DA-06 | Uso del diseño muestral en los modelos (pesos, estratos, PSU) | U07 | Sin pesos, con pesos WTMEC2YR/2, análisis de sensibilidad | Responsable de la parte estadística |
| DA-07 | Esquema de validación: partición, validación cruzada repetida o bootstrap; semilla | U07, U08 | Por definir | Responsable de la parte estadística |
| DA-08 | Librerías de supervivencia (Cox, RSF, DeepSurv, métricas) | U07, U08 | Por evaluar en un bolt de exploración técnica | Investigador |
| DA-09 | Controles negativos del preregistro | U04 | Por definir | Grupo |
| DA-10 | Dónde se preregistra la hipótesis y fecha del primer hito | U04 | Pendiente de la reunión del grupo | Grupo |
| DA-11 | Responsables de la parte estadística y de la parte clínica y biológica | Todas | Pendiente de la reunión del grupo | Grupo |

## Cerradas

| ID | Decisión | ADR |
|---|---|---|
| — | Datos fuera del repositorio | ADR-0001 |
| — | Mortalidad pública versión 2019 | ADR-0002 |
| — | Repositorio público en GitHub | ADR-0003 |
| — | Hora de reloj derivada en PAXHR (provisional) | ADR-0004 |
