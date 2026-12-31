"""Contrato offline de los marcadores de los dos README del perfil."""

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
COMENTARIO = re.compile(r"<!--\s*/?(?:seccion|auto)\b.*?(?:-->|$)", re.DOTALL)
MARCADOR = re.compile(r"<!--\s*(/?)(seccion|auto):([\w-]+)\s*-->")
BLOQUES_REQUERIDOS = {"cifras", "proyectos", "lenguajes", "colaboradores", "primeras-issues"}


def _validar_documento(texto):
    pila = []
    abiertos = set()
    secuencia = []
    for comentario in COMENTARIO.finditer(texto):
        marcador = MARCADOR.fullmatch(comentario.group())
        assert marcador is not None, f"Marcador mal formado: {comentario.group()}"
        cierre, tipo, nombre = marcador.groups()
        clave = (tipo, nombre)
        if cierre:
            assert pila, f"Cierre sin apertura: {tipo}:{nombre}"
            assert pila[-1] == clave, f"Anidamiento roto al cerrar {tipo}:{nombre}"
            pila.pop()
        else:
            assert clave not in abiertos, f"Marcador duplicado: {tipo}:{nombre}"
            abiertos.add(clave)
            pila.append(clave)
        secuencia.append((bool(cierre), tipo, nombre))
    assert secuencia, "No hay marcadores de secciones o bloques automáticos"
    assert not pila, f"Marcadores sin cierre: {pila}"
    return secuencia


def _validar_paridad(espanol, ingles):
    assert _validar_documento(espanol) == _validar_documento(ingles), (
        "La secuencia de marcadores ES y EN es diferente"
    )


@pytest.mark.parametrize("nombre", ["README.md", "README.en.md"])
def test_readme_tiene_marcadores_unicos_equilibrados_y_bloques_requeridos(nombre):
    texto = (RAIZ / nombre).read_text(encoding="utf-8-sig")
    marcadores = _validar_documento(texto)
    bloques = {nombre for cierre, tipo, nombre in marcadores if not cierre and tipo == "auto"}
    assert BLOQUES_REQUERIDOS <= bloques, f"Faltan bloques: {BLOQUES_REQUERIDOS - bloques}"


def test_readme_es_y_en_tienen_la_misma_secuencia_de_marcadores():
    _validar_paridad(
        (RAIZ / "README.md").read_text(encoding="utf-8-sig"),
        (RAIZ / "README.en.md").read_text(encoding="utf-8-sig"),
    )


@pytest.mark.parametrize(
    "texto,mensaje",
    [
        ("<!-- auto:cifras -->", "sin cierre"),
        ("<!-- /auto:cifras -->", "sin apertura"),
        ("<!-- auto:cifras --><!-- /auto:proyectos -->", "Anidamiento"),
        ("<!-- auto:cifras --><!-- /auto:cifras --><!-- /auto:cifras -->", "sin apertura"),
        ("<!-- auto:cifras --><!-- /auto:cifras -->" * 2, "duplicado"),
        ("<!-- seccion:cifras --><!-- /seccion:cifras -->" * 2, "duplicado"),
        (
            (
                "<!-- seccion:cifras --><!-- auto:cifras -->"
                "<!-- /seccion:cifras --><!-- /auto:cifras -->"
            ),
            "Anidamiento",
        ),
        ("<!-- auto: -->", "mal formado"),
        ("<!-- auto:cifras", "mal formado"),
        ("# Sin marcadores", "No hay marcadores"),
    ],
)
def test_el_contrato_detecta_documentos_rotos_sin_modificar_los_readme(texto, mensaje):
    with pytest.raises(AssertionError, match=mensaje):
        _validar_documento(texto)


def test_el_contrato_admite_bloque_auto_dentro_de_una_seccion():
    texto = (
        "<!-- seccion:cifras -->\n<!-- auto:cifras -->\n"
        "Contenido\n<!-- /auto:cifras -->\n<!-- /seccion:cifras -->"
    )
    assert len(_validar_documento(texto)) == 4


@pytest.mark.parametrize(
    "ingles",
    [
        "<!-- seccion:b --><!-- /seccion:b --><!-- seccion:a --><!-- /seccion:a -->",
        "<!-- seccion:a --><!-- /seccion:a -->",
        "<!-- seccion:a --><!-- /seccion:a --><!-- seccion:c --><!-- /seccion:c -->",
    ],
)
def test_el_contrato_detecta_diferencias_de_orden_nombres_o_secciones(ingles):
    espanol = "<!-- seccion:a --><!-- /seccion:a --><!-- seccion:b --><!-- /seccion:b -->"
    with pytest.raises(AssertionError, match="secuencia"):
        _validar_paridad(espanol, ingles)
