# Auditoría de aprobaciones y entregas

Registro cronológico. Una línea por evento: fecha, evento, quién, evidencia. Solo se agregan líneas;
las correcciones se escriben como una línea nueva que cita la anterior.

| Fecha | Evento | Quién | Evidencia |
|---|---|---|---|
| 2026-12-15 | Propuesta de la Línea 1 defendida y aprobada para avanzar; siguiente paso: repositorio y revisión de datos | Grupo Synchronisation | Documento de propuesta |
| 2026-12-16 | Paso 1 construido: estructura, descarga, lectura, cohorte, embudo y sensibilidad | Claude, a pedido del investigador | `src/linea1/data/`, `tests/test_paso1.py` |
| 2026-12-17 | Aprobación para subir el paso 1 al repositorio público | Sadid | Commit 2d208c1 en `SadidRomero77/Synchronization_Line1_Resilence` |
| 2026-12-17 | Paso 2 entregado sin commit: diccionario de variables y análisis exploratorio | Claude, a pedido del investigador | Parche y zip del paso 2; 9 pruebas pasan |
| 2026-12-18 | Pedido de arquitectura guiada por specs y AI-DLC para Claude Code | Sadid | Este paquete: `CLAUDE.md`, `specs/`, `aidlc/`, `.claude/` |
| 2026-12-18 | Aprobación para subir el paso 2 y el paquete de specs al repositorio, en dos commits | Sadid | Historial de `main` |
| 2026-12-19 | G4 de U01, primera corrida con datos reales: descarga correcta, cruce DEMO-mortalidad 100 %, cohorte 4270/695 con la configuración inicial (no reproduce) | Claude, en el equipo del investigador | `reports/revision_inicial.md` (versión anterior) |
| 2026-12-19 | Delegación: Claude actúa como líder, decide y hace commits periódicos | Sadid | ADR-0007 |
| 2026-12-19 | DA-02 cerrada: referencia Leroux et al., MSSE 2024 | Claude (delegación ADR-0007) | ADR-0006 |
| 2026-12-19 | DA-01 cerrada: cohorte de la referencia reproducida exactamente, n = 3653 y 416 eventos | Claude (delegación ADR-0007) | ADR-0005, `reports/revision_inicial.md` |
| 2026-12-19 | U01 validada con datos reales (G4) | Claude (delegación ADR-0007) | `reports/revision_inicial.md`, 14 pruebas pasan |
| 2026-12-19 | U02 validada con datos reales (G4); corregidos falsos positivos de dominio (códigos guardados como texto, SDMVPSU = 3); ADR-0004 aceptada | Claude (delegación ADR-0007) | `reports/exploratorio/exploratorio.md`, figura 4 |
