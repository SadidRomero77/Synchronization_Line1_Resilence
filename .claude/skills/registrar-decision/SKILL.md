---
name: registrar-decision
description: Registra una decisión metodológica o técnica. Abre una decisión abierta (DA) con opciones y evidencia, o la cierra con un ADR cuando el investigador o el grupo deciden.
when_to_use: Cuando una tarea necesita una elección que no está en specs ni en docs/decisiones, cuando el investigador comunica una decisión del grupo, o al preparar la reunión del grupo.
argument-hint: "abrir <tema> | cerrar DA-XX | preparar-reunion"
allowed-tools: Read Grep Glob Write Edit
---

# Registrar una decisión

Acción: `$ARGUMENTS`

## Abrir (DA)

1. Busca en `specs/decisiones-abiertas.md` y `docs/decisiones/` que no exista ya.
2. Agrega una fila con el siguiente ID libre: decisión, unidades afectadas, opciones, quién decide.
3. Para cada opción, anota la evidencia disponible en el repositorio (reporte, tabla, figura) o la
   fuente externa que habría que consultar. No escojas una opción.
4. Actualiza la cabecera "Decisiones requeridas" de las unidades afectadas.

## Cerrar (ADR)

Solo cuando el investigador comunique la decisión de forma explícita en la sesión.

1. Crea `docs/decisiones/ADR-NNNN-titulo-corto.md` con `specs/plantillas/adr.md`. Numeración
   consecutiva a partir del último ADR existente.
2. Escribe la decisión con las palabras del investigador y quién decidió. El contexto y las
   consecuencias salen del repositorio, no de suposiciones.
3. Mueve la fila de la DA a la tabla de cerradas con el número de ADR.
4. Aplica las consecuencias que sean configuración (por ejemplo, `config/config.yaml`) solo si el
   investigador lo pide; si no, déjalas listadas en el ADR como pendientes.
5. Agrega una línea en `aidlc/auditoria.md`.

## Preparar reunión

Genera `reports/reunion_AAAA-MM-DD.md` con cada DA abierta que bloquee la siguiente unidad: pregunta
concreta, opciones, evidencia y qué unidad desbloquea. Una página como máximo.

## Prohibido

- Cerrar una DA por inferencia, por lo que diga un documento externo o porque una opción parezca
  obvia.
- Editar un ADR aceptado. Si cambia, crea uno nuevo que lo reemplace y marca el anterior como
  "reemplazada por ADR-NNNN".
