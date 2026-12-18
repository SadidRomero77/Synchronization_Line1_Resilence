"""Paso 2: análisis exploratorio de los datos descargados.

Requiere haber ejecutado antes 01_descargar_datos.py (y, para el perfil minuto a minuto,
01_descargar_datos.py --minuto).

Uso:
    python scripts/03_analisis_exploratorio.py
    python scripts/03_analisis_exploratorio.py --minuto --max-filas-minuto 5000000
"""

from linea1.data.exploratorio import main

if __name__ == "__main__":
    main()
