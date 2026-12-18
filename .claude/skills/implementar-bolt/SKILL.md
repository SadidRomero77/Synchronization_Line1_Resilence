---
name: implementar-bolt
description: Ejecuta un bolt de Construction de una unidad aprobada siguiendo el ciclo prueba sintética, código completo, pytest, actualización de specs y auditoría, y se detiene para la revisión del investigador.
when_to_use: Cuando el investigador pide implementar el siguiente bolt de una unidad cuya spec está aprobada.
argument-hint: "UXX [número de bolt]"
disable-model-invocation: true
allowed-tools: Read Grep Glob Write Edit Bash(pytest *) Bash(python -m pytest *) Bash(python -m linea1.*) Bash(git status) Bash(git diff *)
---

# Implementar un bolt

Unidad y bolt: `$ARGUMENTS`

## Precondiciones (si alguna falla, detente y explícalo)

1. La cabecera de la unidad dice `aprobada` o `en construcción`.
2. El bolt está en la lista de la unidad y no está marcado como hecho.
3. Las decisiones que el bolt necesita están cerradas con ADR.
4. Si el bolt relaciona τ con mortalidad, `docs/preregistro.md` está aprobado (gate G5) según
   `aidlc/auditoria.md`.

## Ciclo

1. **Plan corto**: lista los archivos que vas a crear o tocar y las pruebas que vas a escribir.
   Si el plan cambia un contrato de `specs/diseno.md`, dilo antes de seguir.
2. **Prueba primero**: escribe en `tests/` la prueba con datos sintéticos (skill `pruebas-sinteticas`).
   La prueba compara contra un valor conocido de antemano, no contra lo que devuelva el código.
3. **Código completo** en `src/linea1/` siguiendo `CLAUDE.md`: español, sin marcadores ni `TODO`,
   rutas y umbrales desde `config/config.yaml`, nombres de variables del CDC.
4. **Punto de entrada**: si el bolt produce salidas, agrega o extiende un script numerado en
   `scripts/` que solo llame a `main()`.
5. **Ejecuta** `pytest -q`. Corrige hasta que pase. No desactives ni relajes pruebas para que pasen.
6. **Actualiza**:
   - casillas del bolt y desviaciones en la spec de la unidad; estado `en construcción` o `construida`
   - `specs/requisitos.md` (estado y verificación) y `specs/diseno.md` si cambió algo
   - `README.md` si hay un comando nuevo
   - `docs/diccionario_variables.md` con `python -m linea1.data.diccionario` si cambió el diccionario
7. **Registra** una línea en `aidlc/auditoria.md` y actualiza `aidlc/estado.md`.
8. **Entrega** y detente. Formato:

```
Qué se hizo: ...
Por qué: ...
Cómo probarlo: comandos exactos
Qué cambió: lista de archivos
Pendiente para ti: correr con datos reales / revisar / aprobar
```

## Reglas

- Un bolt por invocación. No empieces el siguiente.
- No hagas `git commit` ni `git push`.
- No corras descargas ni scripts sobre datos reales sin que el investigador lo pida.
- Si encuentras un error en código de bolts anteriores, repórtalo; corrígelo solo si es necesario
  para este bolt y dilo en la entrega.
