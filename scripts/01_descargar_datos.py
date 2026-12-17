"""Paso 1a: descarga de NHANES 2011-2014 y mortalidad vinculada desde las fuentes del CDC.

Uso:
    python scripts/01_descargar_datos.py            # archivos de resumen (unos 300 MB)
    python scripts/01_descargar_datos.py --minuto   # agrega minuto a minuto (unos 16 GB más)
"""

from linea1.data.descarga import main

if __name__ == "__main__":
    main()
