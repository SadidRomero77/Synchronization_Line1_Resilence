---
name: pruebas-sinteticas
description: Escribe pruebas pytest con datos sintéticos que imitan el formato de NHANES y de la mortalidad vinculada, con resultados conocidos de antemano, para verificar código de la Línea 1 sin descargar datos reales.
when_to_use: Antes de escribir cualquier función nueva en src/linea1, al implementar un bolt o cuando el verificador detecta código sin prueba.
allowed-tools: Read Grep Glob Write Edit Bash(pytest *) Bash(python -m pytest *)
---

# Pruebas con datos sintéticos

Las pruebas nunca descargan ni leen datos reales. Construyen archivos pequeños con el mismo formato
del CDC y un resultado que se conoce antes de correr el código.

## Infraestructura existente (reutilízala)

En `tests/test_paso1.py`:

- `crear_datos(dir_raw, rng)`: escribe DEMO, PAXHD, PAXDAY, PAXHR y mortalidad de 2 ciclos × 40
  personas y devuelve la verdad conocida por SEQN (elegibilidad, muerte, seguimiento).
- `linea_mortalidad(...)`: arma una línea de 48 caracteres del archivo de ancho fijo.
- `config_temporal(tmp_path)`: copia `config/config.yaml` con rutas dentro de `tmp_path`.

En `tests/test_exploratorio.py`:

- `completar_acelerometro(dir_raw, rng)`: agrega PAXHR con horas y MIMS coherentes.
- `hms(segundos)`: formatea PAXMSTD como texto hh:mm:ss.

Importa estas funciones (`from test_paso1 import crear_datos, config_temporal`) en lugar de duplicar.

## Reglas

1. **Verdad conocida**: el valor esperado se calcula a mano o se fija al construir los datos, nunca
   copiando la salida del código bajo prueba.
2. **Formato real**: XPT con `pyreadstat.write_xport(..., file_format_version=5)`, SEQN como flotante,
   nombres de tabla como los del CDC, mortalidad de ancho fijo con `linea_mortalidad`.
3. **Casos borde explícitos**: persona sin acelerómetro, inelegible para mortalidad, días parciales,
   valores especiales del diccionario, series demasiado cortas.
4. **Aleatoriedad controlada**: `np.random.default_rng(semilla_fija)`.
5. **Tolerancias justificadas**: en estimadores estadísticos (por ejemplo φ de AR(1)), fija la
   tolerancia según el tamaño de la serie simulada y escríbela en la prueba con un comentario.
6. **Rapidez**: cada prueba en segundos; nada de millones de filas.
7. **Sin advertencias**: la suite debe pasar con `pytest -W error::FutureWarning`.

## Patrones por tipo de función

| Función | Prueba |
|---|---|
| Lectura o limpieza | Archivo sintético con valores especiales; comparar columna a columna |
| Regla de cohorte | Personas construidas para caer en cada paso del embudo; contar |
| Característica (M10, τ, PhenoAge) | Entrada pequeña con resultado calculado a mano o simulado con parámetro conocido |
| Modelo | Datos simulados con efecto conocido; comprobar dirección y orden de magnitud, y que la semilla fija reproduce |
| Métrica | Caso de 4 a 6 sujetos calculado a mano |
| Script completo | `subprocess.run([sys.executable, "scripts/...", "--config", ruta])` sobre `config_temporal`; comprobar archivos de salida |

## Al terminar

Corre `pytest -q` y reporta el número de pruebas que pasan. Si una prueba falla por un error del
código, corrige el código, no la prueba.
