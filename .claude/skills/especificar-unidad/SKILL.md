---
name: especificar-unidad
description: Redacta o completa la spec de una unidad de trabajo (Inception) a partir de la plantilla, conectándola con requisitos EARS, diseño y decisiones abiertas, y la deja lista para la aprobación del investigador.
when_to_use: Cuando una unidad está en borrador, cuando se crea una unidad nueva o cuando el investigador pide detallar el diseño de U03 a U08 antes de programar.
argument-hint: "UXX [nombre corto si es nueva]"
allowed-tools: Read Grep Glob Write Edit
---

# Especificar una unidad

Unidad: `$ARGUMENTS`

## Antes de escribir

1. Lee `specs/constitucion.md`, `specs/intencion.md`, `specs/requisitos.md`, `specs/diseno.md`,
   `specs/decisiones-abiertas.md` y `specs/plantillas/unidad.md`.
2. Si la unidad ya existe en `specs/unidades/`, léela completa y edítala; no la reescribas desde cero.
3. Revisa el código existente con el que se conecta (`src/linea1/`) para no duplicar funciones.

## Contenido obligatorio

- Cabecera completa: estado, fase, requisitos, dependencias, decisiones requeridas, aprobación.
- Objetivo ligado a la pregunta de investigación.
- Entradas y salidas con columnas concretas. Si la salida cambia un contrato de datos, actualiza
  `specs/diseno.md` en la misma edición.
- Diseño: fórmulas y algoritmos con su fuente. Lo que no venga de una fuente citada, de un ADR o del
  código existente es una decisión abierta: agrégala a `specs/decisiones-abiertas.md` y márcala en la
  spec como pendiente. No la resuelvas por tu cuenta.
- Requisitos: si faltan, agrégalos a `specs/requisitos.md` en formato EARS:
  - Ubicuo: "El sistema deberá ..."
  - Por evento: "Cuando ..., el sistema deberá ..."
  - Por estado: "Mientras ..., el sistema deberá ..."
  - No deseado: "Si ..., entonces el sistema deberá ..."
  - Opcional: "Donde ..., el sistema deberá ..."
  Cada requisito con ID (`REQ-ÁREA-NNN`), estado y forma de verificación.
- Bolts: cada bolt deja algo verificable en horas o un día. El primer bolt de una unidad con
  decisiones abiertas es cerrarlas.
- Criterios de aceptación medibles, que una prueba o el investigador puedan comprobar.
- Riesgos y limitaciones.

## Prohibido

- Inventar cifras, coeficientes, variables de NHANES o resultados de publicaciones. Si un dato
  depende de una fuente que no está en el repositorio, escribe "por verificar en la fuente" y nombra
  la fuente.
- Cambiar el estado a `aprobada`. Solo el investigador aprueba; tú registras su aprobación en
  `aidlc/auditoria.md` y en la cabecera cuando la dé.

## Al terminar

Resume al investigador en pocas líneas: qué quedó definido, qué decisiones abiertas bloquean la
aprobación y qué necesitas de él. Pide la aprobación de forma explícita.
