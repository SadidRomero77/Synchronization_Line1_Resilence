# Estado del ciclo

Actualizado: 2026-12-19

| Campo | Valor |
|---|---|
| Fase actual | Operations: análisis principal preregistrado |
| Gobierno | Claude actúa como líder por delegación de Sadid (ADR-0007) |
| Rama de trabajo | `lider/u01-u03-reproduccion` |
| Bloqueos | Ninguno. DA-11 (responsables) queda para el grupo y no bloquea |

## Unidades

| Unidad | Estado | Evidencia |
|---|---|---|
| U01 Ingesta y cohorte | validada con datos reales | n = 3653, 416 eventos exactos (ADR-0005) |
| U02 Exploratorio | validada con datos reales | `reports/exploratorio/exploratorio.md` |
| U03 Reproducción de M10 | validada (PAXMIN y PAXHR: C = 0,696 frente a 0,697) | `reports/modelos/reproduccion_m10.md` |
| U04 Preregistro | ver `docs/preregistro.md` y la etiqueta `preregistro-v1` | ADR-0011 |
| U05 Resiliencia τ | construida | ADR-0010, `reports/caracteristicas/caracteristicas.md` |
| U06 Edad biológica | construida | ADR-0009 |
| U07 Escalera | construida | `src/linea1/models/escalera.py` |
| U08 Evaluación | construida | `reports/modelos/evaluacion.md` cuando se ejecute el script 06 |

## Cómo retomar

1. Leer `docs/preregistro.md` y `reports/modelos/evaluacion.md`.
2. Si el script 06 no se ha corrido, correrlo solo después de verificar que la etiqueta
   `preregistro-v1` existe en GitHub.
3. Cualquier cambio de análisis posterior al preregistro se documenta como desviación.
