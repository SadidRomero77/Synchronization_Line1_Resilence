# U07. Escalera de modelos M0-M5

| Campo | Valor |
|---|---|
| Estado | ejecutada con datos reales (2026-12-19) |
| Fase AI-DLC | Inception |
| Requisitos | REQ-MOD-001, REQ-MOD-002 |
| Depende de | U03, U04 (aprobada), U05, U06 |
| Decisiones requeridas | DA-06, DA-07, DA-08 (cerradas) |
| Aprobó | Claude como líder, por delegación de Sadid (ADR-0007), 2026-12-19 |

## Objetivo

Ajustar la escalera de modelos de la propuesta con una interfaz común, desde modelos estadísticos y
físicos de base hasta modelos de aprendizaje automático.

## Entradas

`data/processed/caracteristicas.parquet` y el desenlace de mortalidad de `cohorte_paso1.parquet`.

## Salidas

- `src/linea1/models/` con un módulo por familia (Cox, bosque aleatorio de supervivencia, DeepSurv).
- Predicciones fuera de muestra por modelo y partición en `data/processed/predicciones/`.

## Diseño

La propuesta fija las familias: base estadística y física (Cox, AR(1), PhenoAge sin PCR, KDM) y
aprendizaje automático (bosque aleatorio de supervivencia, DeepSurv). La asignación exacta de cada
peldaño M0 a M5 (qué covariables entran en cada uno) no está escrita en la propuesta: el bolt 1 la
fija con el grupo y la copia en el preregistro. Hasta entonces, esta tabla es la estructura a
completar, no una decisión:

| Peldaño | Contenido | Estado |
|---|---|---|
| M0 | por confirmar | pendiente |
| M1 | por confirmar | pendiente |
| M2 | por confirmar | pendiente |
| M3 | por confirmar | pendiente |
| M4 | por confirmar | pendiente |
| M5 | por confirmar | pendiente |

Interfaz común (ver `specs/diseno.md`): `ajustar(X, tiempo, evento)`, `predecir_riesgo(X)`,
`predecir_supervivencia(X, tiempos)`.

Reglas fijas de la constitución:

- Todo preprocesamiento (escalado, imputación) se ajusta dentro de cada partición de entrenamiento.
- Los hiperparámetros se eligen con validación interna, nunca mirando el resultado principal.
- Los modelos de aprendizaje automático solo se conservan si superan a la base en C-index, AUC
  dependiente del tiempo y calibración (U08).

## Bolts

### Bolt 1: especificación

- [ ] Tabla M0-M5 confirmada por el grupo y copiada en el preregistro
- [ ] Cerrar DA-06, DA-07 y DA-08

### Bolt 2: interfaz y Cox

- [ ] Prueba: Cox sobre datos simulados con riesgo proporcional conocido recupera el coeficiente
- [ ] Prueba: el escalado se ajusta solo con la partición de entrenamiento
- [ ] Implementación

### Bolt 3: bosque aleatorio de supervivencia

- [ ] Prueba de interfaz y de semilla fija
- [ ] Implementación

### Bolt 4: DeepSurv

- [ ] Prueba de interfaz y de semilla fija
- [ ] Implementación

## Criterios de aceptación

1. Todos los modelos cumplen la interfaz común y producen predicciones fuera de muestra.
2. Mismas semillas, mismos resultados.

## Riesgos y limitaciones

- 416 eventos limitan la complejidad útil de los modelos; el número de covariables por peldaño debe
  justificarse frente a los eventos disponibles.
