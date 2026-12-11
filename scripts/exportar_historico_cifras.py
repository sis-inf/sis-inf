#!/usr/bin/env python3
"""Exporta las cifras del perfil a un histórico fechado en CSV o JSON.

Lee las cifras del bloque ``auto:cifras`` de ``README.md`` y guarda una fila
con la fecha del día (``AAAA-MM-DD``). Hay como máximo una fila por día: si se
vuelve a ejecutar el mismo día, la fila se actualiza en lugar de duplicarse.

Uso::

    python scripts/exportar_historico_cifras.py --out historico.csv
    python scripts/exportar_historico_cifras.py --out historico.json --formato json

Códigos de salida:

- 0: el histórico quedó al día.
- 1: no se pudieron leer las cifras o el archivo de salida.

Solo usa la biblioteca estándar de Python.
"""

import argparse
import csv
import io
import json
import re
import sys
from datetime import date
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parents[1]
ETIQUETAS = {
    "proyectos": "Proyectos",
    "estrellas": "Estrellas",
    "forks": "Forks",
    "colaboradores": "Colaboradores",
    "aportes": "Aportes",
}
COLUMNAS = ["fecha", *ETIQUETAS]
PATRON_BLOQUE = re.compile(
    r"<!-- auto:cifras -->(.*?)<!-- /auto:cifras -->", re.DOTALL
)


def extraer_cifras(texto: str) -> dict[str, int]:
    """Extrae las cifras del texto alternativo de las insignias.

    Args:
        texto (str): Contenido del README.

    Returns:
        dict[str, int]: Valor de cada cifra.

    Raises:
        ValueError: Si falta el bloque ``auto:cifras`` o alguna cifra.
    """
    bloque = PATRON_BLOQUE.search(texto)
    if bloque is None:
        raise ValueError("no se encontró el bloque auto:cifras")

    cifras = {}
    for clave, etiqueta in ETIQUETAS.items():
        coincidencia = re.search(rf'alt="{etiqueta}: (\d+)"', bloque.group(1))
        if coincidencia is None:
            raise ValueError(f"no se encontró la cifra «{etiqueta}»")
        cifras[clave] = int(coincidencia.group(1))
    return cifras


def leer_historico(ruta: Path, formato: str) -> list[dict]:
    """Lee las filas ya guardadas en el archivo de salida.

    Args:
        ruta (Path): Archivo de salida.
        formato (str): ``csv`` o ``json``.

    Returns:
        list[dict]: Filas existentes; vacía si el archivo no existe o está vacío.

    Raises:
        ValueError: Si el contenido no tiene el formato esperado.
    """
    if not ruta.exists():
        return []
    texto = ruta.read_text(encoding="utf-8-sig")
    if not texto.strip():
        return []

    if formato == "json":
        filas = json.loads(texto)
        if not isinstance(filas, list) or not all(
            isinstance(fila, dict) and set(fila) == set(COLUMNAS)
            for fila in filas
        ):
            raise ValueError("el JSON existente no es un histórico de cifras")
        return filas

    lector = csv.DictReader(io.StringIO(texto))
    if lector.fieldnames != COLUMNAS:
        raise ValueError("el CSV existente no es un histórico de cifras")
    filas = list(lector)
    if any(None in fila or None in fila.values() for fila in filas):
        raise ValueError("el CSV existente tiene filas incompletas")
    return filas


def serializar(filas: list[dict], formato: str) -> str:
    """Convierte las filas al texto del formato pedido.

    Args:
        filas (list[dict]): Filas del histórico.
        formato (str): ``csv`` o ``json``.

    Returns:
        str: Contenido completo del archivo de salida.
    """
    if formato == "json":
        return json.dumps(filas, indent=2) + "\n"
    salida = io.StringIO()
    escritor = csv.DictWriter(salida, fieldnames=COLUMNAS, lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(filas)
    return salida.getvalue()


def main(argumentos: list[str] | None = None) -> int:
    """Añade o actualiza la fila de hoy en el histórico.

    Args:
        argumentos (list[str] | None): Argumentos de la línea de comandos.

    Returns:
        int: 0 si el histórico quedó al día y 1 en caso de error.
    """
    analizador = argparse.ArgumentParser(
        description="Exporta las cifras del README a un histórico fechado."
    )
    analizador.add_argument(
        "--out", required=True, type=Path, help="archivo de salida"
    )
    analizador.add_argument(
        "--formato",
        choices=("csv", "json"),
        default="csv",
        help="formato de salida (por defecto: csv)",
    )
    opciones = analizador.parse_args(argumentos)

    try:
        readme = (RAIZ_REPO / "README.md").read_text(encoding="utf-8")
        cifras = extraer_cifras(readme)
        filas = leer_historico(opciones.out, opciones.formato)

        hoy = date.today().isoformat()
        nuevas = [fila for fila in filas if fila["fecha"] != hoy]
        nuevas.append({"fecha": hoy, **cifras})
        nuevas.sort(key=lambda fila: str(fila["fecha"]))

        contenido = serializar(nuevas, opciones.formato)
        if (
            opciones.out.exists()
            and opciones.out.read_text(encoding="utf-8") == contenido
        ):
            print(f"Sin cambios: {opciones.out} ya tiene las cifras de {hoy}.")
            return 0

        opciones.out.parent.mkdir(parents=True, exist_ok=True)
        opciones.out.write_text(contenido, encoding="utf-8", newline="\n")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Cifras de {hoy} guardadas en {opciones.out}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
