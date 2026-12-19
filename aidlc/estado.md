# Estado del ciclo

Actualizado: 2026-12-19

| Campo | Valor |
|---|---|
| Fase actual | Operations: análisis principal completado; resultados en `docs/resultados.md` |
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
| U07 Escalera | ejecutada con datos reales | `reports/modelos/evaluacion.md` |
| U08 Evaluación | ejecutada: H1 no apoyada; ML no se conserva | `docs/resultados.md` |

## Cómo retomar

1. Leer `docs/resultados.md`: H1 no apoyada con τ AR(1) por minuto.
2. Siguiente paso propuesto: decidir con el grupo si se hace una versión 2 exploratoria (τ a escalas
   más largas o recuperación tras perturbaciones). Cualquier análisis nuevo es exploratorio o necesita
   un preregistro v2.
3. Revisar la rama `lider/u01-u03-reproduccion` y fusionarla en `main` por pull request.
