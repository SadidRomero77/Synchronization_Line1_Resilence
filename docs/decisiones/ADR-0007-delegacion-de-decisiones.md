# ADR-0007. Delegación de decisiones y commits en Claude como líder del proyecto

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-19 |
| Decide | Sadid |
| Cierra | — |
| Unidades afectadas | Todas |

## Contexto

El 19 de diciembre de 2026 el investigador pidió a Claude actuar como líder del proyecto: tomar las
decisiones que considere viables, revisar fuentes y datos, iterar hasta una solución válida,
documentar todo y hacer commits periódicos, sin preguntar las decisiones.

## Decisión

Mientras esta delegación esté vigente:

1. Claude cierra decisiones abiertas con ADR firmados como «Claude como líder, por delegación de
   Sadid (ADR-0007)» y registra cada cierre en `aidlc/auditoria.md`.
2. Claude hace commits periódicos en una rama de trabajo (`lider/...`), nunca reescribe la historia de
   `main` y deja la integración a `main` como pull request revisable.
3. La constitución se mantiene. En particular C3.1: el preregistro (U04) se escribe y se versiona en un
   commit **antes** de calcular con datos reales el resultado de τ frente a M10 y PhenoAge. El hash de
   ese commit es la constancia de preregistro.
4. Ninguna decisión se toma mirando su efecto sobre el resultado principal (C3.5).

## Consecuencias

- Las reglas «no hagas commit» y «espera aprobación» de `CLAUDE.md` quedan suspendidas en lo que
  cubre esta delegación; el resto de las reglas sigue igual.
- El investigador puede revocar la delegación o revertir cualquier ADR en cualquier momento.
