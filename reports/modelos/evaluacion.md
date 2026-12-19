# Evaluación preregistrada: τ frente a M10 y PhenoAge sin PCR

Generado por `scripts/06_analisis_principal.py`. Preregistro: `docs/preregistro.md` (ADR-0011).
Pesos de diseño = True; 10 pliegues; semilla 20261219; horizontes [36.0, 60.0] meses.

## Flujo de casos completos
| paso | n | eventos |
|---|---|---|
| Cohorte (ADR-0005) | 3653 | 416 |
| Con M10 por minuto | 3653 | 416 |
| Con τ estimable | 3653 | 416 |
| Con PhenoAge sin PCR | 3436 | 375 |
| Con biomarcadores de KDM | 3354 | 367 |

## Hipótesis principal (H1): ¿τ añade capacidad predictiva a M10 y PhenoAge sin PCR?

Criterio preregistrado: IC 95 % bootstrap de ΔC(M3 − M2) con límite inferior > 0, ΔAUC 60 ≥ 0 y ΔECE 60 ≤ 0,01. **Resultado: no se cumple.**

| cantidad | valor | intervalo |
|---|---|---|
| ΔC(M3 − M2), media de 100 repeticiones | 0.0011 | -0.0013 a 0.0031 (entre repeticiones) |
| ΔC(M3 − M2), IC 95 % bootstrap | -0.0001 | -0.0063 a 0.0087 |
| ΔAUC 60 meses (M3 − M2) | 0.0002 | -0.0012 a 0.0017 |
| ΔECE 60 meses (M3 − M2; negativo = mejor) | -0.0002 | -0.0033 a 0.0031 |
| H2: ΔC(M1 + τ − M1) | 0.0028 | 0.0001 a 0.0050 |
| HR de log τ por DE en M3 (toda la muestra) | 1.079 | 0.926 a 1.257; p = 0.3314 |
| NC1: p de permutación de τ (repetición 0) | 0.1244 | ΔC observado +0.0006; nulo medio -0.0011, p97,5 +0.0019 |
| NC2: ΔC(M2 + ruido − M2) | -0.0013 | -0.0020 a -0.0006 |

## Escalera de modelos
| modelo | repeticiones | c | c_p2_5 | c_p97_5 | auc_36 | auc_60 | ece_60 | brier_60 |
|---|---|---|---|---|---|---|---|---|
| M0 | 100 | 0.6847 | 0.678 | 0.6917 | 0.6666 | 0.6733 | 0.0319 | 0.0595 |
| M1 | 100 | 0.7301 | 0.7243 | 0.7366 | 0.7358 | 0.7343 | 0.0303 | 0.057 |
| M2 | 100 | 0.7612 | 0.7558 | 0.7669 | 0.7553 | 0.7574 | 0.0297 | 0.0556 |
| M3 | 100 | 0.7623 | 0.7576 | 0.7685 | 0.7577 | 0.7576 | 0.0295 | 0.0558 |
| M4 | 10 | 0.7682 | 0.7589 | 0.7767 | 0.7681 | 0.7591 | 0.0309 | 0.0567 |
| M5 | 10 | 0.7625 | 0.7568 | 0.769 | 0.7644 | 0.7571 | 0.0306 | 0.0566 |
| M1T | 100 | 0.7329 | 0.7268 | 0.7401 | 0.7408 | 0.7353 | 0.0302 | 0.0572 |
| M10_SOLO | 100 | 0.6995 | 0.6939 | 0.7057 | 0.7298 | 0.7163 | 0.0327 | 0.0579 |
| TAU_SOLO | 100 | 0.5236 | 0.5165 | 0.5313 | 0.5305 | 0.5011 | 0.033 | 0.0615 |

Peldaños: M0 edad, sexo y ciclo; M1 + M10; M2 + PhenoAge sin PCR + KDM; M3 + log τ; M4 RSF y M5 DeepSurv con las variables de M3. M1T = M1 + log τ. `*_SOLO`: Cox univariado.

## Regla de la escalera (aprendizaje automático frente a M3, en las mismas particiones)
| modelo | c | c_M3 | auc_60 | auc_60_M3 | ece_60 | ece_60_M3 | se_conserva |
|---|---|---|---|---|---|---|---|
| M4 | 0.7682 | 0.7622 | 0.7591 | 0.7569 | 0.0309 | 0.0301 | False |
| M5 | 0.7625 | 0.7622 | 0.7571 | 0.7569 | 0.0306 | 0.0301 | False |

## Sensibilidades (ΔC de M3 − M2)
| sensibilidad | n | eventos | c_M2 | delta_c_M3_M2 | p2_5 | p97_5 |
|---|---|---|---|---|---|---|
| S1 sin pesos de diseño | 3354 | 367 | 0.7527 | -0.0008 | -0.002 | -0.0002 |
| S2 todas las causas (accidentes como evento) | 3354 | 374 | 0.7604 | 0.0013 | -0.0008 | 0.0024 |
| S3 landmark 24 meses | 3290 | 306 | 0.7602 | -0.0003 | -0.0012 | 0.0004 |
| S4 τ con ventana 06:00-22:00 | 3354 | 367 | 0.7604 | 0.0012 | -0.001 | 0.0037 |
| S5 M10 en log(1 + MIMS) | 3354 | 367 | 0.7602 | -0.0009 | -0.0026 | 0.0002 |
| S6 con covariables clínicas de la referencia | 3354 | 367 | 0.7861 | 0.0001 | -0.0017 | 0.0018 |

## Desviaciones y notas de implementación

- Pesos de diseño reescalados a media 1 dentro de cada ajuste de Cox (no cambia los coeficientes; evita desbordes numéricos). Verificado en `tests/test_evaluacion_actividad.py`.
- Ajustes de Cox en que el Newton-Raphson por defecto de lifelines no llegó al máximo y se usó el de paso corto (mayor log-verosimilitud, mismo estimador): 1283; con penalización ridge 0.01: 0.

Limitaciones: PhenoAge sin PCR; KDM entrenado en la cohorte; se excluye a los de 80 años o más; mortalidad pública hasta 2019; AUC, ECE y Brier sin pesos de diseño; cambio de analizador de hemograma entre ciclos (el ciclo entra como covariable).
