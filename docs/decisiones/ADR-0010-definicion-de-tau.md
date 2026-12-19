# ADR-0010. Definición operativa de τ

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-19 |
| Decide | Claude como líder del proyecto, por delegación de Sadid (ADR-0007) |
| Cierra | DA-03, DA-04 |
| Unidades afectadas | U05, U07 |

## Decisión

- **Resolución (DA-03)**: minuto (PAXMIN), Δt = 1 min. La recuperación tras una perturbación ocurre en
  minutos; con datos por hora, φ mezclaría la recuperación con la estructura del día.
- **Preprocesamiento (DA-04)**:
  1. x = log(1 + MIMS), como la referencia para sus variables logarítmicas: estabiliza la varianza.
  2. Ritmo circadiano propio: media de x por minuto del día entre los días válidos de la persona,
     suavizada con una media móvil circular de 61 minutos. Se resta para que φ no capture el ciclo
     diario. El suavizado evita restar el ruido de cada día, lo que sesgaría φ según el número de días.
  3. Minutos imputados (no uso, bandera de calidad, MIMS no calculable) = huecos.
  4. Ventana diurna 08:00-20:00: la persona está despierta; el sueño es otro régimen dinámico.
  5. φ por mínimos cuadrados sin intercepto sobre pares de minutos consecutivos del mismo día.
  6. τ = −1 / ln φ (minutos) si 0 < φ < 1; si no, no estimable con su motivo. Mínimo 1000 pares.
- Los parámetros están en `config/config.yaml` (`resiliencia`). El código está en
  `src/linea1/features/resiliencia.py`, con pruebas que recuperan τ conocidos de un AR(1) simulado
  sobre un ritmo circadiano.

## Por qué ahora

La definición se fija antes de calcular τ con datos reales y antes del preregistro (ADR-0011). Las
distribuciones de τ (sin desenlace) se revisan solo para detectar fallas técnicas: proporción no
estimable y valores imposibles. Si hubiera que cambiar algo, se documenta aquí antes del preregistro.
