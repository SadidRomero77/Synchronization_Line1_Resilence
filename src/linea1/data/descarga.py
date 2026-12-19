"""Descarga de los archivos oficiales de NHANES 2011-2014 y de la mortalidad vinculada.

Cada archivo se guarda tal cual en data/raw/ y se registra en data/raw/manifest.json
con su URL, tamaño, SHA-256 y fecha de descarga, para que la cohorte sea reproducible.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from linea1.config import cargar_config

AGENTE = "linea1-resiliencia/0.1 (descarga de datos publicos NHANES)"
TAM_BLOQUE = 1024 * 1024  # 1 MiB
REINTENTOS = 4


def sha256_archivo(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(TAM_BLOQUE), b""):
            h.update(bloque)
    return h.hexdigest()


def tamano_remoto(url: str) -> int | None:
    """Consulta el tamaño del archivo con una petición HEAD; None si el servidor no lo informa."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": AGENTE})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            valor = resp.headers.get("Content-Length")
            return int(valor) if valor else None
    except (urllib.error.URLError, TimeoutError):
        return None


def descargar(url: str, destino: Path) -> None:
    """Descarga por bloques a un archivo temporal y lo renombra al terminar sin errores."""
    temporal = destino.with_suffix(destino.suffix + ".part")
    for intento in range(1, REINTENTOS + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(req, timeout=120) as resp, open(temporal, "wb") as out:
                total = resp.headers.get("Content-Length")
                total = int(total) if total else None
                leidos = 0
                ultimo_reporte = time.monotonic()
                while True:
                    bloque = resp.read(TAM_BLOQUE)
                    if not bloque:
                        break
                    out.write(bloque)
                    leidos += len(bloque)
                    if time.monotonic() - ultimo_reporte > 5:
                        pct = f"{100 * leidos / total:5.1f}%" if total else ""
                        print(f"    {leidos / 1e6:,.0f} MB {pct}", flush=True)
                        ultimo_reporte = time.monotonic()
            if total is not None and leidos != total:
                raise IOError(f"descarga incompleta: {leidos} de {total} bytes")
            shutil.move(temporal, destino)
            return
        except (urllib.error.URLError, TimeoutError, IOError) as e:
            espera = 10 * intento
            print(f"    intento {intento}/{REINTENTOS} falló: {e}. Reintento en {espera} s.")
            time.sleep(espera)
    temporal.unlink(missing_ok=True)
    raise RuntimeError(f"No se pudo descargar {url} tras {REINTENTOS} intentos")


def lista_de_archivos(cfg: dict, incluir_minuto: bool) -> list[tuple[str, str]]:
    """Devuelve (nombre_local, url) para todos los archivos del paso 1."""
    archivos: list[tuple[str, str]] = []
    for _ciclo, tablas in cfg["fuentes"]["nhanes"].items():
        for nombre, url in tablas.items():
            archivos.append((f"{nombre}.xpt", url))
    for seccion in ("nhanes_covariables", "nhanes_laboratorio"):
        for _ciclo, tablas in cfg["fuentes"].get(seccion, {}).items():
            for nombre, url in tablas.items():
                archivos.append((f"{nombre}.xpt", url))
    for _ciclo, url in cfg["fuentes"]["mortalidad"].items():
        archivos.append((url.rsplit("/", 1)[-1], url))
    if incluir_minuto:
        for _ciclo, tablas in cfg["fuentes"]["nhanes_minuto"].items():
            for nombre, url in tablas.items():
                archivos.append((f"{nombre}.xpt", url))
    return archivos


def main() -> None:
    parser = argparse.ArgumentParser(description="Descarga NHANES 2011-2014 y mortalidad vinculada.")
    parser.add_argument("--config", default=None, help="Ruta a config.yaml (por defecto config/config.yaml)")
    parser.add_argument("--minuto", action="store_true",
                        help="Incluye PAXMIN_G y PAXMIN_H (minuto a minuto, unos 16 GB en total)")
    parser.add_argument("--forzar", action="store_true", help="Vuelve a descargar aunque el archivo exista")
    args = parser.parse_args()

    cfg = cargar_config(args.config)
    raw: Path = cfg["rutas"]["raw"]
    raw.mkdir(parents=True, exist_ok=True)
    ruta_manifest = raw / "manifest.json"
    manifest = json.loads(ruta_manifest.read_text(encoding="utf-8")) if ruta_manifest.exists() else {}

    for nombre, url in lista_de_archivos(cfg, args.minuto):
        destino = raw / nombre
        esperado = tamano_remoto(url)
        previo = manifest.get(nombre)
        vigente = (
            destino.exists()
            and not args.forzar
            and (esperado is None or destino.stat().st_size == esperado)
        )
        if vigente:
            print(f"[ok] {nombre} ya existe ({destino.stat().st_size / 1e6:,.1f} MB)")
            if previo and previo.get("bytes") == destino.stat().st_size:
                continue  # ya registrado; evita recalcular el SHA-256 de archivos grandes
        else:
            tam = f"{esperado / 1e6:,.1f} MB" if esperado else "tamaño desconocido"
            print(f"[descargando] {nombre} ({tam})")
            descargar(url, destino)
        manifest[nombre] = {
            "url": url,
            "bytes": destino.stat().st_size,
            "sha256": sha256_archivo(destino),
            "descargado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        ruta_manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\nListo. Manifest en {ruta_manifest}")


if __name__ == "__main__":
    main()
