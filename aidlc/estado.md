# Estado del ciclo

Actualizado: 2026-12-18

| Campo | Valor |
|---|---|
| Fase actual | Operations para U01 y U02; Inception para U03 en adelante |
| Unidad activa | U01 y U02: validación con datos reales en el equipo del investigador |
| Siguiente unidad | U03, reproducción de M10 (primer hito) |
| Gate pendiente | G4 de U01 y U02; G2 de U03 (requiere DA-01 y DA-02) |
| Bloqueos | DA-01, DA-02 y DA-11 se tratan en la reunión del grupo del sábado 19 de diciembre de 2026 |

## Unidades

| Unidad | Estado | Siguiente paso |
|---|---|---|
| U01 Ingesta y cohorte | construida | El investigador corre `scripts/01` y `scripts/02` y compara con n = 3653 y 416 muertes |
| U02 Exploratorio | construida | El investigador corre `scripts/03` y revisa las figuras |
| U03 Reproducción de M10 | borrador | Cerrar DA-01 y DA-02 |
| U04 Preregistro | borrador | Depende de U03 |
| U05 Resiliencia τ | borrador | Cerrar DA-03 y DA-04 |
| U06 Edad biológica | borrador | Identificar archivos de laboratorio; cerrar DA-05 |
| U07 Escalera de modelos | borrador | Depende de U03-U06 y del preregistro |
| U08 Evaluación | borrador | Depende de U07 |

## Cómo retomar

1. Preguntar al investigador si ya corrió los scripts 01 a 03 con datos reales y qué cifras obtuvo.
2. Registrar el resultado en `aidlc/auditoria.md` y, si coincide, pasar U01 y U02 a `validada con datos
   reales`.
3. Si la reunión del grupo ya ocurrió, registrar las decisiones con la skill `registrar-decision`.
4. Proponer el bolt 1 de U03.
