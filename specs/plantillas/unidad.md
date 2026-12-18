# UXX. Nombre de la unidad

| Campo | Valor |
|---|---|
| Estado | borrador / aprobada / en construcción / construida / validada con datos reales |
| Fase AI-DLC | Inception / Construction / Operations |
| Requisitos | REQ-... |
| Depende de | UXX |
| Decisiones requeridas | DA-... (deben estar cerradas para pasar a `aprobada`) |
| Aprobó | Nombre y fecha (se copia de `aidlc/auditoria.md`) |

## Objetivo

Qué produce la unidad y por qué es necesaria para la pregunta de investigación.

## Entradas

Archivos y columnas que consume, con su origen.

## Salidas

Archivos, columnas y reportes que produce, con su contrato (actualizar `specs/diseno.md`).

## Diseño

Algoritmo, fórmulas y supuestos. Cada supuesto que no venga de una fuente citada o de un ADR se
marca como decisión abierta.

## Bolts

### Bolt 1: nombre

- [ ] Prueba con datos sintéticos que fija el resultado esperado (calculado a mano)
- [ ] Implementación completa en `src/linea1/...`
- [ ] Script en `scripts/NN_...py` si la unidad tiene punto de entrada
- [ ] `pytest` pasa
- [ ] Spec y `specs/requisitos.md` actualizados

## Criterios de aceptación

Condiciones verificables, cada una ligada a una prueba o a un reporte.

## Riesgos y limitaciones
