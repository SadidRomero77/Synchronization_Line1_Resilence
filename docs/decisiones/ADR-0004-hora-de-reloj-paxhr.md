# ADR-0004. Hora de reloj derivada en PAXHR

| Campo | Valor |
|---|---|
| Estado | aceptada (validada con datos reales el 2026-12-19) |
| Fecha | 2026-12-17 |
| Decide | Claude como líder, por delegación de Sadid (ADR-0007) |
| Cierra | — |
| Unidades afectadas | U02, U03, U05 |

## Contexto

PAXHR no trae la hora de reloj de cada fila. Se deriva de la hora de inicio del día (PAXMSTD) y de la
diferencia entre el número de muestra de la hora y el del día (PAXSSNHP − PAXSSNDP), a 80 muestras por
segundo.

## Decisión propuesta

HORA = piso((PAXMSTD + (PAXSSNHP − PAXSSNDP) / 80 + 60) / 3600) módulo 24, con PAXMSTD (texto hh:mm:ss)
convertido a segundos desde la medianoche (`a_segundos` en `src/linea1/data/exploratorio.py`). MIMS por hora completa = PAXMTSH / PAXVMH × 60.

## Cómo se valida

Con datos reales, la figura 4 del exploratorio (perfil horario) debe mostrar el descenso nocturno de
actividad entre la medianoche y las 6 de la mañana. Si no aparece, la derivación está mal y se revisa
antes de calcular M10 o τ.

## Validación (2026-12-19)

La figura `reports/exploratorio/figuras/04_perfil_horario.png` muestra el mínimo de actividad entre
las 2 y las 4 de la mañana (unos 100 MIMS por hora) y la meseta entre las 10 y las 18 (unos 800 en
vivos y 650 en fallecidos). La derivación es correcta.

## Consecuencias

- Si se confirma, pasa a `aceptada` y se registra en la auditoría.
- U03 y U05 dependen de esta derivación si usan PAXHR.
