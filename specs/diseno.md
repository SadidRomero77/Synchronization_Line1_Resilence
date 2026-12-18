# Diseño lógico

Estado: aprobado para U01 y U02 (implementadas). Las secciones de U03 en adelante describen contratos
previstos; cada unidad los confirma o ajusta en su spec antes de construirse.

## Flujo de datos

```
config/config.yaml
      │
      ▼
01_descargar_datos.py ──► data/raw/*.xpt, *.dat, manifest.json
      │
      ▼
lectura.leer_xpt ───────► data/interim/*.parquet           (caché, ceros corregidos)
lectura.leer_mortalidad
      │
      ▼
revision.construir_cohorte ─► data/processed/cohorte_paso1.parquet      (U01)
      │
      ▼
exploratorio ───────────► data/processed/metricas_persona_paso2.parquet (U02)
      │                    reports/exploratorio/*
      ▼
features/ ──────────────► data/processed/caracteristicas.parquet        (U03, U05, U06)
      │
      ▼
models/ + evaluation/ ──► reports/modelos/*                              (U07, U08)
```

## Módulos

| Módulo | Responsabilidad | Estado |
|---|---|---|
| `linea1.config` | Carga `config/config.yaml` y vuelve absolutas las rutas | implementado |
| `linea1.data.descarga` | Descarga con reintentos, verificación de tamaño y manifiesto SHA-256 | implementado |
| `linea1.data.lectura` | XPT a DataFrame con caché Parquet; mortalidad de ancho fijo | implementado |
| `linea1.data.revision` | Cohorte, embudo, sensibilidad, faltantes, seguimiento | implementado |
| `linea1.data.diccionario` | Diccionario de variables como datos; genera `docs/diccionario_variables.md` | implementado |
| `linea1.data.exploratorio` | Validación contra el diccionario, descriptivos, perfil horario, mortalidad cruda | implementado |
| `linea1.features.m10` | M10 por persona | por crear (U03) |
| `linea1.features.resiliencia` | Serie por persona, ajuste AR(1), φ y τ | por crear (U05) |
| `linea1.features.edad_biologica` | PhenoAge sin PCR y KDM | por crear (U06) |
| `linea1.models.*` | Un módulo por peldaño M0 a M5 con interfaz común | por crear (U07) |
| `linea1.evaluation.*` | Métricas, calibración, comparación con el modelo base, SHAP | por crear (U08) |

## Contratos de datos

### `data/processed/cohorte_paso1.parquet` (U01, implementado)

Una fila por participante. Columnas: `SEQN`, `CICLO` (G o H), `DIAS_VALIDOS`, `ELIGSTAT`, `MORTSTAT`,
`UCOD_LEADING`, `PERMTH_INT`, `PERMTH_EXM`, `RIAGENDR`, `RIDAGEYR`, `RIDRETH3`, `DMDEDUC2`,
`INDFMPIR`, `WTMEC2YR`, `SDMVPSU`, `SDMVSTRA`.

### `data/processed/metricas_persona_paso2.parquet` (U02, implementado)

Columnas de la cohorte más: `mims_dia_media`, `mims_dia_de`, `mims_dia_cv`, `vigilia_min_media`,
`sueno_min_media`, `no_uso_min_media`, `dias_finde_validos`, `ESTADO`, `GRUPO_EDAD`, `TERCIL_MIMS`,
`AÑOS_SEGUIMIENTO`, `horas_registradas`, `horas_completas`, `horas_en_dias_validos`,
`racha_max_horas_completas`.

Estas métricas son descriptivas. No son covariables del análisis principal salvo que una spec lo
indique.

### `data/processed/caracteristicas.parquet` (previsto)

Una fila por participante de la cohorte. Columnas previstas: `SEQN`, `M10`, `PHI`, `TAU`,
`TAU_MOTIVO_NO_ESTIMABLE`, `PHENOAGE_SIN_PCR`, `KDM`. Cada unidad que agregue columnas actualiza esta
sección.

### Interfaz común de modelos (prevista, U07)

Cada peldaño expone:

- `ajustar(entrenamiento: pd.DataFrame, config: dict) -> objeto_ajustado`
- `predecir_riesgo(objeto_ajustado, prueba: pd.DataFrame) -> pd.Series` (mayor valor = mayor riesgo)
- `predecir_supervivencia(objeto_ajustado, prueba: pd.DataFrame, tiempos: list[float]) -> pd.DataFrame`

Así la evaluación trata igual a Cox, RSF y DeepSurv.

## Convenciones

- Tiempo del modelo: `PERMTH_EXM` en meses; evento: `MORTSTAT == 1`.
- Identificador: `SEQN` como entero de 64 bits.
- Peso de cuatro años: `WTMEC2YR / 2` (uso en modelos según DA-06).
- Edad truncada: `RIDAGEYR = 80` significa 80 o más.
