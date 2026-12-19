# U03. Reproducción del C de M10

Generado por `scripts/04_reproduccion_m10.py --minuto`. Referencia: Leroux et al., MSSE 2024 (ADR-0006). Cohorte: ADR-0005. Validación: ADR-0008.

- Cohorte: n = 3653, eventos = 416 (muertes accidentales censuradas).
- Validación cruzada: 10 pliegues estratificados por evento, 100 repeticiones, semilla 20261219; pesos de diseño = True (WTMEC2YR / 2).
- `c`: C de Harrell ponderada de cada pliegue de prueba, promediada entre pliegues (como la referencia); media de las repeticiones e intervalo 2,5-97,5 % entre repeticiones. `c_agrupada`: C sobre las predicciones fuera de pliegue juntas (secundaria; sesgada hacia 0,5 con predictores discretos).
- Sufijo `_HORA`: calculado con PAXHR (perfil de 24 horas); sin sufijo: con PAXMIN, como la referencia.
- Diseño muestral: los pesos se usan en el ajuste y en la C; estratos y PSU no intervienen en la C (tampoco en la referencia).

## Resultado del primer hito

C de `M10` = **0.696** (intervalo 0.689-0.703); referencia 0,697; diferencia -0.001.

- Dentro de ± 0.01 de la referencia: **sí**.
- M10 es el predictor con mayor C entre M10, TMIMS y edad: **sí**.

## C univariados frente a la referencia

| predictor | c | c_p2_5 | c_p97_5 | c_agrupada | c_agrupada_p2_5 | c_agrupada_p97_5 | c_referencia | diferencia |
|---|---|---|---|---|---|---|---|---|
| M10 | 0.6963 | 0.6889 | 0.7025 | 0.6948 | 0.6937 | 0.6956 | 0.697 | -0.0007 |
| M10_HORA | 0.6957 | 0.6881 | 0.7015 | 0.6941 | 0.693 | 0.6948 | 0.697 | -0.0013 |
| M10_LOG | 0.6845 | 0.6768 | 0.6907 | 0.6833 | 0.6822 | 0.6844 | 0.684 | 0.0005 |
| TMIMS | 0.6822 | 0.6743 | 0.6891 | 0.6802 | 0.6789 | 0.6811 | 0.686 | -0.0038 |
| TMIMS_HORA | 0.6821 | 0.6742 | 0.689 | 0.6802 | 0.6788 | 0.6811 | 0.686 | -0.0039 |
| PROBLEMA_MOVILIDAD | 0.6762 | 0.6711 | 0.6815 | 0.6488 | 0.6323 | 0.662 | 0.672 | 0.0042 |
| EDAD | 0.6761 | 0.6699 | 0.6831 | 0.6706 | 0.6692 | 0.6718 | 0.676 | 0.0001 |
| SALUD_GENERAL | 0.6603 | 0.6532 | 0.6678 | 0.646 | 0.637 | 0.6539 | 0.657 | 0.0033 |
| RA_HORA | 0.6597 | 0.6524 | 0.6675 | 0.6581 | 0.6564 | 0.6593 | 0.652 | 0.0077 |
| RA | 0.6527 | 0.6456 | 0.6601 | 0.6509 | 0.6491 | 0.6523 | 0.652 | 0.0007 |
| TLOG | 0.6481 | 0.6413 | 0.6556 | 0.6453 | 0.6439 | 0.6465 | 0.653 | -0.0049 |
| RA_LOG | 0.6436 | 0.6367 | 0.6514 | 0.6421 | 0.6402 | 0.6434 | 0.647 | -0.0034 |
| DIABETES | 0.5945 | 0.5892 | 0.5993 | 0.5671 | 0.5467 | 0.5848 | 0.592 | 0.0025 |
| L5_LOG | 0.5908 | 0.5836 | 0.5994 | 0.5899 | 0.5869 | 0.5921 | 0.593 | -0.0022 |
| TABAQUISMO | 0.5866 | 0.5779 | 0.5917 | 0.5715 | 0.561 | 0.5813 | 0.588 | -0.0014 |
| L5_HORA | 0.5676 | 0.5601 | 0.5756 | 0.5656 | 0.5615 | 0.5686 | 0.565 | 0.0026 |
| L5 | 0.5635 | 0.5568 | 0.5714 | 0.5615 | 0.5576 | 0.5648 | 0.565 | -0.0015 |
| MUJER | 0.5445 | 0.5398 | 0.5491 | 0.518 | 0.5039 | 0.5306 | 0.544 | 0.0005 |
| IMC | 0.5276 | 0.5194 | 0.5344 | 0.5253 | 0.5191 | 0.5293 | 0.522 | 0.0056 |

Limitaciones: la referencia imputa el no uso con FPCA en escala logarítmica; aquí se imputa con la media del mismo minuto en los otros días válidos de la persona (ADR-0006). Se excluye a los de 80 años o más. Mortalidad pública con seguimiento hasta 2019.
