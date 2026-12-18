# Proceso AI-DLC adaptado a la Línea 1

AI-DLC (AI-Driven Development Life Cycle) organiza el trabajo en tres fases. La IA propone y ejecuta;
el investigador decide en cada gate. Todo artefacto queda en el repositorio para que una sesión
nueva de Claude Code pueda continuar sin contexto previo.

## Fases

| Fase | Qué se hace | Artefactos | Quién aprueba |
|---|---|---|---|
| Inception | Intención, requisitos EARS, diseño lógico, división en unidades, decisiones abiertas | `specs/intencion.md`, `specs/requisitos.md`, `specs/diseno.md`, `specs/unidades/*.md`, `specs/decisiones-abiertas.md` | Investigador; grupo para decisiones metodológicas |
| Construction | Bolts: pruebas sintéticas, código, ejecución sintética, actualización de specs | `src/`, `tests/`, `scripts/`, specs actualizadas | Investigador, al revisar el bolt |
| Operations | Ejecución con datos reales en el equipo del investigador, reportes, preregistro, publicación | `reports/`, `docs/preregistro.md`, commits | Investigador; grupo para preregistro y resultados |

Esta es una investigación, no un servicio en producción: Operations significa correr el pipeline con
los datos reales, verificar cifras y comunicar resultados.

## Etapas de Inception

1. **Detección del espacio de trabajo**: leer `aidlc/estado.md`, el código existente y las specs.
2. **Análisis de requisitos**: agregar o ajustar requisitos EARS con su verificación.
3. **Diseño lógico**: módulos, contratos de datos e interfaces en `specs/diseno.md`.
4. **Generación de unidades**: una spec por unidad con la plantilla `specs/plantillas/unidad.md`.
5. **Planeación de bolts**: lista de bolts por unidad con criterios verificables.

La profundidad es adaptativa: un cambio pequeño dentro de una unidad aprobada no requiere pasar por
todas las etapas; una unidad nueva sí.

## Construction: el bolt

Un bolt es un ciclo corto (horas o un día) que deja algo verificable. Pasos, en orden:

1. Confirmar que la unidad está `aprobada` y que el bolt está en su lista.
2. Escribir la prueba con datos sintéticos (skill `pruebas-sinteticas`).
3. Escribir el código completo en `src/linea1/`.
4. Correr `pytest`. Si algo falla, corregir antes de seguir.
5. Actualizar la spec de la unidad (casillas, desviaciones), `specs/diseno.md` si cambió un contrato
   y `specs/requisitos.md` si cambió un estado.
6. Registrar el bolt en `aidlc/auditoria.md` y actualizar `aidlc/estado.md`.
7. Entregar al investigador: qué se hizo, por qué, cómo probarlo, qué queda pendiente. Detenerse.

## Gates

| Gate | Condición para pasar | Registro |
|---|---|---|
| G1 Intención aprobada | `specs/intencion.md` revisada por el investigador | auditoría |
| G2 Unidad aprobada | Spec completa, decisiones requeridas cerradas con ADR | cabecera de la unidad y auditoría |
| G3 Bolt aceptado | `pytest` pasa y el investigador confirma | auditoría |
| G4 Validación con datos reales | El investigador corre el script y confirma las cifras | auditoría y estado de la unidad |
| G5 Preregistro aprobado | `docs/preregistro.md` aprobado por el grupo y depositado | auditoría; habilita el análisis principal |
| G6 Resultado aceptado | Reporte revisado por el grupo | auditoría |

Ningún gate se da por aprobado por inferencia. Una aprobación cuenta solo si el investigador la da
de forma explícita en la sesión y queda escrita en la auditoría con fecha.

## Estados de una unidad

`borrador` → `aprobada` → `en construcción` → `construida` → `validada con datos reales`

## Decisiones

- Decisión abierta: fila en `specs/decisiones-abiertas.md` (DA-xx).
- Decisión cerrada: ADR en `docs/decisiones/ADR-xxxx-*.md` con la plantilla `specs/plantillas/adr.md`,
  y la fila se mueve a la tabla de cerradas.
- Skill para ambos casos: `registrar-decision`.

## Roles de los subagentes

| Subagente | Fase | Responsabilidad |
|---|---|---|
| `arquitecto-specs` | Inception | Redactar y mantener specs, requisitos, unidades y ADR propuestos |
| `ingeniero-datos` | Construction | Ingesta, cohorte y características (U01-U03, U05, U06) |
| `modelador-supervivencia` | Construction | Modelos y evaluación (U03, U07, U08) |
| `verificador-pruebas` | Construction | Pruebas sintéticas, `pytest`, consistencia entre spec y código |
| `revisor-metodologico` | Todas | Revisión de solo lectura contra la constitución y el preregistro |

## Rituales

- **Elaboración en grupo (mob elaboration)**: la reunión del grupo cierra decisiones abiertas. Antes,
  se prepara la lista de DA con opciones; después, se registran los ADR.
- **Construcción en pareja**: el investigador y Claude Code trabajan un bolt a la vez; el
  investigador corre lo que requiere datos reales.
