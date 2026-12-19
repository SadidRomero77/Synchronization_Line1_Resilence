# Resultados de la Línea 1 (versión 1, 2026-12-19)

Todas las cifras salen de `reports/modelos/reproduccion_m10.md` (script 04) y de
`reports/modelos/evaluacion.md` (script 06, análisis preregistrado en `preregistro-v1`).

## 1. Primer hito: reproducción de la referencia (cumplido)

- Cohorte idéntica a Leroux et al. 2024: n = 3653, 416 muertes (ADR-0005).
- C de M10 con PAXMIN = 0,696 (0,689-0,703) frente a 0,697. Los 18 predictores comparables de la
  tabla 2 quedan a ≤ 0,008 de la referencia.

## 2. Hipótesis principal (H1): no apoyada

En 3354 casos completos (367 muertes), agregar log τ a edad, sexo, ciclo, M10, PhenoAge sin PCR y KDM
no mejora la predicción:

- ΔC(M3 − M2) = 0,001 (media de 100 repeticiones); IC 95 % bootstrap −0,006 a 0,009.
- ΔAUC a 60 meses = 0,000; ΔECE a 60 meses = −0,000 (calibración igual).
- HR de log τ por DE ajustado = 1,08 (0,93-1,26; p = 0,33). La dirección es la esperada, pero el
  efecto no se distingue de cero.
- Control con τ permutado (NC1): p = 0,12. El ΔC observado no se separa de la distribución nula.
- Control con ruido (NC2): ΔC = −0,001. No hay optimismo en la validación cruzada.
- Las seis sensibilidades dan |ΔC| ≤ 0,0013 (sin pesos, todas las causas, landmark de 24 meses,
  ventana 06-22, M10 en log, covariables clínicas). El resultado nulo es robusto.

## 3. Hipótesis secundarias

- **H2:** τ sobre M10 con edad, sexo y ciclo da ΔC = 0,003 (0,000 a 0,005 entre repeticiones). Es una
  ganancia mínima que desaparece al agregar la edad biológica.
- **H3:** C univariado de τ = 0,524, frente a 0,700 de M10. Por sí sola, τ casi no discrimina.

## 4. Otros hallazgos

- La edad biológica sí aporta: M1 → M2 sube el C de 0,730 a 0,761 (PhenoAge sin PCR y KDM sobre M10).
- **ML:** RSF (C = 0,768) y DeepSurv (0,763) no cumplen la regla de la escalera frente a M3 (C 0,762).
  Los dos mejoran algo el C y el AUC, pero calibran peor (ECE 0,031 frente a 0,030). No se conservan y
  no se calcula SHAP (REQ-EVA-003 no aplica).

## 5. Interpretación

Con la definición preregistrada (AR(1) por minuto sobre la actividad diurna sin el ritmo circadiano
propio, ADR-0010), τ mide sobre todo la autocorrelación de corto plazo del movimiento (mediana de τ
3,2 min). Esa escala refleja la estructura de las actividades cotidianas más que la recuperación
fisiológica ante perturbaciones. Es un resultado nulo válido (C3.2): esta operacionalización de la
resiliencia no añade información pronóstica a la actividad y a la edad biológica.

Caminos que quedan para una versión 2 (exploratorios, no confirmatorios):

1. τ a escalas más largas (recuperación horaria o diaria tras picos de actividad).
2. Recuperación tras perturbaciones identificadas, en vez del AR(1) global.
3. Indicadores de enlentecimiento crítico distintos de φ (varianza, asimetría, autocorrelación en
   ventanas móviles).
4. PhenoAge con PCR cuando haya datos con PCR de alta sensibilidad.

## 6. Desviaciones del preregistro (técnicas, declaradas en `evaluacion.md`)

1. Pesos reescalados a media 1 dentro del Cox: no cambia los coeficientes.
2. Corrección de la falsa convergencia de lifelines: se conserva el ajuste de mayor log-verosimilitud,
   el mismo estimador preregistrado. La corrida 1, con el defecto, queda en
   `reports/modelos/evaluacion_corrida1_optimizador_defectuoso.md`. Es inválida porque M2 salía peor
   que M1 y NC2 era positivo.

## 7. Limitaciones

PhenoAge sin PCR; KDM entrenado en la propia cohorte; se excluye a los de 80 años o más; seguimiento
hasta 2019; no uso imputado con la media por minuto en vez de FPCA; AUC y calibración sin pesos;
cambio de analizador de hemograma entre ciclos (el ciclo entra como covariable).
