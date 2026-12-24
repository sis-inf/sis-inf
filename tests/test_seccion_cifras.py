"""Pruebas de scripts/perfil/secciones/cifras.py (sin llamadas de red)."""

import socket
import sys
from pathlib import Path

import pytest

RUTA_SECCIONES = Path(_file_).resolve().parents[1] / "scripts" / "perfil" / "secciones"
sys.path.insert(0, str(RUTA_SECCIONES))

import cifras  # noqa: E402


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    """Falla si alguna prueba intenta abrir una conexión de red."""

    def _bloqueado(*args, **kwargs):
        raise AssertionError("Las pruebas no deben hacer llamadas de red")

    monkeypatch.setattr(socket.socket, "connect", _bloqueado)


def hacer_repo(stars, forks):
    """Devuelve un repositorio falso con los datos necesarios."""
    return {
        "stargazers_count": stars,
        "forks_count": forks,
    }


def test_calcular_cifras_con_datos():
    repos = [
        hacer_repo(stars=3, forks=1),
        hacer_repo(stars=5, forks=2),
    ]
    aportes = [
        {"aportes": 4},
        {"aportes": 6},
    ]

    resultado = cifras.calcular_cifras(repos, aportes)

    assert resultado == {
        "proyectos": 2,
        "estrellas": 8,
        "forks": 3,
        "colaboradores": 2,
        "aportes": 10,
    }


def test_calcular_cifras_con_listas_vacias():
    resultado = cifras.calcular_cifras([], [])

    assert resultado == {
        "proyectos": 0,
        "estrellas": 0,
        "forks": 0,
        "colaboradores": 0,
        "aportes": 0,
    }


def test_generar_en_espanol():
    datos = {
        "proyectos": 2,
        "estrellas": 8,
        "forks": 3,
        "colaboradores": 2,
        "aportes": 10,
    }

    resultado = cifras.generar(datos, "es")

    assert "Proyectos" in resultado
    assert resultado.count("<img") == 5


def test_generar_en_ingles():
    datos = {
        "proyectos": 2,
        "estrellas": 8,
        "forks": 3,
        "colaboradores": 2,
        "aportes": 10,
    }

    resultado = cifras.generar(datos, "en")

    assert "Projects" in resultado
    assert resultado.count("<img") == 5


def test_escapar_guiones_y_guiones_bajos():
    assert cifras.escapar("a-b_c") == "a--b_c"
