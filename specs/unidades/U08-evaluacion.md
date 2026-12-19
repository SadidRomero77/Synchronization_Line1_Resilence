# U08. Evaluación, controles negativos e interpretabilidad

| Campo | Valor |
|---|---|
| Estado | ejecutada con datos reales (2026-12-19) |
| Fase AI-DLC | Inception |
| Requisitos | REQ-EVA-001, REQ-EVA-002, REQ-EVA-003, REQ-EVA-004 |
| Depende de | U07 |
| Decisiones requeridas | DA-07, DA-09 (cerradas) |
| Aprobó | Claude como líder, por delegación de Sadid (ADR-0007), 2026-12-19 |

## Objetivo

Comparar los peldaños con las métricas preregistradas, aplicar la regla de la escalera, correr los
controles negativos y explicar los modelos que se conserven.

## Salidas

- `src/linea1/evaluation/` (métricas, comparación, controles, interpretabilidad).
- `reports/modelos/evaluacion.md` con todas las métricas, intervalos y la decisión de la regla de la
  escalera.

## Diseño

- Discriminación: C-index de Harrell (o el estimador que fije DA-08) y AUC dependiente del tiempo en
  los horizontes preregistrados.
- Calibración: comparación de riesgo predicho y observado en los horizontes preregistrados.
- Incertidumbre: intervalos por el esquema de DA-07.
- Regla de la escalera: un peldaño de aprendizaje automático se conserva solo si mejora a la base en
  las tres dimensiones.
- Controles negativos: definidos en DA-09 y copiados del preregistro.
- Interpretabilidad: valores SHAP para los modelos que se conserven.
- Resultado nulo o contrario se reporta igual que uno positivo.

## Bolts

### Bolt 1: métricas

- [ ] Pruebas con casos pequeños calculados a mano (C-index, AUC dependiente del tiempo)
- [ ] Implementación

### Bolt 2: comparación y controles negativos

- [ ] Prueba: la regla de la escalera rechaza un modelo que mejora C pero empeora calibración
- [ ] Implementación y reporte

### Bolt 3: interpretabilidad

- [ ] SHAP para los modelos conservados

## Criterios de aceptación

1. Métricas sintéticas iguales a las calculadas a mano.
2. Reporte con todas las métricas preregistradas, sin omitir las desfavorables.
