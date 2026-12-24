"""Pruebas de la validación de marcadores de los README del perfil."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "perfil"))

import validar_perfil  # noqa: E402


def test_bloque_auto_balanceado_es_valido():
    """Un bloque auto con apertura y cierre devuelve una lista vacía."""
    texto = "<!-- auto:x -->\ncontenido\n<!-- /auto:x -->"

    assert validar_perfil.validar_texto(texto) == []


@pytest.mark.parametrize(
    "texto",
    [
        "<!-- seccion:perfil -->\n<!-- /seccion:perfil -->",
        "<!-- INICIO: perfil -->\n<!-- FIN: perfil -->",
    ],
)
def test_otros_marcadores_balanceados_son_validos(texto):
    """Los marcadores seccion e INICIO/FIN balanceados son válidos."""
    assert validar_perfil.validar_texto(texto) == []


def test_cierre_sin_apertura_indica_sin_apertura_y_linea():
    """Un cierre sin apertura informa el error y su número de línea."""
    texto = "línea 1\n<!-- /auto:x -->"

    errores = validar_perfil.validar_texto(texto)

    assert len(errores) == 1
    assert "sin apertura" in errores[0]
    assert "línea 2" in errores[0]


def test_apertura_sin_cierre_indica_no_tiene_cierre():
    """Una apertura sin cierre informa que no tiene cierre."""
    texto = "<!-- auto:x -->\ncontenido"

    errores = validar_perfil.validar_texto(texto)

    assert len(errores) == 1
    assert "no tiene cierre" in errores[0]


def test_bloques_solapados_indican_solapado():
    """Dos bloques solapados devuelven un error que contiene «solapado»."""
    texto = (
        "<!-- auto:a -->\n"
        "<!-- auto:b -->\n"
        "<!-- /auto:a -->"
    )

    errores = validar_perfil.validar_texto(texto)

    assert any("solapado" in error for error in errores)


def test_marcador_con_espacios_irregulares_se_reconoce():
    """Un marcador sin espacios internos se reconoce igualmente."""
    texto = "<!--auto:x-->\ncontenido\n<!--/auto:x-->"

    assert validar_perfil.validar_texto(texto) == []
