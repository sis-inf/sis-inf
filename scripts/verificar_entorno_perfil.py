#!/usr/bin/env python3
"""Verifica el entorno antes de ejecutar ``actualizar_perfil.py``.

Comprueba la versión de Python, la sintaxis y las claves de
``config/perfil.json`` y la existencia de los README. Por defecto no usa la
red; con ``--online`` consulta además la cuota de la API de GitHub.

Uso::

    python scripts/verificar_entorno_perfil.py
    python scripts/verificar_entorno_perfil.py --online

Códigos de salida:

- 0: el entorno está listo.
- 1: al menos una comprobación falló.

Solo usa la biblioteca estándar de Python.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parents[1]
PYTHON_MINIMO = (3, 12)
READMES = ("README.md", "README.en.md")
URL_CUOTA = "https://api.github.com/rate_limit"
CLAVES_REQUERIDAS = {
    "usuario": str,
    "repos_excluidos": list,
    "topic_exclusion": (str, list),
    "cuentas_excluidas": list,
    "top_colaboradores": int,
    "max_primeras_issues": int,
    "readmes": dict,
}


def verificar_python() -> list[str]:
    """Comprueba que la versión de Python sea suficiente.

    Returns:
        list[str]: Mensajes de error; vacía si la versión es válida.
    """
    if sys.version_info >= PYTHON_MINIMO:
        return []
    minima = ".".join(map(str, PYTHON_MINIMO))
    actual = ".".join(map(str, sys.version_info[:3]))
    return [f"se requiere Python {minima} o superior (actual: {actual})"]


def verificar_configuracion(ruta: Path) -> list[str]:
    """Comprueba la sintaxis y las claves requeridas de ``perfil.json``.

    Args:
        ruta (Path): Ruta del archivo de configuración.

    Returns:
        list[str]: Mensajes de error; vacía si la configuración es válida.
    """
    try:
        config = json.loads(ruta.read_text(encoding="utf-8"))
    except OSError:
        return [f"no se pudo leer {ruta.name}"]
    except ValueError as error:
        return [f"{ruta.name} no es un JSON válido: {error}"]

    if not isinstance(config, dict):
        return [f"{ruta.name} debe contener un objeto JSON"]

    errores = []
    for clave, tipo in CLAVES_REQUERIDAS.items():
        if clave not in config:
            errores.append(f"falta la clave «{clave}»")
        elif not isinstance(config[clave], tipo):
            errores.append(f"la clave «{clave}» tiene un tipo incorrecto")
    return errores


def verificar_readmes(raiz: Path) -> list[str]:
    """Comprueba que existan los README del perfil.

    Args:
        raiz (Path): Carpeta raíz del repositorio.

    Returns:
        list[str]: Mensajes de error; vacía si existen todos.
    """
    return [
        f"no existe {nombre}"
        for nombre in READMES
        if not (raiz / nombre).is_file()
    ]


def consultar_cuota() -> list[str]:
    """Consulta ``/rate_limit`` y muestra la cuota restante.

    Usa ``GITHUB_TOKEN`` si está definido, sin imprimirlo nunca.

    Returns:
        list[str]: Mensajes de error; vacía si queda cuota disponible.
    """
    token = os.getenv("GITHUB_TOKEN", "").strip()
    cabeceras = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "verificar-entorno-perfil",
    }
    if token:
        cabeceras["Authorization"] = f"Bearer {token}"
    print(f"GITHUB_TOKEN: {'definido' if token else 'no definido'}")

    try:
        peticion = urllib.request.Request(URL_CUOTA, headers=cabeceras)
        with urllib.request.urlopen(peticion, timeout=10) as respuesta:
            recursos = json.load(respuesta)["resources"]
        cuotas = {
            nombre: (recursos[nombre]["remaining"], recursos[nombre]["limit"])
            for nombre in ("core", "search", "graphql")
            if nombre in recursos
        }
        restante_core = cuotas["core"][0]
    except urllib.error.HTTPError as error:
        return [f"la API respondió con el estado {error.code}"]
    except urllib.error.URLError as error:
        return [f"error de red: {error.reason}"]
    except (OSError, ValueError, KeyError, TypeError):
        # No se muestra el detalle: podría incluir la cabecera con el token.
        return ["no se pudo obtener la cuota de la API"]

    for nombre, (restante, limite) in cuotas.items():
        print(f"Cuota {nombre}: {restante}/{limite}")
    if restante_core == 0:
        return ["la cuota principal de la API está agotada"]
    return []


def main(argumentos: list[str] | None = None) -> int:
    """Ejecuta las comprobaciones y muestra el resultado de cada una.

    Args:
        argumentos (list[str] | None): Argumentos de la línea de comandos.

    Returns:
        int: 0 si todo está correcto y 1 en caso contrario.
    """
    analizador = argparse.ArgumentParser(
        description="Verifica el entorno de actualizar_perfil.py."
    )
    analizador.add_argument(
        "--online",
        action="store_true",
        help="consulta la cuota restante de la API de GitHub",
    )
    opciones = analizador.parse_args(argumentos)

    comprobaciones = [
        ("Versión de Python", verificar_python),
        (
            "config/perfil.json",
            lambda: verificar_configuracion(RAIZ_REPO / "config" / "perfil.json"),
        ),
        ("Archivos README", lambda: verificar_readmes(RAIZ_REPO)),
    ]
    if opciones.online:
        comprobaciones.append(("Cuota de la API", consultar_cuota))

    hay_errores = False
    for titulo, comprobar in comprobaciones:
        errores = comprobar()
        hay_errores = hay_errores or bool(errores)
        print(f"[{'ERROR' if errores else 'OK'}] {titulo}")
        for error in errores:
            print(f"  - {error}")

    return 1 if hay_errores else 0


if __name__ == "__main__":
    sys.exit(main())
