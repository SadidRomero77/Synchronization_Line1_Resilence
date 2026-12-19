# U06. Edad biológica: PhenoAge sin PCR y KDM

| Campo | Valor |
|---|---|
| Estado | construida (ADR-0009) |
| Fase AI-DLC | Inception |
| Requisitos | REQ-FEA-004, REQ-FEA-005 |
| Depende de | U01 |
| Decisiones requeridas | DA-05 (cerrada: ADR-0009) |
| Aprobó | Claude como líder, por delegación de Sadid (ADR-0007), 2026-12-19 |

## Objetivo

Calcular las medidas de edad biológica contra las que se compara τ.

## Entradas

Archivos de laboratorio de NHANES 2011-2012 y 2013-2014. Todavía no están en `config/config.yaml`.
El bolt 1 identifica los archivos y variables en la documentación del CDC y los agrega a la
configuración y al diccionario.

## Salidas

Columnas `PHENOAGE_SIN_PCR` y `KDM` en `data/processed/caracteristicas.parquet`; reporte de
faltantes por biomarcador.

## Diseño

- PhenoAge (Levine y colaboradores, 2018) combina edad cronológica y nueve biomarcadores: albúmina,
  creatinina, glucosa, PCR, porcentaje de linfocitos, volumen corpuscular medio, amplitud de
  distribución eritrocitaria, fosfatasa alcalina y leucocitos. Sin PCR, la fórmula se modifica; la
  variante concreta (reajuste de coeficientes o versión publicada sin PCR) se decide en el bolt 1
  con un ADR. Los coeficientes se copian de la fuente citada, nunca de memoria.
- KDM: biomarcadores y población de entrenamiento por definir (DA-05).

## Bolts

### Bolt 1: especificación

- [ ] Identificar archivos y variables de laboratorio en el CDC; agregarlos a la configuración y al
      diccionario
- [ ] ADR de la variante de PhenoAge sin PCR con la fuente de los coeficientes
- [ ] Cerrar DA-05

### Bolt 2: PhenoAge sin PCR

- [ ] Prueba con un participante sintético calculado a mano con los coeficientes de la fuente
- [ ] `src/linea1/features/edad_biologica.py`

### Bolt 3: KDM

- [ ] Prueba con datos sintéticos
- [ ] Implementación

## Criterios de aceptación

1. Resultados sintéticos iguales a los calculados a mano.
2. Unidades de cada biomarcador verificadas contra la documentación del CDC y la fuente de la fórmula.

## Riesgos y limitaciones

- PhenoAge sin PCR es una limitación declarada; afecta la comparación con PhenoAge, no con M10.
