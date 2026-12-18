---
name: nhanes-datos
description: Conocimiento de trabajo sobre los archivos de NHANES 2011-2014 y la mortalidad vinculada que usa la Línea 1, sus peculiaridades de lectura y las reglas para agregar archivos o variables nuevas sin inventarlas.
when_to_use: Al leer, unir o validar archivos de NHANES (DEMO, PAXHD, PAXDAY, PAXHR, PAXMIN, laboratorio) o de mortalidad, al agregar variables al diccionario o cuando un resultado de datos no cuadra.
allowed-tools: Read Grep Glob
---

# Datos de NHANES en la Línea 1

La fuente de verdad del repositorio es:

- `config/config.yaml`: URLs de cada archivo por ciclo y criterios de cohorte.
- `src/linea1/data/diccionario.py`: variables, tipos, dominios y valores especiales.
- `docs/diccionario_variables.md`: la versión legible, generada desde el diccionario.
- `src/linea1/data/lectura.py`: lectores de XPT y de mortalidad.

Si una variable o un código no está en esos archivos, no lo uses de memoria: búscalo en la
documentación del CDC del archivo y ciclo correspondiente y agrégalo al diccionario con su fuente.

## Archivos y uniones

| Archivo | Nivel | Clave | Uso |
|---|---|---|---|
| DEMO_G, DEMO_H | persona | SEQN | edad, sexo, raza, educación, ingreso, pesos y diseño muestral |
| PAXHD_G, PAXHD_H | persona | SEQN | estado del registro de acelerómetro (PAXSTS) |
| PAXDAY_G, PAXDAY_H | persona-día | SEQN, PAXDAYD | minutos de vigilia, sueño, no uso y MIMS por día |
| PAXHR_G, PAXHR_H | persona-hora | SEQN, PAXDAYH | MIMS por hora; la hora de reloj se deriva (ADR-0004) |
| PAXMIN_G, PAXMIN_H | persona-minuto | SEQN, PAXDAYM | MIMS por minuto y predicción vigilia, sueño, no uso; 7-9 GB por archivo |
| Mortalidad 2019 G y H | persona | SEQN (desde PUBLICID) | ELIGSTAT, MORTSTAT, UCOD_LEADING, PERMTH_EXM, PERMTH_INT (ADR-0002) |

Los ciclos G (2011-2012) y H (2013-2014) se apilan; SEQN no se repite entre ciclos.

## Peculiaridades conocidas en este repositorio

- `pyreadstat.read_xport` y `write_xport` necesitan `file_format_version=5` para estos XPT.
- Los XPT de SAS traen ceros como valores de magnitud cercana a 5,4e-79. `limpiar_ceros_sas` los
  convierte en 0; úsalo siempre al leer.
- SEQN llega como flotante; conviértelo a entero antes de unir.
- La mortalidad pública es de ancho fijo; las posiciones están en `COLUMNAS_MORTALIDAD`
  (`lectura.py`). "." significa no aplicable.
- El seguimiento para el modelo de supervivencia es PERMTH_EXM (meses desde el examen), porque el
  acelerómetro se entrega en el examen.
- RIDAGEYR está truncada en 80: los participantes de 80 años o más aparecen como 80.
- PAXMIN no cabe en memoria: léelo por bloques (`perfil_minuto` en `exploratorio.py` muestra cómo).
- MIMS por hora se normaliza a 60 minutos válidos (PAXMTSH / PAXVMH × 60).
- Valores especiales de MIMS (por ejemplo, −0,01 "no calculable" en PAXMIN) se tratan como faltantes;
  están declarados en el diccionario.

## Diseño muestral

DEMO trae WTMEC2YR (peso del examen de 2 años), SDMVPSU y SDMVSTRA. Para combinar dos ciclos, la guía
de análisis de NHANES divide el peso de 2 años entre el número de ciclos. Si los modelos usan o no el
diseño muestral es DA-06; no lo decidas.

## Agregar un archivo nuevo (por ejemplo, laboratorio para U06)

1. Identifica en la documentación del CDC el nombre exacto del archivo por ciclo, sus variables,
   unidades y si es submuestra con peso propio.
2. Agrega las URLs a `config/config.yaml` y las variables a `diccionario.py` con dominio, unidad y
   valores especiales.
3. Regenera `docs/diccionario_variables.md`.
4. Extiende las pruebas sintéticas con el formato nuevo.
5. Registra en la spec de la unidad de dónde salió cada dato.

## Diagnóstico rápido cuando una cifra no cuadra

1. ¿El embudo de `reports/embudo.csv` cambia en el paso esperado?
2. ¿La regla de día válido coincide con la de `config/config.yaml`?
3. ¿Se unió por SEQN entero y se apilaron ambos ciclos?
4. ¿ELIGSTAT = 1 antes de contar muertes?
5. ¿`reports/sensibilidad.csv` muestra otra combinación que sí reproduce 3653 y 416?
