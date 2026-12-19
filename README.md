# Línea 1: resiliencia fisiológica y mortalidad (Synchronisation)

Pregunta: ¿la resiliencia fisiológica, medida como el tiempo de recuperación (τ) de la actividad diaria registrada con acelerómetro, predice la mortalidad por encima de la actividad promedio de las 10 horas más activas y de PhenoAge?

Datos: NHANES 2011-2014 (acelerómetro de muñeca, MIMS) y archivo público de mortalidad vinculada del NCHS (versión 2019). Todos los datos son públicos y no se versionan en este repositorio: se descargan desde las fuentes oficiales con los scripts.

## Estructura

```
linea1-resiliencia/
├── config/config.yaml        URLs oficiales y criterios de la cohorte (único lugar para cambiarlos)
├── data/                     no se versiona (.gitignore)
│   ├── raw/                  archivos del CDC tal como se descargan + manifest.json (SHA-256)
│   ├── interim/              conversión de XPT a Parquet
│   └── processed/            cohorte analítica y variables derivadas
├── src/linea1/               paquete con la lógica reutilizable
│   ├── config.py
│   └── data/                 descarga, lectura, revisión (paso 1), diccionario y exploratorio (paso 2)
├── scripts/                  puntos de entrada numerados en orden de ejecución
├── tests/                    pruebas con datos sintéticos (no descargan nada)
├── reports/                  salidas de la revisión (el .md se versiona; los .csv se regeneran)
├── docs/                     diccionario de variables, preregistro y decisiones (docs/decisiones/ADR-*.md)
├── specs/                    constitución, intención, requisitos EARS, diseño y specs por unidad
├── aidlc/                    proceso AI-DLC, estado del ciclo y auditoría de aprobaciones
├── .claude/                  skills, subagentes y permisos para Claude Code
└── CLAUDE.md                 instrucciones que Claude Code lee al iniciar cada sesión
```

Módulos previstos para los pasos siguientes (se crean cuando se llegue a ellos):

| Carpeta | Contenido |
|---|---|
| `src/linea1/features/` | τ por AR(1), actividad de las 10 horas más activas, PhenoAge sin PCR, KDM |
| `src/linea1/models/` | un módulo por peldaño de la escalera M0 a M5 (Cox, modelos físicos, Random Survival Forest, DeepSurv) |
| `src/linea1/evaluation/` | C-index, AUC dependiente del tiempo, calibración, SHAP |

Regla de la escalera: un modelo de ML se conserva solo si supera al modelo base en C-index, AUC dependiente del tiempo y calibración.

## Trabajo con Claude Code

El proyecto sigue un ciclo AI-DLC guiado por specs. Para retomar en una sesión nueva:

1. Abre Claude Code en la raíz del repositorio; lee `CLAUDE.md` por su cuenta.
2. Escribe `/aidlc-flujo` para ver fase, unidad, gate pendiente y siguiente paso.
3. Para construir, `/implementar-bolt U05 2` (unidad y número de bolt). Solo funciona sobre unidades
   aprobadas.

Detalle del proceso en `aidlc/proceso.md`; estado actual en `aidlc/estado.md`.

## Instalación

Requiere Python 3.11 o superior.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

La instalación en modo editable (`-e`) es necesaria para que el paquete encuentre `config/config.yaml`.

## Paso 1: descarga y revisión inicial

```bash
python scripts/01_descargar_datos.py          # unos 300 MB: DEMO, PAXHD, PAXDAY, PAXHR y mortalidad
python scripts/02_revision_inicial.py         # genera reports/revision_inicial.md y los .csv
```

`01_descargar_datos.py --minuto` agrega los archivos minuto a minuto (PAXMIN_G 7,6 GB y PAXMIN_H 8,7 GB). No hacen falta para el paso 1.

La revisión reporta el inventario de archivos, el cruce de DEMO con mortalidad, el embudo de inclusión, el seguimiento, los faltantes y una tabla de sensibilidad que muestra qué combinación de criterios de día válido se acerca a la cohorte de referencia (n = 3653, muertes = 416).

## Paso 2: análisis exploratorio

```bash
python scripts/03_analisis_exploratorio.py                 # usa los mismos archivos del paso 1
python scripts/03_analisis_exploratorio.py --minuto        # agrega un perfil parcial de PAXMIN (si está descargado)
```

Genera `reports/exploratorio/exploratorio.md` con sus figuras en `reports/exploratorio/figuras/` y tablas en `.csv`:

- Columnas de cada archivo frente al diccionario, y valores o códigos fuera del dominio documentado.
- Uso del acelerómetro según el día de registro (vigilia, sueño, no uso, días válidos, banderas de calidad).
- Características de la cohorte por estado vital.
- Horas disponibles por persona y racha más larga de horas completas (insumo para estimar τ).
- Perfil de MIMS por hora de reloj, derivada de `PAXMSTD + (PAXSSNHP - PAXSSNDP) / 80`.
- Mortalidad: causas, tasas crudas por 1000 personas-año y Kaplan-Meier crudo por tercil de actividad y por edad.

El diccionario de variables está en `docs/diccionario_variables.md`. Se regenera desde el código con:

```bash
python -m linea1.data.diccionario > docs/diccionario_variables.md
```

## Pasos 3 a 5: reproducción de M10, características y análisis preregistrado

```bash
python scripts/01_descargar_datos.py --minuto   # PAXMIN (16 GB); necesario para M10 por minuto y τ
python scripts/04_reproduccion_m10.py           # U03 con PAXHR: C de M10 frente a 0,697
python scripts/04_reproduccion_m10.py --minuto  # U03 con PAXMIN (resolución de la referencia)
python scripts/05_caracteristicas.py            # τ, PhenoAge sin PCR y KDM, sin desenlace
python scripts/06_analisis_principal.py         # escalera M0-M5, H1, controles y sensibilidades
```

Referencia del C = 0,697: Leroux et al., MSSE 2024 (ADR-0006). La cohorte (n = 3653, 416 eventos) se
reproduce exactamente (ADR-0005). El análisis principal sigue `docs/preregistro.md` (ADR-0011).

## Pruebas

```bash
pytest
```

## Fuentes

- Datos de NHANES 2011-2012 y 2013-2014: https://wwwn.cdc.gov/nchs/nhanes/
- Mortalidad vinculada (archivos públicos 2019): https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality/
