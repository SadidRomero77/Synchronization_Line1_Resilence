"""Carga de la configuración del proyecto."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

RAIZ = Path(__file__).resolve().parents[2]
CONFIG_POR_DEFECTO = RAIZ / "config" / "config.yaml"


def cargar_config(ruta: Path | str | None = None) -> dict[str, Any]:
    """Lee el YAML de configuración y convierte las rutas en absolutas respecto a la raíz."""
    ruta = Path(ruta) if ruta else CONFIG_POR_DEFECTO
    with open(ruta, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    cfg["rutas"] = {k: (RAIZ / v).resolve() for k, v in cfg["rutas"].items()}
    return cfg
