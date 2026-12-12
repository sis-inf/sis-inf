#!/usr/bin/env python3
"""Valida la calidad de los datos del perfil antes de sobrescribir los README.

Si la API de GitHub devuelve datos parciales o vacíos por un fallo transitorio,
el perfil no debería sobrescribirse con ceros. Este módulo expone
``validar_datos_perfil``, una función pura (sin red ni archivos) que recibe el
diccionario que produce ``obtener_datos`` en ``actualizar_perfil.py`` y devuelve
la lista de errores encontrados.

Reglas:

- ``repos`` no puede estar vacío.
- ``aportes`` no puede estar vacío.
- ``cifras`` debe contener solo enteros no negativos.
- ``porcentajes`` puede ser ``None`` (degradación opcional). Si no lo es, la
  suma de sus porcentajes debe estar entre 99.0 y 101.0.
- ``primeras_issues`` es opcional: ``None`` se acepta y no se valida.

Uso::

    python scripts/validar_calidad_metricas.py datos.json
    python scripts/validar_calidad_metricas.py - < datos.json

El JSON debe tener las claves ``repos``, ``aportes``, ``cifras``,
``porcentajes`` y ``primeras_issues``.

Códigos de salida:

- 0: los datos son válidos.
- 1: se detectó al menos una anomalía o no se pudo leer el JSON.

Solo usa la biblioteca estándar de Python.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SUMA_MINIMA = 99.0
SUMA_MAXIMA = 101.0


def _es_numero(valor: Any) -> bool:
    """Indica si ``valor`` es un número. Un ``bool`` no cuenta como número."""
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _es_entero_no_negativo(valor: Any) -> bool:
    """Indica si ``valor`` es un entero mayor o igual que cero (sin ``bool``)."""
    return isinstance(valor, int) and not isinstance(valor, bool) and valor >= 0


def _validar_lista_no_vacia(datos: dict[str, Any], clave: str) -> list[str]:
    """Comprueba que ``datos[clave]`` sea una lista con al menos un elemento.

    Args:
        datos (dict[str, Any]): Datos del perfil.
        clave (str): Clave a comprobar.

    Returns:
        list[str]: Mensajes de error; vacía si la clave es válida.
    """
    valor = datos.get(clave)
    if valor is None:
        return [f"'{clave}' falta o es None"]
    if not isinstance(valor, (list, tuple)):
        return [f"'{clave}' debe ser una lista (se recibió {type(valor).__name__})"]
    if not valor:
        return [f"'{clave}' está vacío"]
    return []


def _validar_cifras(datos: dict[str, Any]) -> list[str]:
    """Comprueba que todos los valores de ``cifras`` sean enteros no negativos.

    Args:
        datos (dict[str, Any]): Datos del perfil.

    Returns:
        list[str]: Mensajes de error; vacía si las cifras son válidas.
    """
    cifras = datos.get("cifras")
    if not isinstance(cifras, dict) or not cifras:
        return ["'cifras' falta, no es un diccionario o está vacío"]
    return [
        f"cifras['{clave}'] debe ser un entero no negativo (se recibió {valor!r})"
        for clave, valor in cifras.items()
        if not _es_entero_no_negativo(valor)
    ]


def _validar_porcentajes(porcentajes: Any) -> list[str]:
    """Comprueba la lista de pares ``(lenguaje, porcentaje)``.

    ``None`` es válido: significa que la consulta de lenguajes falló y su
    bloque se omite. En otro caso, la suma debe estar entre ``SUMA_MINIMA`` y
    ``SUMA_MAXIMA``.

    Args:
        porcentajes (Any): Lista de pares o ``None``.

    Returns:
        list[str]: Mensajes de error; vacía si los porcentajes son válidos.
    """
    if porcentajes is None:
        return []
    if not isinstance(porcentajes, (list, tuple)):
        return [
            "'porcentajes' debe ser una lista de pares (lenguaje, porcentaje) "
            f"o None (se recibió {type(porcentajes).__name__})"
        ]

    errores = []
    suma = 0.0
    for posicion, par in enumerate(porcentajes):
        es_par = isinstance(par, (list, tuple)) and len(par) == 2
        if not es_par or not _es_numero(par[1]) or par[1] < 0:
            errores.append(
                f"porcentajes[{posicion}] debe ser (lenguaje, porcentaje) con "
                f"porcentaje numérico no negativo (se recibió {par!r})"
            )
            continue
        suma += par[1]

    if errores:
        return errores

    suma = round(suma, 6)
    if not SUMA_MINIMA <= suma <= SUMA_MAXIMA:
        errores.append(
            f"la suma de 'porcentajes' es {suma:.1f}, fuera del rango "
            f"{SUMA_MINIMA}-{SUMA_MAXIMA}"
        )
    return errores


def validar_datos_perfil(datos: Any) -> list[str]:
    """Busca anomalías en los datos del perfil antes de sobrescribir el README.

    Es una función pura: no hace llamadas de red ni lee archivos.

    Args:
        datos (Any): Diccionario con las claves ``repos``, ``aportes``,
            ``cifras``, ``porcentajes`` y ``primeras_issues``, como el que
            devuelve ``obtener_datos`` en ``actualizar_perfil.py``.

    Returns:
        list[str]: Mensajes de error descriptivos. La lista está vacía si los
            datos son válidos.
    """
    if not isinstance(datos, dict):
        return [
            f"los datos deben ser un diccionario (se recibió {type(datos).__name__})"
        ]

    errores = []
    errores.extend(_validar_lista_no_vacia(datos, "repos"))
    errores.extend(_validar_lista_no_vacia(datos, "aportes"))
    errores.extend(_validar_cifras(datos))
    errores.extend(_validar_porcentajes(datos.get("porcentajes")))
    return errores


def construir_parser() -> argparse.ArgumentParser:
    """Crea el analizador de argumentos de la línea de comandos.

    Returns:
        argparse.ArgumentParser: Analizador con el argumento ``archivo``.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Valida la calidad de los datos del perfil antes de sobrescribir "
            "los README."
        )
    )
    parser.add_argument(
        "archivo",
        help=(
            "JSON con las claves repos, aportes, cifras, porcentajes y "
            "primeras_issues. Use '-' para leer de la entrada estándar."
        ),
    )
    return parser


def main(argumentos: list[str]) -> int:
    """Valida el JSON indicado e imprime los errores encontrados.

    Args:
        argumentos (list[str]): Argumentos de la línea de comandos.

    Returns:
        int: 0 si los datos son válidos y 1 en caso contrario.
    """
    args = construir_parser().parse_args(argumentos)

    try:
        if args.archivo == "-":
            datos = json.load(sys.stdin)
        else:
            datos = json.loads(Path(args.archivo).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"ERROR: no se pudieron leer los datos: {error}")
        return 1

    errores = validar_datos_perfil(datos)
    if errores:
        print(f"ERROR: {len(errores)} anomalía(s) en los datos del perfil")
        for error in errores:
            print(f"   - {error}")
        return 1

    print("OK: los datos del perfil son válidos")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
