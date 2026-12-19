# ADR-0008. Esquema de validación, concordancia y librerías de supervivencia

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-19 |
| Decide | Claude como líder del proyecto, por delegación de Sadid (ADR-0007) |
| Cierra | DA-07, DA-08 |
| Unidades afectadas | U03, U07, U08 |

## Esquema de validación (DA-07)

- 10 pliegues estratificados por `EVENTO`, 100 repeticiones con particiones distintas, semilla
  20261219 (`config/config.yaml`, sección `validacion`). Es el esquema de la referencia (10 pliegues;
  100 particiones para la estabilidad de sus rankings).
- Todo lo aprendido de los datos (estandarización, codificación de categorías, coeficientes,
  imputación, hiperparámetros) se ajusta dentro de cada pliegue con su partición de entrenamiento.
- Pesos de diseño WTMEC2YR / 2 en el ajuste del Cox (con errores robustos) y en la concordancia. Estratos
  y PSU no intervienen en la C, como en la referencia. Esto cierra la parte de DA-06 que toca a U03; el
  uso del diseño en los modelos de la escalera se fija en el preregistro (ADR-0011).
- Horizontes para AUC dependiente del tiempo y calibración: 36 y 60 meses (el seguimiento de 2013-2014
  llega a unos 72-85 meses).

## Concordancia

C de Harrell; par comparable si el que muere antes tiene el evento (empate de tiempo cuenta si el otro
está censurado); empate de riesgo = 0,5; peso del par = w_i · w_j.

**Estimador principal: promedio de la C de los 10 pliegues de prueba**, y media e intervalo
2,5-97,5 % entre las 100 repeticiones. Se probó también la C sobre las predicciones fuera de pliegue
juntas («agrupada»). Con datos reales, la C promedio por pliegue reproduce la tabla 2 de la referencia en
todos los predictores comparables (edad 0,675 frente a 0,676; problema de movilidad 0,676 frente a
0,672; salud general 0,658 frente a 0,657; diabetes 0,594 frente a 0,592; sexo 0,544 frente a 0,544),
mientras que la agrupada queda por debajo en los discretos (sexo 0,513). La causa: cada pliegue estandariza
con su propia media, así que dos personas con el mismo valor reciben riesgos distintos según su pliegue y
los empates verdaderos se rompen al juntar pliegues.

Esta elección se hizo mirando predictores clínicos de la referencia, no τ, y queda fija antes del
preregistro: no se cambia después (C3.5).

## Librerías (DA-08)

| Uso | Librería | Motivo |
|---|---|---|
| Cox con pesos y supervivencia predicha | lifelines ≥ 0,30 | pesos de caso, errores robustos, Breslow |
| Concordancia | propia (`linea1.evaluation.concordancia`) | definición exacta, pesos por par, probada a mano |
| RSF, AUC dependiente del tiempo, Brier | scikit-survival ≥ 0,28 | implementaciones estándar con IPCW |
| DeepSurv | se decide en U07 (pycox o implementación propia en PyTorch) | evitar dependencia pesada antes de tiempo |
| Lectura de PAXMIN | pyreadstat | lector en C, por bloques y con columnas seleccionadas |
