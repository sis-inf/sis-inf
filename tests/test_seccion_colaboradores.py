"""Pruebas de scripts/perfil/secciones/colaboradores.py."""

import sys
from pathlib import Path

RUTA_SECCIONES = (
    Path(_file_).resolve().parents[1]
    / "scripts"
    / "perfil"
    / "secciones"
)
sys.path.insert(0, str(RUTA_SECCIONES))

import colaboradores  # noqa: E402


def hacer_aportes():
    """Devuelve los colaboradores de ejemplo del Issue #353."""
    return [
        {"login": "b", "prs": 1, "commits": 1},
        {"login": "a", "prs": 2, "commits": 0},
        {"login": "c", "aportes": 5},
    ]


def filas_tabla(salida):
    """Obtiene las filas de colaboradores de la tabla Markdown."""
    return [
        linea
        for linea in salida.splitlines()
        if linea.startswith("| ") and "https://github.com/" in linea
    ]


def test_orden_por_aportes_y_login_alfabetico():
    """Ordena por aportes descendentes y desempata por login."""
    salida = colaboradores.generar(
        hacer_aportes(),
        top=3,
        idioma="es",
    )

    filas = filas_tabla(salida)

    assert len(filas) == 3
    assert "[c]" in filas[0]
    assert "[a]" in filas[1]
    assert "[b]" in filas[2]


def test_calcula_aportes_cuando_no_estan_informados():
    """Calcula el total sumando PRs y commits."""
    salida = colaboradores.generar(
        hacer_aportes(),
        top=3,
        idioma="es",
    )

    filas = filas_tabla(salida)

    fila_c = next(fila for fila in filas if "[c]" in fila)
    fila_a = next(fila for fila in filas if "[a]" in fila)
    fila_b = next(fila for fila in filas if "[b]" in fila)

    assert fila_c.endswith("| 5 |")
    assert fila_a.endswith("| 2 |")
    assert fila_b.endswith("| 2 |")


def test_top_uno_muestra_una_sola_celda_en_cuadricula():
    """El límite top=1 muestra una sola celda HTML."""
    salida = colaboradores.generar(
        hacer_aportes(),
        top=1,
        idioma="es",
    )

    cuadricula = salida.split("</table>", 1)[0]

    assert cuadricula.count("<td") == 1


def test_resumen_ver_todos_muestra_total_de_colaboradores():
    """El resumen indica la cantidad total de colaboradores."""
    salida = colaboradores.generar(
        hacer_aportes(),
        top=1,
        idioma="es",
    )

    assert "<summary>Ver todos (3)</summary>" in salida


def test_escapa_caracteres_html_en_login():
    """Los caracteres especiales del login se escapan en HTML."""
    aportes = [
        {"login": "usuario<test", "prs": 1, "commits": 0}
    ]

    salida = colaboradores.generar(
        aportes,
        top=1,
        idioma="es",
    )

    cuadricula = salida.split("</table>", 1)[0]

    assert "usuario&lt;test" in cuadricula
    assert "usuario<test" not in cuadricula


def test_idioma_desconocido_utiliza_textos_en_espanol():
    """Un idioma desconocido utiliza el español como alternativa."""
    salida = colaboradores.generar(
        hacer_aportes(),
        top=1,
        idioma="xx",
    )

    assert "<summary>Ver todos (3)</summary>" in salida
    assert "Colaborador" in salida
    assert "Aportes de todos" in salida
    assert "Cada PR aceptado" in salida
    assert "See all" not in salida
