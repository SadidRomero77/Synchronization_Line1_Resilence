# U03. Reproducción de M10 (primer hito)

| Campo | Valor |
|---|---|
| Estado | construida; C con PAXHR reproducido (validación por minuto en curso) |
| Fase AI-DLC | Inception |
| Requisitos | REQ-COH-004, REQ-FEA-001, REQ-MOD-001 (solo el modelo de M10), REQ-EVA-001 |
| Depende de | U01, U02 |
| Decisiones requeridas | DA-01, DA-02, DA-07, DA-08 (cerradas: ADR-0005, 0006, 0008) |
| Aprobó | Claude como líder, por delegación de Sadid (ADR-0007), 2026-12-19 |

## Objetivo

Reproducir el C ≈ 0,70 de M10 con el pipeline antes de evaluar cualquier hipótesis nueva. Valida que
la cohorte, el desenlace y la evaluación están bien construidos.

## Entradas

- `data/processed/cohorte_paso1.parquet` con la regla de día válido de DA-01.
- PAXHR (o PAXMIN, según la especificación de la referencia) para calcular M10.

## Salidas

- Columna `M10` en `data/processed/caracteristicas.parquet`.
- `reports/modelos/reproduccion_m10.md` con el C-index obtenido, su intervalo y la comparación con
  0,697.

## Diseño

Pendiente de DA-02. La spec debe fijar, a partir de la publicación de referencia:

1. Definición exacta de M10: perfil promedio de 24 horas por persona o por día, ventana de 10 horas
   consecutivas, resolución (minuto u hora), tratamiento de días parciales y de no uso.
2. Modelo en el que se reporta C = 0,697: covariables, forma de M10 (continua, por cuantiles), tiempo
   y evento.
3. Forma de cálculo del C (aparente, validación cruzada, bootstrap).

## Bolts

### Bolt 1: especificación (Inception)

- [ ] Identificar la publicación de referencia y extraer la especificación (cerrar DA-02 con ADR)
- [ ] Cerrar DA-01, DA-07 y DA-08 o justificar por qué esta unidad no las necesita
- [ ] Pasar la spec a `aprobada`

### Bolt 2: cálculo de M10

- [ ] Prueba con un perfil sintético cuyo M10 se conoce a mano
- [ ] `src/linea1/features/m10.py`

### Bolt 3: modelo y C-index

- [ ] Prueba del C-index con un caso pequeño calculado a mano
- [ ] Modelo de la referencia y reporte de reproducción

## Criterios de aceptación

1. M10 sintético calculado igual que a mano.
2. C-index con datos reales dentro del intervalo que el grupo acepte como reproducción (a fijar en el
   bolt 1), o diferencia documentada con su causa.

## Riesgos y limitaciones

- Si la referencia no publica su especificación completa, la reproducción es aproximada y se declara.
