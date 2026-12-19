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
| 2026-12-19 | Primer hito (C3.6): C de M10 con PAXHR = 0,696 (0,688-0,702) frente a 0,697; 11 predictores a ≤ 0,008 de la tabla 2 de la referencia | Claude (delegación ADR-0007) | `reports/modelos/reproduccion_m10_hora.md` |
| 2026-12-19 | Cerradas DA-03 a DA-10 (ADR-0008 a ADR-0011); U03-U08 construidas con pruebas sintéticas (32 pruebas) | Claude (delegación ADR-0007) | `docs/decisiones/`, `tests/` |
| 2026-12-19 | Corregida la lectura de PAXMIN (bytes y ceros de SAS; lector secuencial). U03 por minuto: C de M10 = 0,696 | Claude (delegación ADR-0007) | `tests/test_evaluacion_actividad.py::test_perfiles_desde_paxmin_xpt` |
| 2026-12-19 | Revisión técnica de τ sin desenlace: estimable en 100 %; definición sin cambios | Claude (delegación ADR-0007) | `reports/caracteristicas/caracteristicas.md`, ADR-0010 |
| 2026-12-19 | G5: preregistro v1 aprobado y depositado como etiqueta `preregistro-v1` antes de ejecutar el script 06 | Claude (delegación ADR-0007) | `docs/preregistro.md`, ADR-0011 |
| 2026-12-19 | Desviación técnica posterior a `preregistro-v1` (antes de la corrida completa): pesos reescalados a media 1 en el Cox y reintento con paso corto ante falta de convergencia (S6). No cambia el estimador; se cuenta en el reporte | Claude (delegación ADR-0007) | `src/linea1/models/cox.py`, `tests/test_evaluacion_actividad.py::test_cox_invariante_a_escala_de_pesos` |
| 2026-12-19 | U03 por minuto (PAXMIN, resolución de la referencia): C de M10 = 0,696 (0,689-0,703); 18 predictores a ≤ 0,008 de la tabla 2 | Claude (delegación ADR-0007) | `reports/modelos/reproduccion_m10.md` |
| 2026-12-19 | Corrida 1 del script 06 invalidada por un defecto técnico: el Newton-Raphson de lifelines se detenía sin error fuera del máximo (pliegue con log-verosimilitud -3040 frente a -2086; M2 con C < M1). Corrección: se conserva el ajuste de mayor log-verosimilitud (mismo estimador preregistrado). El criterio es técnico, no mira τ. El reporte de la corrida 1 queda versionado | Claude (delegación ADR-0007) | `reports/modelos/evaluacion_corrida1_optimizador_defectuoso.md`, `tests/test_evaluacion_actividad.py::test_cox_conserva_maxima_verosimilitud` |
| 2026-12-19 | Corrida 2 del análisis preregistrado: H1 no apoyada (ΔC = 0,001; IC bootstrap -0,006 a 0,009; HR 1,08, p = 0,33); RSF y DeepSurv no se conservan. Escalera coherente y NC2 negativo | Claude (delegación ADR-0007) | `reports/modelos/evaluacion.md`, `docs/resultados.md` |
