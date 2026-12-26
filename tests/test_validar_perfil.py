"""Pruebas unitarias de scripts/perfil/validar_perfil.py."""

import sys
from pathlib import Path

RUTA_PERFIL = Path(__file__).resolve().parents[1] / "scripts" / "perfil"
sys.path.insert(0, str(RUTA_PERFIL))

import validar_perfil


def test_marcadores_balanceados_sin_errores():
    texto = "<!-- auto:x -->\ncontenido\n<!-- /auto:x -->\n"
    assert validar_perfil.validar_texto(texto) == []


def test_cierre_sin_apertura_reporta_linea():
    texto = "linea 1\n<!-- /auto:x -->\n"
    errores = validar_perfil.validar_texto(texto)
    assert len(errores) == 1
    assert "sin apertura" in errores[0]
    assert "2" in errores[0]


def test_apertura_sin_cierre_reporta_error():
    texto = "<!-- auto:x -->\ncontenido sin cierre\n"
    errores = validar_perfil.validar_texto(texto)
    assert len(errores) == 1
    assert "no tiene cierre" in errores[0]


def test_bloques_solapados_reporta_solapamiento():
    texto = "<!-- auto:a -->\n<!-- auto:b -->\n<!-- /auto:a -->\n<!-- /auto:b -->\n"
    errores = validar_perfil.validar_texto(texto)
    assert any("solapado" in err for err in errores)


def test_marcador_sin_espacios_se_reconoce():
    texto = "<!--auto:x-->\ncontenido\n<!--/auto:x-->\n"
    assert validar_perfil.validar_texto(texto) == []
