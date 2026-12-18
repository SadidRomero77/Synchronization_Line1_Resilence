# Constitución del proyecto

Principios que toda spec, todo bolt y todo agente deben cumplir. Una tarea que entre en conflicto con
alguno se detiene y se escala al investigador. Cambiar esta constitución requiere aprobación explícita
registrada en `aidlc/auditoria.md`.

## C1. Reproducibilidad

1. Todo resultado se obtiene ejecutando scripts del repositorio sobre archivos oficiales descargados
   con `scripts/01_descargar_datos.py`. El manifiesto `data/raw/manifest.json` guarda la URL y el
   SHA-256 de cada archivo.
2. Los criterios de cohorte, rutas y parámetros viven en `config/config.yaml`. Un cambio de criterio
   es un cambio de configuración, no de código.
3. Toda aleatoriedad (partición, validación cruzada, bootstrap, inicialización de redes) usa una
   semilla declarada en la configuración.
4. Las versiones de las dependencias se fijan en `pyproject.toml` antes de producir resultados
   reportables.

## C2. Trazabilidad

1. Cada requisito tiene un identificador (`REQ-...`) en `specs/requisitos.md`. Cada unidad declara
   qué requisitos cubre y cada prueba indica en su docstring el requisito que verifica.
2. Ninguna cifra entra a un reporte, presentación o manuscrito si no sale de un archivo generado por
   un script del repositorio. El reporte nombra el script y el archivo de origen.
3. Cada decisión metodológica se registra como ADR en `docs/decisiones/` y cada aprobación humana en
   `aidlc/auditoria.md`.

## C3. Integridad del análisis

1. La hipótesis principal (τ añade capacidad predictiva sobre M10 y PhenoAge sin PCR) se preregistra
   antes de calcular su resultado con datos reales. El preregistro incluye el modelo, las covariables,
   las métricas, el criterio de decisión y los controles negativos.
2. Un resultado nulo o en dirección contraria es un resultado válido y se reporta igual.
3. Regla de la escalera: un modelo de ML se conserva solo si supera al modelo base en C-index, AUC
   dependiente del tiempo y calibración. Se reportan los tres, también cuando el ML pierde.
4. No hay fuga de información: toda transformación aprendida de los datos (imputación, escalado,
   selección de variables, hiperparámetros) se ajusta solo en la partición de entrenamiento de cada
   pliegue.
5. Ningún umbral, covariable o especificación se elige mirando su efecto sobre el resultado principal.
6. El primer hito es reproducir el C ≈ 0,70 de M10 antes de evaluar τ. Si no se reproduce, se
   documenta la diferencia y se corrige el pipeline antes de avanzar.

## C4. Datos

1. Solo datos públicos de NHANES y del NCHS. No se versionan en el repositorio.
2. Las limitaciones conocidas se declaran en cada reporte: PhenoAge sin PCR (NHANES 2011-2014 no
   publica PCR), RIDAGEYR truncada en 80, mortalidad pública versión 2019.
3. El diseño muestral (pesos, estratos y PSU) se documenta en cada análisis: si se usa o no y por qué.

## C5. Calidad del código

1. Código completo, sin marcadores ni funciones vacías.
2. Cada función nueva tiene prueba con datos sintéticos; `pytest` pasa antes de cualquier entrega.
3. Las pruebas verifican valores conocidos calculados a mano, no solo que el código corre.

## C6. Control humano

1. La IA propone y el investigador decide. Las transiciones de etapa y las decisiones metodológicas
   requieren aprobación explícita.
2. La IA no hace commit ni push, no descarga datos que no estén en `config/config.yaml` y no cambia
   esta constitución por su cuenta.
3. Se avanza un bolt a la vez. Cada entrega explica brevemente qué se hizo y por qué.
