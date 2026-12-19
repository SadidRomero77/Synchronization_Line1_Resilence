# Línea 1 (Synchronisation): resiliencia fisiológica y mortalidad en NHANES 2011-2014

Este archivo lo lee Claude Code al iniciar cada sesión. Define el proyecto, el método de trabajo
y las reglas que no se negocian. El detalle vive en `specs/` y en `aidlc/`.

## Pregunta de investigación

¿La resiliencia fisiológica, medida como el tiempo de recuperación τ de la actividad registrada con
acelerómetro (tiempo característico de un proceso AR(1)), predice mortalidad por encima de la
actividad promedio de las 10 horas más activas (M10, C = 0,697 en la referencia) y de PhenoAge?

- Datos: NHANES 2011-2012 (G) y 2013-2014 (H), acelerómetro de muñeca en MIMS, y archivo público de
  mortalidad vinculada del NCHS (versión 2019). Cohorte de referencia: 3653 participantes de 50 a 80
  años, 416 muertes. Referencia: Leroux et al., MSSE 2024 (ADR-0006); cohorte reproducida
  exactamente con edad 50-79 y accidentes censurados (ADR-0005).
- Método: escalera de modelos M0 a M5. Modelos base estadísticos y físicos (Cox, AR(1), PhenoAge sin
  PCR, KDM) y modelos de ML (Random Survival Forest, DeepSurv) con SHAP. Un modelo de ML se conserva
  solo si supera al modelo base en C-index, AUC dependiente del tiempo y calibración.
- Primer hito aprobado: reproducir el C ≈ 0,70 de M10 con el pipeline antes de probar nada nuevo.

## Antes de trabajar, lee en este orden

1. `aidlc/estado.md`: fase, unidad y bolt actuales, y el siguiente paso aprobado.
2. `specs/constitucion.md`: principios que ninguna tarea puede violar.
3. La spec de la unidad activa en `specs/unidades/`.
4. `specs/decisiones-abiertas.md` si la tarea toca algo que todavía no está decidido.

No empieces a escribir código si la unidad activa no tiene su spec aprobada (estado `aprobada` en la
cabecera). Si falta, usa la skill `especificar-unidad`.

## Método de trabajo: AI-DLC guiado por specs

El proyecto sigue el ciclo AI-DLC (Inception, Construction, Operations) adaptado a un proyecto de
investigación. El proceso completo está en `aidlc/proceso.md`. Resumen:

- **Inception**: intención, requisitos (formato EARS) y diseño lógico. Artefactos en `specs/`.
- **Construction**: cada unidad de trabajo se divide en bolts (ciclos cortos de horas o días). Cada
  bolt: pruebas con datos sintéticos, código completo, ejecución, actualización de la spec.
- **Operations**: ejecución sobre los datos reales en el equipo del investigador, reportes y
  preregistro. Los resultados con datos reales los corre y confirma el investigador.
- **Gates humanos**: la IA propone, pregunta y espera aprobación antes de pasar de etapa. Cada
  aprobación queda en `aidlc/auditoria.md` con fecha y quién aprobó.
- **Un paso a la vez**: se entrega un bolt, el investigador lo prueba y confirma, y solo entonces se
  avanza. Cada entrega lleva una explicación breve de qué se hizo y por qué.

Skills del proyecto (`.claude/skills/`): `aidlc-flujo`, `especificar-unidad`, `implementar-bolt`,
`registrar-decision`, `nhanes-datos`, `analisis-supervivencia`, `pruebas-sinteticas`.
Subagentes (`.claude/agents/`): `arquitecto-specs`, `ingeniero-datos`, `modelador-supervivencia`,
`verificador-pruebas`, `revisor-metodologico`.

## Comandos

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e ".[dev]"                               # obligatorio: el paquete ubica config/ desde la raíz
pytest                                                # pruebas con datos sintéticos, no descargan nada
python scripts/01_descargar_datos.py                  # DEMO, PAXHD, PAXDAY, PAXHR y mortalidad (~300 MB)
python scripts/01_descargar_datos.py --minuto         # agrega PAXMIN (7,6 GB + 8,7 GB)
python scripts/02_revision_inicial.py                 # paso 1: inventario, embudo, sensibilidad
python scripts/03_analisis_exploratorio.py            # paso 2: exploratorio con figuras
python scripts/04_reproduccion_m10.py                 # U03 con PAXHR (rápido)
python scripts/04_reproduccion_m10.py --minuto        # U03 con PAXMIN; guarda perfiles por minuto
python scripts/05_caracteristicas.py                  # U05-U06: τ, PhenoAge, KDM (sin desenlace)
python scripts/06_analisis_principal.py               # U07-U08: análisis preregistrado (horas)
python -m linea1.data.diccionario > docs/diccionario_variables.md
```

## Estructura

```
config/config.yaml        única fuente de URLs y criterios de cohorte
src/linea1/config.py      carga la configuración y vuelve absolutas las rutas
src/linea1/data/          descarga, lectura, revisión (paso 1), diccionario y exploratorio (paso 2)
src/linea1/features/      M10 (actividad.py), τ (resiliencia.py), PhenoAge y KDM (edad_biologica.py)
src/linea1/models/        Cox, RSF y DeepSurv (cox.py, ml.py), escalera M0-M5, análisis principal
src/linea1/evaluation/    concordancia ponderada, AUC dependiente del tiempo, calibración, Brier
scripts/                  puntos de entrada numerados en orden de ejecución
tests/                    pruebas con datos sintéticos
reports/                  salidas; los .md y .png se versionan, los .csv no
docs/                     diccionario de variables y decisiones (docs/decisiones/ADR-*.md)
specs/                    constitución, intención, requisitos, diseño, unidades
aidlc/                    proceso, estado del ciclo y auditoría de aprobaciones
```

## Reglas de código

- Python 3.11 o superior. Dependencias declaradas en `pyproject.toml`; no instales nada que no esté
  ahí sin proponerlo primero.
- Código y comentarios en español, nombres de variables de NHANES tal como los publica el CDC.
- Código completo: nada de marcadores, `TODO` sin resolver ni funciones vacías.
- Toda lógica reutilizable va en `src/linea1/`; `scripts/` solo llama a `main()`.
- Rutas y criterios salen de `config/config.yaml`. No escribas rutas ni umbrales en el código.
- Cada función nueva lleva su prueba en `tests/` con datos sintéticos que imitan el formato del CDC
  (skill `pruebas-sinteticas`). `pytest` debe pasar antes de entregar.
- Figuras con matplotlib, fondo blanco, sin azul; paleta validada en `src/linea1/data/exploratorio.py`.

## Reglas que no se negocian

- Los datos de NHANES y de mortalidad no se versionan (`data/` está en `.gitignore`).
- No hagas `git commit` ni `git push`: el investigador revisa y hace el commit. Excepción vigente desde
  el 2026-12-19: ADR-0007 delega en Claude las decisiones y los commits en ramas `lider/...`.
- Ninguna cifra entra a un reporte si no sale de un script del repositorio.
- No se abre el resultado de la hipótesis principal (τ frente a M10 y PhenoAge) antes de que el
  preregistro esté aprobado (ver `specs/unidades/U04-preregistro.md`).
- Si una decisión metodológica no está en `specs/` ni en `docs/decisiones/`, no la tomes: proponla
  con la skill `registrar-decision` y espera aprobación.

## Estado

Ver `aidlc/estado.md`. No dupliques el estado aquí.
