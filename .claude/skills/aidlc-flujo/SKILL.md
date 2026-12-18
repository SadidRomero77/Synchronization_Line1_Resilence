---
name: aidlc-flujo
description: Orienta una sesión dentro del ciclo AI-DLC de la Línea 1. Lee el estado, identifica la fase, la unidad y el gate pendientes, y propone el único paso siguiente sin ejecutarlo.
when_to_use: Al iniciar una sesión, cuando el investigador pregunta en qué va el proyecto o qué sigue, o antes de empezar cualquier trabajo que no esté claro a qué unidad pertenece.
argument-hint: "[unidad opcional, por ejemplo U05]"
allowed-tools: Read Grep Glob
---

# Flujo AI-DLC de la Línea 1

Objetivo: que cada sesión sepa dónde está el proyecto y proponga un solo paso, sin adelantarse.

## Procedimiento

1. Lee, en este orden:
   - `aidlc/estado.md`
   - `aidlc/auditoria.md` (últimas 10 líneas)
   - `specs/constitucion.md`
   - la spec de la unidad activa en `specs/unidades/` (o la de `$ARGUMENTS` si se indicó)
   - `specs/decisiones-abiertas.md`
2. Determina:
   - **Fase**: Inception, Construction u Operations (definiciones en `aidlc/proceso.md`).
   - **Gate pendiente**: G1 a G6.
   - **Bloqueos**: decisiones abiertas que la unidad requiere y siguen abiertas.
3. Comprueba coherencia. Si `aidlc/estado.md` contradice la cabecera de una unidad o la auditoría,
   repórtalo y no avances hasta que el investigador diga cuál es correcto.
4. Responde al investigador con este formato, en español y sin relleno:

```
Fase: ...
Unidad activa: UXX, estado ...
Gate pendiente: GX, condición ...
Bloqueos: DA-XX (qué falta) | ninguno
Siguiente paso propuesto: una sola acción, con la skill o el subagente que corresponde
Qué necesito de ti: la aprobación o el dato concreto
```

5. Espera la respuesta. No ejecutes el paso propuesto en la misma respuesta.

## Cómo elegir el siguiente paso

| Situación | Paso |
|---|---|
| Unidad en `borrador` con decisiones abiertas | Preparar las opciones de cada DA con `registrar-decision` |
| Unidad en `borrador` sin decisiones abiertas | Completar la spec con `especificar-unidad` |
| Unidad `aprobada` o `en construcción` | Siguiente bolt sin marcar, con `implementar-bolt` |
| Unidad `construida` | Pedir al investigador que corra el script con datos reales y reporte las cifras (G4) |
| Preregistro no aprobado y la tarea toca τ frente a mortalidad | Detenerse: solo se permite calcular τ como característica |

## Reglas

- Una aprobación solo cuenta si el investigador la da de forma explícita; regístrala en
  `aidlc/auditoria.md` con fecha antes de cambiar estados.
- No cambies `aidlc/estado.md` sin una aprobación o una entrega que lo justifique.
