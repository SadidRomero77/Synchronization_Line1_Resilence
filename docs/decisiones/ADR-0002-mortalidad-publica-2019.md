# ADR-0002. Mortalidad pública vinculada, versión 2019

| Campo | Valor |
|---|---|
| Estado | aceptada |
| Fecha | 2026-12-17 |
| Decide | Sadid, al aprobar la subida del paso 1 |
| Cierra | — |
| Unidades afectadas | U01, U03, U07, U08 |

## Contexto

El desenlace es la mortalidad por todas las causas del archivo de mortalidad vinculada del NCHS. La
versión pública disponible para los ciclos 2011-2012 y 2013-2014 tiene seguimiento hasta el 31 de
diciembre de 2019. La vinculación posterior (2022) se distribuye como archivo de uso restringido.

## Opciones consideradas

1. Archivo público 2019: acceso inmediato, seguimiento más corto.
2. Archivo restringido: más seguimiento, pero requiere solicitud de acceso y trabajo en un centro de
   datos de investigación.

## Decisión

Opción 1. Las URLs están en `config/config.yaml` (`fuentes.mortalidad`).

## Consecuencias

- El seguimiento termina en 2019; se declara como limitación (constitución, C4).
- Si la referencia del C = 0,697 usó otra versión del seguimiento, la diferencia se documenta en U03.
