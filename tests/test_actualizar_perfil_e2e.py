"""Prueba E2E offline de scripts/actualizar_perfil.py.

Usa un cliente simulado con los datos de tests/fixtures/github_api_offline.json
y un README de prueba creado en tmp_path. No usa red ni toca los README reales.
"""
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import actualizar_perfil as orquestador  # noqa: E402

RUTA_FIXTURE = Path(__file__).parent / "fixtures" / "github_api_offline.json"
BLOQUES = ["cifras", "proyectos", "lenguajes", "colaboradores", "primeras-issues"]
MARCA = "CONTENIDO-ANTIGUO"


class ClienteOffline:
    """Reemplaza a ClienteGitHub usando los datos del fixture, sin red."""

    def __init__(self, datos, fallar_rest=()):
        self.datos = datos
        self.fallar_rest = fallar_rest

    def rest(self, ruta, params=None):
        for fragmento in self.fallar_rest:
            if fragmento in ruta:
                raise RuntimeError(f"Fallo simulado en {ruta}")
        return copy.deepcopy(self.datos["rest"][ruta])

    def graphql(self, consulta, variables):
        repo = f"{variables['owner']}/{variables['name']}"
        tipo = "prs" if "pullRequests" in consulta else "commits"
        return copy.deepcopy(self.datos["graphql"][repo][tipo])


def _readme_de_prueba():
    partes = ["# Perfil de prueba\n"]
    for nombre in BLOQUES:
        partes.append(
            f"## {nombre}\n<!-- auto:{nombre} -->\n{MARCA}\n<!-- /auto:{nombre} -->\n"
        )
    return "\n".join(partes)


def _contenido_bloque(texto, nombre):
    inicio = f"<!-- auto:{nombre} -->"
    fin = f"<!-- /auto:{nombre} -->"
    return texto.split(inicio, 1)[1].split(fin, 1)[0]


@pytest.fixture
def datos_offline():
    with open(RUTA_FIXTURE, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def config(datos_offline):
    return datos_offline["config"]


@pytest.fixture
def readme(tmp_path):
    ruta = tmp_path / "README.md"
    ruta.write_text(_readme_de_prueba(), encoding="utf-8", newline="\n")
    return ruta


def test_actualiza_todos_los_bloques(datos_offline, config, readme):
    cliente = ClienteOffline(datos_offline)
    datos = orquestador.obtener_datos(cliente, config)
    esperado = datos_offline["esperado"]

    assert [r["full_name"] for r in datos["repos"]] == esperado["repos"]
    assert len(datos["aportes"]) == len(esperado["aportes"])
    assert datos["cifras"] == esperado["cifras"]
    assert datos["primeras_issues"]["total"] == esperado["primeras_issues_total"]

    actualizados, cambio = orquestador.actualizar_readme(
        str(readme), "es", datos, config
    )

    texto = readme.read_text(encoding="utf-8")
    assert actualizados == len(BLOQUES)
    assert cambio is True
    assert MARCA not in texto
    for nombre in BLOQUES:
        assert f"<!-- auto:{nombre} -->" in texto
        assert f"<!-- /auto:{nombre} -->" in texto
        assert _contenido_bloque(texto, nombre).strip() != ""


@pytest.mark.parametrize(
    "fragmento, bloque_omitido, clave_datos",
    [
        ("/languages", "lenguajes", "porcentajes"),
        ("/search/issues", "primeras-issues", "primeras_issues"),
    ],
)
def test_degrada_si_falla_un_dato_opcional(
    datos_offline, config, readme, fragmento, bloque_omitido, clave_datos
):
    cliente = ClienteOffline(datos_offline, fallar_rest=(fragmento,))

    datos = orquestador.obtener_datos(cliente, config)
    assert datos[clave_datos] is None
    assert len(datos["repos"]) > 0

    actualizados, cambio = orquestador.actualizar_readme(
        str(readme), "es", datos, config
    )

    texto = readme.read_text(encoding="utf-8")
    assert actualizados == len(BLOQUES) - 1
    assert cambio is True
    assert MARCA in _contenido_bloque(texto, bloque_omitido)
    for nombre in BLOQUES:
        if nombre != bloque_omitido:
            assert MARCA not in _contenido_bloque(texto, nombre)


def test_segunda_corrida_no_reescribe_el_archivo(datos_offline, config, readme):
    cliente = ClienteOffline(datos_offline)
    datos = orquestador.obtener_datos(cliente, config)

    _, primer_cambio = orquestador.actualizar_readme(
        str(readme), "es", datos, config
    )
    assert primer_cambio is True
    contenido_1 = readme.read_bytes()
    mtime_1 = readme.stat().st_mtime_ns

    actualizados, segundo_cambio = orquestador.actualizar_readme(
        str(readme), "es", datos, config
    )

    assert segundo_cambio is False
    assert actualizados == len(BLOQUES)
    assert readme.read_bytes() == contenido_1
    assert readme.stat().st_mtime_ns == mtime_1