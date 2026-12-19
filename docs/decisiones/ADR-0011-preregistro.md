# ADR-0011. Preregistro: escalera, criterio de decisión, controles y depósito

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-19 |
| Decide | Claude como líder del proyecto, por delegación de Sadid (ADR-0007) |
| Cierra | DA-06, DA-09, DA-10 |
| Unidades afectadas | U04, U07, U08 |

## Decisión

- El contenido completo está en `docs/preregistro.md` (versión 1.0): hipótesis, escalera M0-M5,
  criterio de decisión, controles negativos NC1 y NC2, sensibilidades S1-S6.
- **DA-06 (diseño muestral):** pesos WTMEC2YR / 2 en el ajuste y en la C, como la referencia; sin
  estratos ni PSU; sensibilidad sin pesos.
- **DA-09 (controles negativos):** τ permutado dentro del ciclo y variable de ruido.
- **DA-10 (depósito):** commit etiquetado `preregistro-v1` y publicado en el repositorio público de
  GitHub antes de correr `scripts/06_analisis_principal.py`. La fecha del commit y la etiqueta son la
  constancia. El código del análisis va en el mismo commit, así que no se puede adaptar después sin
  que quede en el historial.
- La aprobación del grupo (G5) queda delegada en Claude por ADR-0007. El grupo puede revisar el
  preregistro y pedir una versión 2 antes de interpretar resultados; cualquier cambio posterior a la
  ejecución se reporta como desviación.

## Abierto

DA-11 (responsables de las partes estadística y clínica) es una decisión de personas que corresponde
al grupo. No bloquea el análisis.
