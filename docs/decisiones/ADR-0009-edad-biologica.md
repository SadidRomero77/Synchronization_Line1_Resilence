# ADR-0009. PhenoAge sin PCR y KDM

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-19 |
| Decide | Claude como líder del proyecto, por delegación de Sadid (ADR-0007) |
| Cierra | DA-05 |
| Unidades afectadas | U06, U07 |

## PhenoAge sin PCR

- Fórmula y coeficientes: Levine et al., Aging 2018;10(4):573-591, tabla 1 (pesos verificados en
  PMC5940111), con los decimales y las constantes de la conversión a años del código de referencia
  del paquete BioAge (Kwon y Belsky, `R/phenoage_calc.R`, rama `orig = TRUE`). Detalle en
  `src/linea1/features/edad_biologica.py`.
- NHANES 2011-2014 no publica PCR. Como PhenoAge = xb / 0,090165 + constante (lineal en xb), fijar
  ln PCR en una constante desplaza a todos por igual. Se fija ln PCR = 0: no cambia el orden de riesgo,
  ni la C, ni un Cox con PhenoAge como predictor. El nivel absoluto en años no se interpreta.
- Se usa la forma algebraicamente equivalente sin calcular M, porque con xb muy negativo
  1 − M se redondea a 1 y la forma directa da −∞.
- Variables (CDC, iguales en G y H): LBDSALSI, LBDSCRSI, LBDSGLSI (glucosa sérica, como Levine),
  LBXLYPCT, LBXMCVSI, LBXRDW, LBXSAPSI, LBXWBCSI.
- Hallazgo sin desenlace: PhenoAge − edad promedia −1,7 años en 2011-2012 y +1,1 en 2013-2014. El CDC
  documenta el cambio de analizador de hemograma entre ciclos (ADE media de 12,84 % a 13,55 %; peso
  de la ADE 0,33 → unos 2,6 años). Todos los modelos incluyen el ciclo como covariable (ADR-0011).

## KDM (cierra DA-05)

- Método de Klemera y Doubal en la forma de Levine (2013), con s_BA² estimado y la edad cronológica
  como biomarcador adicional.
- Biomarcadores: los de Levine (2013) y Belsky disponibles en NHANES 2011-2014, sin PCR: albúmina,
  fosfatasa alcalina (log), BUN (log), creatinina (log), HbA1c (log), presión sistólica (media de
  BPXSY1-3) y colesterol total (LBDTCSI).
- Población de entrenamiento: la partición de entrenamiento de cada pliegue (no hay NHANES III en el
  proyecto y la constitución exige ajustar dentro del pliegue). No usa el desenlace.

## Faltantes

Con datos reales, 3436 personas tienen PhenoAge y 3366 KDM (3354 ambos) de las 3653. El análisis
principal es de casos completos en τ, PhenoAge y KDM (ADR-0011); el n se reporta.
