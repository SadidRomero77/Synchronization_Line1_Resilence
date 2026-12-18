# ADR-0001. Datos fuera del repositorio

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-17 |
| Decide | Sadid, al aprobar la subida del paso 1 |
| Cierra | — |
| Unidades afectadas | U01 y todas las siguientes |

## Contexto

Los archivos de NHANES y de mortalidad vinculada son públicos y se descargan de fuentes oficiales.
PAXMIN ocupa 7,6 GB (ciclo G) y 8,7 GB (ciclo H), por encima de lo que un repositorio Git maneja bien.

## Opciones consideradas

1. Versionar los datos (Git LFS o similar): copia exacta, pero costo de almacenamiento y redistribución
   de archivos que ya tienen una fuente oficial.
2. No versionarlos y regenerarlos con un script desde las URLs oficiales, con manifiesto de tamaño y
   SHA-256.

## Decisión

Opción 2. `data/` está en `.gitignore`; `scripts/01_descargar_datos.py` descarga y escribe
`data/raw/manifest.json`.

## Consecuencias

- Reproducir exige correr la descarga. El manifiesto permite detectar si el CDC cambió un archivo.
- Ninguna sesión de Claude Code debe agregar datos al repositorio ni pedir que se versionen.
