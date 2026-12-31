"""Pruebas unitarias de scripts/perfil/secciones/cifras.py (sin llamadas de red)."""

import socket
import sys
from pathlib import Path

import pytest

RUTA_SECCIONES = Path(__file__).resolve().parents[1] / "scripts" / "perfil" / "secciones"
sys.path.insert(0, str(RUTA_SECCIONES))

import cifras


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    """Falla si alguna prueba intenta abrir una conexión de red."""

    def _bloqueado(*args, **kwargs):
        raise AssertionError("Las pruebas no deben hacer llamadas de red")

    monkeypatch.setattr(socket.socket, "connect", _bloqueado)


def test_calcular_cifras_con_datos():
    repos = [
        {"stargazers_count": 3, "forks_count": 1},
        {"stargazers_count": 5, "forks_count": 2},
    ]
    aportes = [{"aportes": 4}, {"aportes": 6}]

    assert cifras.calcular_cifras(repos, aportes) == {
        "proyectos": 2,
        "estrellas": 8,
        "forks": 3,
        "colaboradores": 2,
        "aportes": 10,
    }


def test_calcular_cifras_listas_vacias():
    assert cifras.calcular_cifras([], []) == {
        "proyectos": 0,
        "estrellas": 0,
        "forks": 0,
        "colaboradores": 0,
        "aportes": 0,
    }


def test_generar_es_y_en():
    datos = {"proyectos": 2, "estrellas": 8, "forks": 3, "colaboradores": 2, "aportes": 10}

    es = cifras.generar(datos, "es")
    en = cifras.generar(datos, "en")

    assert "Proyectos" in es
    assert es.count("<img") == 5
    assert "Projects" in en
    assert en.count("<img") == 5


def test_escapar_guiones_y_guiones_bajos():
    assert cifras._escapar("a-b_c") == "a--b__c"
