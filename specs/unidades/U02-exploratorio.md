# U02. Diccionario de variables y análisis exploratorio

| Campo | Valor |
|---|---|
| Estado | construida (pendiente de ejecución con datos reales) |
| Fase AI-DLC | Construction → Operations |
| Requisitos | REQ-DAT-009, REQ-EXP-001 a REQ-EXP-004 |
| Depende de | U01 |
| Decisiones requeridas | — |
| Aprobó | Pendiente: el investigador confirma al correrlo y hacer el commit |

## Objetivo

Documentar cada variable de los archivos usados y describir los datos antes de modelar: estructura,
dominio, uso del acelerómetro, disponibilidad de horas para τ, perfil horario y mortalidad cruda.

## Entradas

Las mismas de U01 y la cohorte que construye `revision.construir_cohorte`.

## Salidas

- `docs/diccionario_variables.md`, generado desde `src/linea1/data/diccionario.py`.
- `reports/exploratorio/exploratorio.md`, 10 tablas `.csv` y 8 figuras.
- `data/processed/metricas_persona_paso2.parquet`.

## Diseño

- Hora de reloj en PAXHR: `PAXMSTD + (PAXSSNHP − PAXSSNDP) / 80` segundos, con 60 s de margen por la
  pérdida de 1/80 s por minuto que documenta el CDC (ADR-0004, provisional).
- MIMS por hora normalizado a 60 minutos válidos; perfil horario con horas de al menos 30 minutos
  válidos, promedio por persona y luego entre personas.
- Kaplan-Meier y tasas crudas, sin pesos ni ajuste.

## Bolts

### Bolt 1: diccionario y exploratorio (hecho)

- [x] Diccionario de DEMO, PAXHD, PAXDAY, PAXHR, PAXMIN y mortalidad
- [x] Validación contra el diccionario, descriptivos, perfil horario, mortalidad cruda
- [x] Pruebas con datos sintéticos (`tests/test_exploratorio.py`)

### Bolt 2: validación con datos reales (Operations, investigador)

- [ ] Ejecutar `03_analisis_exploratorio.py`
- [ ] Revisar la sección 1 y 2 del informe: columnas faltantes y valores fuera de dominio
- [ ] Revisar la figura 4: la actividad debe bajar de noche; si no, revisar ADR-0004
- [ ] Revisar `horas_por_persona.csv` como insumo para DA-03
- [ ] Hacer el commit de los reportes `.md` y `.png`

## Criterios de aceptación

1. `pytest` pasa.
2. Con datos reales, no hay columnas documentadas faltantes en PAXHD, PAXDAY, PAXHR ni mortalidad.
3. El perfil horario muestra el ciclo día-noche esperado.

## Riesgos y limitaciones

- La fórmula de la hora de reloj no está publicada por el CDC; se valida con la figura 4.
