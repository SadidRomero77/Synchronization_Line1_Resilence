# ADR-0005. Cohorte analítica con los criterios de la referencia

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-19 |
| Decide | Claude como líder del proyecto, por delegación de Sadid (ADR-0007) |
| Cierra | DA-01 |
| Unidades afectadas | U01, U02, U03 y siguientes |

## Contexto

Con la configuración inicial (edad 50-80, `vigilia_600`, 4 días) la cohorte daba n = 4270 y 695
muertes, frente a 3653 y 416 de la referencia. Ninguna de las 28 combinaciones de
`reports/sensibilidad.csv` reproducía ambas cifras: la tasa de muerte era 16 % frente a 11 %.

La referencia es Leroux et al., 2024 (ADR-0006). Sus métodos describen el flujo: 4609 participantes de
50 a 79 años (se excluye RIDAGEYR = 80 por estar truncada), 703 sin ningún día con al menos 95 % de uso
estimado (1368 minutos, sin banderas de calidad, contando los minutos de estado desconocido como uso),
166 con solo 1 o 2 días válidos y 87 con covariables o mortalidad faltantes: 3653 participantes.

## Verificación con los datos (scripts del repositorio)

| Paso | Referencia | Pipeline |
|---|---|---|
| 50-79 años, examinados en el MEC | 4609 | 4609 |
| ≥ 1 día válido | 3906 | 3906 |
| ≥ 3 días válidos | 3740 | 3740 |
| Sin covariables ni mortalidad faltantes | 3653 (87 excluidos) | 3653 (87 excluidos: 9 inelegibles para la vinculación + 78 covariables) |
| Muertes | 416 | 424, de las cuales 8 son accidentes (UCOD_LEADING = 4) |

Las variantes probadas para el día válido (uso = vigilia + sueño + desconocido; TMD − no uso;
1440 − no uso; VMD − no uso; con y sin exigir PAXQFD = 0) solo cuadran 3906 y 3740 con
vigilia + sueño + desconocido ≥ 1368 sin filtro adicional de banderas. PAXWWMD, PAXSWMD y PAXUMD
cuentan solo minutos válidos (sin bandera), lo que equivale a «sin banderas de calidad».

La diferencia de 8 muertes coincide con las 8 muertes por accidentes. El grupo de la referencia
(Crainiceanu, Leroux; paquete rnhanesdata) trata las muertes accidentales como censura.

## Opciones consideradas

1. Mantener `vigilia_600` con 4 días y edad hasta 80: no reproduce la referencia.
2. Edad 50-79, `vigilia_600`, 5 días (3658 y 402): se acerca, pero no tiene respaldo en la referencia.
3. Criterios exactos de la referencia: edad 50-79, `uso_1368_con_desconocido`, 3 días, exclusión por
   covariables faltantes y accidentes como censura. Reproduce 3653 y 416 exactos.

## Decisión

Opción 3. `config/config.yaml`: `edad_max: 79`, `regla_dia_valido: uso_1368_con_desconocido`,
`min_dias_validos: 3`, `excluir_covariables_faltantes: true`, `causas_censuradas: [4]`.

## Consecuencias

- La cohorte tiene una columna `EVENTO` (muerte no accidental) y `TIEMPO_MESES` (PERMTH_EXM). Los
  modelos usan `EVENTO`; `MORTSTAT` se conserva para análisis de sensibilidad (todas las causas).
- Se agregan 14 archivos de cuestionarios y examen (BMX, DIQ, MCQ, SMQ, ALQ, PFQ, HUQ por ciclo).
- Limitación declarada: se excluye a los de 80 años o más; los resultados no se generalizan a ellos.
- Discrepancia menor sin explicar: la tabla 1 de la referencia reparte la cohorte en 1842 (2011-2012)
  y 1811 (2013-2014); el pipeline obtiene 1802 y 1851 con el mismo total. Es probable que la tabla de la
  referencia use otra variable de ciclo o un error de transcripción; no afecta a n ni a los eventos.
