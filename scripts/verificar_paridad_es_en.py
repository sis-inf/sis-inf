"""Comprueba sin red el orden, unicidad y cierre de los marcadores ES/EN."""

import argparse
import re
import sys
from itertools import zip_longest
from pathlib import Path

COMENTARIO = re.compile(r"<!--\s*/?(?:seccion|auto)\b.*?(?:-->|$)", re.DOTALL)
MARCADOR = re.compile(r"<!--\s*(/?)(seccion|auto):([\w-]+)\s*-->")
RAIZ = Path(__file__).resolve().parents[1]


def leer_marcadores(ruta: Path) -> list[str]:
    """Devuelve la secuencia completa o explica el primer error estructural."""
    texto = ruta.read_text(encoding="utf-8-sig")
    pila: list[tuple[str, str]] = []
    abiertos: set[tuple[str, str]] = set()
    secuencia: list[str] = []
    for comentario in COMENTARIO.finditer(texto):
        linea = texto.count("\n", 0, comentario.start()) + 1
        marcador = MARCADOR.fullmatch(comentario.group())
        if marcador is None:
            raise ValueError(f"{ruta}:{linea}: marcador mal formado")
        cierre, tipo, nombre = marcador.groups()
        clave = (tipo, nombre)
        if cierre:
            if not pila:
                raise ValueError(f"{ruta}:{linea}: cierre sin apertura: {tipo}:{nombre}")
            if pila[-1] != clave:
                esperado = ":".join(pila[-1])
                raise ValueError(
                    f"{ruta}:{linea}: cierre de {tipo}:{nombre}; se esperaba {esperado}"
                )
            pila.pop()
        else:
            if clave in abiertos:
                raise ValueError(f"{ruta}:{linea}: marcador duplicado: {tipo}:{nombre}")
            abiertos.add(clave)
            pila.append(clave)
        secuencia.append(f"{'/' if cierre else ''}{tipo}:{nombre}")
    if not secuencia:
        raise ValueError(f"{ruta}: no contiene marcadores de secciones ni bloques")
    if pila:
        pendientes = ", ".join(f"{tipo}:{nombre}" for tipo, nombre in pila)
        raise ValueError(f"{ruta}: marcadores sin cierre: {pendientes}")
    return secuencia


def main(argv: list[str] | None = None) -> int:
    """Sale con 0 si los documentos son válidos e idénticos en estructura."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("es", nargs="?", type=Path, default=RAIZ / "README.md")
    parser.add_argument("en", nargs="?", type=Path, default=RAIZ / "README.en.md")
    argumentos = parser.parse_args(argv)
    try:
        espanol = leer_marcadores(argumentos.es)
        ingles = leer_marcadores(argumentos.en)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    diferencias = [
        f"Posición {posicion}: ES={es or '<falta>'}; EN={en or '<falta>'}"
        for posicion, (es, en) in enumerate(zip_longest(espanol, ingles), start=1)
        if es != en
    ]
    if diferencias:
        print("ERROR: la secuencia de marcadores ES/EN difiere:", file=sys.stderr)
        print("\n".join(diferencias), file=sys.stderr)
        return 1
    print(f"OK: paridad ES/EN; {len(espanol)} marcadores equilibrados y sin duplicados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
