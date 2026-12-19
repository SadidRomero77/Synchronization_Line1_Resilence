# U05. Resiliencia: estimación de τ por AR(1)

| Campo | Valor |
|---|---|
| Estado | construida (ADR-0010) |
| Fase AI-DLC | Inception |
| Requisitos | REQ-FEA-002, REQ-FEA-003 |
| Depende de | U02 |
| Decisiones requeridas | DA-03, DA-04 (cerradas: ADR-0010) |
| Aprobó | Claude como líder, por delegación de Sadid (ADR-0007), 2026-12-19 |

## Objetivo

Estimar por persona el coeficiente φ de un proceso AR(1) y el tiempo característico τ = −Δt / ln φ
sobre la serie de actividad, como medida de recuperación tras perturbaciones.

## Entradas

- PAXHR con hora de reloj (U02) o PAXMIN, según DA-03.
- Días válidos según la regla de DA-01.
- `horas_por_persona.csv` de U02 para conocer la longitud de las series disponibles.

## Salidas

- Columnas `PHI`, `TAU`, `TAU_MOTIVO_NO_ESTIMABLE` en `data/processed/caracteristicas.parquet`.
- `reports/caracteristicas/tau.md`: distribución de τ, proporción no estimable y motivos. Sin
  relación con mortalidad hasta que U04 esté aprobada.

## Diseño

Fijado por la propuesta:

- Modelo: x_t − μ = φ (x_{t−1} − μ) + ε_t, con ε_t ruido independiente.
- τ = −Δt / ln φ, definido para 0 < φ < 1.

Pendiente de DA-03 y DA-04 (la spec no pasa a `aprobada` sin ellas):

- Resolución (Δt): minuto u hora.
- Preprocesamiento: exclusión de minutos u horas de no uso y sueño, tratamiento del ciclo circadiano
  (por ejemplo, residuos respecto del perfil promedio de 24 horas de la persona), transformación de
  la escala de MIMS, manejo de huecos entre días.
- Estimador de φ y longitud mínima de serie.

## Bolts

### Bolt 1: especificación

- [ ] Cerrar DA-03 y DA-04 con ADR
- [ ] Pasar la spec a `aprobada`

### Bolt 2: estimador sobre series sintéticas

- [ ] Prueba: simular AR(1) con φ conocido (0,3; 0,6; 0,9) y verificar que φ y τ se recuperan dentro
      de una tolerancia fijada en la prueba
- [ ] Prueba: series con φ ≤ 0, constantes o demasiado cortas quedan marcadas como no estimables
- [ ] `src/linea1/features/resiliencia.py`

### Bolt 3: aplicación a la cohorte

- [ ] Script `scripts/04_caracteristicas.py` (o el número que corresponda)
- [ ] Reporte descriptivo de τ

## Criterios de aceptación

1. Recuperación de φ simulado dentro de la tolerancia.
2. Ninguna persona con τ imputado en silencio.

## Riesgos y limitaciones

- τ depende del preprocesamiento; las alternativas se tratan como análisis de sensibilidad
  preregistrados, no como opciones a elegir después de ver resultados.
