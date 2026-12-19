# U03. Reproducción del C de M10

Generado por `scripts/04_reproduccion_m10.py`. Referencia: Leroux et al., MSSE 2024 (ADR-0006). Cohorte: ADR-0005. Validación: ADR-0008.

- Cohorte: n = 3653, eventos = 416 (muertes accidentales censuradas).
- Validación cruzada: 10 pliegues estratificados por evento, 5 repeticiones, semilla 20261219; pesos de diseño = True (WTMEC2YR / 2).
- `c`: C de Harrell ponderada sobre las predicciones fuera de pliegue juntas (media de las repeticiones e intervalo 2,5-97,5 %). `c_media_pliegues`: promedio de la C de cada pliegue.
- Sufijo `_HORA`: calculado con PAXHR (perfil de 24 horas); sin sufijo: con PAXMIN, como la referencia.
- Diseño muestral: los pesos se usan en el ajuste y en la C; estratos y PSU no intervienen en la C (tampoco en la referencia).

## Resultado del primer hito

C de `M10_HORA` = **0.694** (intervalo 0.693-0.695); referencia 0,697; diferencia -0.003.

- Dentro de ± 0.01 de la referencia: **sí**.
- M10_HORA es el predictor con mayor C entre M10, TMIMS y edad: **sí**.

## C univariados frente a la referencia

| predictor | c | c_p2_5 | c_p97_5 | c_media_pliegues | c_media_pliegues_p2_5 | c_media_pliegues_p97_5 | c_referencia | diferencia |
|---|---|---|---|---|---|---|---|---|
| M10_HORA | 0.694 | 0.6929 | 0.6947 | 0.6949 | 0.6933 | 0.6973 | 0.697 | -0.003 |
| TMIMS_HORA | 0.6801 | 0.6792 | 0.6807 | 0.681 | 0.6788 | 0.6843 | 0.686 | -0.0059 |
| EDAD | 0.6704 | 0.6698 | 0.6709 | 0.6754 | 0.6717 | 0.6787 | 0.676 | -0.0056 |
| RA_HORA | 0.6586 | 0.6584 | 0.6588 | 0.6587 | 0.655 | 0.6615 | 0.652 | 0.0066 |
| PROBLEMA_MOVILIDAD | 0.6509 | 0.6357 | 0.6617 | 0.6759 | 0.674 | 0.6784 | 0.672 | -0.0211 |
| SALUD_GENERAL | 0.647 | 0.6428 | 0.6489 | 0.6577 | 0.6529 | 0.6622 | 0.657 | -0.01 |
| TABAQUISMO | 0.5741 | 0.5694 | 0.5804 | 0.5843 | 0.5814 | 0.5889 | 0.588 | -0.0139 |
| DIABETES | 0.5737 | 0.5594 | 0.582 | 0.5938 | 0.5921 | 0.5973 | 0.592 | -0.0183 |
| L5_HORA | 0.5663 | 0.564 | 0.5672 | 0.5676 | 0.5627 | 0.5724 | 0.565 | 0.0013 |
| IMC | 0.5225 | 0.5126 | 0.5279 | 0.5249 | 0.5241 | 0.5253 | 0.522 | 0.0005 |
| MUJER | 0.5132 | 0.5045 | 0.521 | 0.5435 | 0.5406 | 0.5464 | 0.544 | -0.0308 |

Limitaciones: la referencia imputa el no uso con FPCA en escala logarítmica; aquí se imputa con la media del mismo minuto en los otros días válidos de la persona (ADR-0006). Se excluye a los de 80 años o más. Mortalidad pública con seguimiento hasta 2019.
