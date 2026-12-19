# U04. Preregistro de la hipótesis

| Campo | Valor |
|---|---|
| Estado | aprobada (preregistro v1, ADR-0011) |
| Fase AI-DLC | Inception |
| Requisitos | REQ-EVA-002, REQ-EVA-004 |
| Depende de | U03 |
| Decisiones requeridas | cerradas (ADR-0008 a ADR-0011); DA-11 no bloquea |
| Aprobó | Claude como líder, por delegación de Sadid (ADR-0007), 2026-12-19 |

## Objetivo

Fijar la hipótesis, el análisis y el criterio de decisión antes de calcular la asociación de τ con
mortalidad. Es la mitigación declarada en la propuesta frente al riesgo de un resultado contrario.

## Salidas

- `docs/preregistro.md` con la versión que se deposite.
- Registro en `aidlc/auditoria.md` de la aprobación y del lugar donde se depositó (DA-10).

## Contenido mínimo del preregistro

1. Hipótesis principal y dirección esperada.
2. Cohorte y criterios (ADR de DA-01).
3. Definición de τ (DA-03, DA-04), de M10 (ADR de DA-02) y de PhenoAge sin PCR.
4. Modelos comparados, covariables y tratamiento del diseño muestral (DA-06).
5. Esquema de validación y semillas (DA-07).
6. Métricas y criterio de decisión: C-index, AUC dependiente del tiempo, calibración y regla de la
   escalera.
7. Controles negativos (DA-09).
8. Análisis de sensibilidad previstos.
9. Qué se reporta si el resultado es nulo o contrario.

## Bolts

### Bolt 1: borrador del preregistro

- [ ] Redactar `docs/preregistro.md` con las decisiones cerradas y marcar las abiertas
- [ ] Revisión del subagente `revisor-metodologico`

### Bolt 2: aprobación y depósito (Operations, grupo)

- [ ] Aprobación del grupo
- [ ] Depósito y registro en la auditoría

## Criterios de aceptación

1. Ninguna sección del preregistro depende de una decisión abierta.
2. Aprobación registrada antes de cualquier cálculo de la asociación de τ con mortalidad.

## Riesgos y limitaciones

- Calcular τ como característica (U05) está permitido antes del preregistro; relacionarlo con el
  desenlace no.
