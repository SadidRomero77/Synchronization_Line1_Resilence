# ADR-0006. Publicación de referencia de M10 y su especificación

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-19 |
| Decide | Claude como líder del proyecto, por delegación de Sadid (ADR-0007) |
| Cierra | DA-02 |
| Unidades afectadas | U01, U03, U07, U08 |

## Fuente

Leroux A, Cui E, Smirnova E, Muschelli J, Schrack JA, Crainiceanu CM. NHANES 2011–2014: Objective
Physical Activity Is the Strongest Predictor of All-Cause Mortality. Med Sci Sports Exerc.
2024;56(10):1926-1934. doi:10.1249/MSS.0000000000003497. PMCID PMC11402588.

Es la única publicación encontrada con C = 0,697 para M10 en NHANES 2011-2014, n = 3653 y 416 muertes.
El ADR-0005 verifica que su cohorte se reproduce exactamente con los datos públicos.

## Especificación extraída

| Elemento | Referencia | Estado en el texto |
|---|---|---|
| Datos | MIMS por minuto (PAXMIN), días válidos | explícito |
| Faltantes de uso | MIMS en minutos de no uso imputados por FPCA en escala logarítmica | explícito |
| M10 | Promedio de MIMS en las 10 horas más activas; por día válido y luego promedio entre días | explícito; ventana consecutiva no se dice |
| Modelo | Cox univariado, un predictor por modelo | explícito |
| C | Concordancia con validación cruzada de 10 pliegues, ponderada por diseño (WTMEC2YR / 2) | explícito; detalle del pesado no se dice |
| Tiempo | Tiempo hasta la muerte; origen no explícito | se usa PERMTH_EXM (ADR-0005) |
| Otros C univariados | TMIMS 0,686; M10 log 0,684; edad 0,676; problema de movilidad 0,672; salud general 0,657 | explícito |
| Multivariado | Selección hacia adelante: M10 0,697 → + movilidad 0,738 → + edad 0,763 → + RA log 0,775 | explícito |

## Decisiones para lo que la referencia no fija

1. M10 se calcula como la ventana de 10 horas **consecutivas** (circular, 24 h) con mayor MIMS
   promedio, en cada día válido, y luego se promedia entre días. Es la definición estándar de M10 en
   el análisis no paramétrico de ritmos (Van Someren) y la de los paquetes del mismo grupo
   (`ActCR`, `arctools`).
2. Resolución principal: minuto (PAXMIN), como la referencia. La versión por hora (PAXHR) se calcula
   también como verificación de bajo costo.
3. Minutos de no uso dentro de días válidos (≤ 72 por día): en vez de FPCA se imputan con el promedio
   del mismo minuto del día en los demás días válidos de la persona. Afecta a menos del 5 % de los
   minutos; la diferencia se reporta como limitación.
4. Concordancia ponderada: Harrell con peso de par igual al peso del individuo con el evento (como
   `survival::concordance` con pesos de caso). Se reporta también la no ponderada.
5. Pliegues: 10, estratificados por evento, semilla en `config/config.yaml`; se repite 100 veces
   (como la referencia para sus rankings) y se reporta la media y el intervalo 2,5-97,5 %.

## Criterio de reproducción (primer hito, C3.6)

Se considera reproducido si el C de M10 con validación cruzada queda dentro de ± 0,01 de 0,697 y M10
es el predictor univariado con mayor C entre M10, TMIMS y edad.
