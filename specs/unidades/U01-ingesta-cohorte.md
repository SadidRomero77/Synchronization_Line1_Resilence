# U01. Ingesta de datos y cohorte analítica

| Campo | Valor |
|---|---|
| Estado | construida (pendiente de validación con datos reales) |
| Fase AI-DLC | Construction → Operations |
| Requisitos | REQ-DAT-001 a REQ-DAT-008, REQ-COH-001 a REQ-COH-003 |
| Depende de | — |
| Decisiones requeridas | DA-01 para cerrar REQ-COH-004 |
| Aprobó | Sadid, 2026-12-17 (subida del paso 1 al repositorio) |

## Objetivo

Descargar los archivos oficiales, leerlos de forma verificable y construir la cohorte analítica con
un embudo de inclusión trazable, para compararla con la referencia (n = 3653, muertes = 416).

## Entradas

URLs de `config/config.yaml`: DEMO, PAXHD, PAXDAY, PAXHR de los ciclos G y H, y los dos archivos
públicos de mortalidad 2019. PAXMIN opcional.

## Salidas

- `data/raw/` con `manifest.json`; `data/interim/*.parquet`.
- `data/processed/cohorte_paso1.parquet` (contrato en `specs/diseno.md`).
- `reports/revision_inicial.md`, `inventario.csv`, `embudo.csv`, `sensibilidad.csv`, `faltantes.csv`.

## Diseño

Ver `src/linea1/data/descarga.py`, `lectura.py` y `revision.py`. Reglas de día válido:
`vigilia_600` (PAXWWMD ≥ 600) y `uso_1368` (PAXWWMD + PAXSWMD ≥ 1368); opción de exigir días completos
(PAXTMD = 1440).

## Bolts

### Bolt 1: descarga, lectura y revisión (hecho)

- [x] Descarga con reintentos, verificación de tamaño y manifiesto SHA-256
- [x] Lectura de XPT con caché Parquet y lectura de mortalidad de ancho fijo
- [x] Cohorte, embudo, sensibilidad, faltantes y seguimiento
- [x] Pruebas con datos sintéticos (`tests/test_paso1.py`)

### Bolt 2: validación con datos reales (Operations, investigador)

- [ ] Ejecutar `01_descargar_datos.py` y `02_revision_inicial.py` en el equipo del investigador
- [ ] Revisar `reports/revision_inicial.md`: cruce DEMO-mortalidad ≥ 90 %, embudo coherente
- [ ] Elegir la regla de día válido con `reports/sensibilidad.csv` y cerrar DA-01 con un ADR
- [ ] Confirmar n y muertes frente a la referencia, o documentar la diferencia

## Criterios de aceptación

1. `pytest` pasa.
2. Con datos reales, el cruce DEMO-mortalidad supera el 90 % en ambos ciclos.
3. La cohorte con la regla elegida reproduce n = 3653 y 416 muertes, o la diferencia queda explicada
   en el ADR que cierra DA-01.

## Riesgos y limitaciones

- La regla de día válido del pipeline del grupo no está documentada en el repositorio (DA-01).
