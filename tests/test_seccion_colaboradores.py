"""Pruebas unitarias de scripts/perfil/secciones/colaboradores.py."""

import sys
from pathlib import Path

RUTA_SECCIONES = Path(__file__).resolve().parents[1] / "scripts" / "perfil" / "secciones"
sys.path.insert(0, str(RUTA_SECCIONES))

import colaboradores


def test_orden_por_total_y_login_y_calculo_aportes():
    aportes = [
        {"login": "b", "prs": 1, "commits": 1},
        {"login": "a", "prs": 2, "commits": 0},
        {"login": "c", "aportes": 5},
    ]
    html = colaboradores.generar(aportes, top=10, idioma="es")

    pos_c = html.index("| 1 | [c]")
    pos_a = html.index("| 2 | [a]")
    pos_b = html.index("| 3 | [b]")
    assert pos_c < pos_a < pos_b
    assert "(3)" in html


def test_top_limita_cuadricula_y_mantiene_resumen():
    aportes = [
        {"login": "uno", "aportes": 3},
        {"login": "dos", "aportes": 2},
        {"login": "tres", "aportes": 1},
    ]
    html = colaboradores.generar(aportes, top=1, idioma="es")

    assert html.count("<td") == 1
    assert "<summary>" in html
    assert "(3)" in html


def test_escapa_login_html_y_fallback_idioma_desconocido():
    aportes = [{"login": "user<script>", "aportes": 2}]
    html = colaboradores.generar(aportes, top=5, idioma="xx")

    assert "&lt;script&gt;" in html
    assert "Ver todos (1)" in html
