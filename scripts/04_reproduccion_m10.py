"""U03: reproducción del C de M10 de la referencia (primer hito).

Uso:
    python scripts/04_reproduccion_m10.py              # con PAXHR (verificación rápida)
    python scripts/04_reproduccion_m10.py --minuto     # con PAXMIN, como la referencia
"""

from linea1.models.reproduccion_m10 import main

if __name__ == "__main__":
    main()
