"""Pruebas unitarias de scripts/verificar_paridad_es_en.py."""

import pytest

from verificar_paridad_es_en import leer_marcadores, main

SECCION_A = "<!-- seccion:a -->\ntexto\n<!-- /seccion:a -->\n"
SECCION_B = "<!-- seccion:b -->\ntexto\n<!-- /seccion:b -->\n"


def escribir(ruta, texto):
    """Escribe el documento de prueba y devuelve su ruta."""
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def ejecutar_main(tmp_path, espanol, ingles):
    """Ejecuta main con dos documentos temporales."""
    es = escribir(tmp_path / "README.md", espanol)
    en = escribir(tmp_path / "README.en.md", ingles)
    return main([str(es), str(en)])


def test_leer_marcadores_devuelve_la_secuencia_en_orden(tmp_path):
    texto = (
        "<!-- seccion:a -->\n"
        "<!-- auto:cifras -->\n"
        "<!-- /auto:cifras -->\n"
        "<!-- /seccion:a -->\n"
        + SECCION_B
    )

    assert leer_marcadores(escribir(tmp_path / "README.md", texto)) == [
        "seccion:a",
        "auto:cifras",
        "/auto:cifras",
        "/seccion:a",
        "seccion:b",
        "/seccion:b",
    ]


@pytest.mark.parametrize(
    ("texto", "mensaje"),
    [
        pytest.param(
            "<!-- /seccion:a -->\n",
            "cierre sin apertura: seccion:a",
            id="cierre-sin-apertura",
        ),
        pytest.param(
            "<!-- seccion:a -->\n<!-- auto:b -->\n<!-- /seccion:a -->\n<!-- /auto:b -->\n",
            "cierre de seccion:a; se esperaba auto:b",
            id="cierre-cruzado",
        ),
        pytest.param(
            SECCION_A + SECCION_A,
            "marcador duplicado: seccion:a",
            id="marcador-duplicado",
        ),
        pytest.param(
            "<!-- seccion:a -->\n",
            "marcadores sin cierre: seccion:a",
            id="marcador-sin-cerrar",
        ),
        pytest.param(
            "# Documento sin marcadores\n",
            "no contiene marcadores",
            id="sin-marcadores",
        ),
    ],
)
def test_leer_marcadores_rechaza_estructura_invalida(tmp_path, texto, mensaje):
    ruta = escribir(tmp_path / "README.md", texto)

    with pytest.raises(ValueError, match=mensaje):
        leer_marcadores(ruta)


def test_main_devuelve_0_con_la_misma_estructura(tmp_path):
    espanol = SECCION_A + SECCION_B
    ingles = espanol.replace("texto", "text")

    assert ejecutar_main(tmp_path, espanol, ingles) == 0


def test_main_devuelve_1_si_cambia_el_orden(tmp_path, capsys):
    assert ejecutar_main(tmp_path, SECCION_A + SECCION_B, SECCION_B + SECCION_A) == 1
    assert "Posición 1: ES=seccion:a; EN=seccion:b" in capsys.readouterr().err


def test_main_devuelve_1_si_falta_un_marcador(tmp_path, capsys):
    assert ejecutar_main(tmp_path, SECCION_A + SECCION_B, SECCION_A) == 1
    assert "Posición 3: ES=seccion:b; EN=<falta>" in capsys.readouterr().err


def test_main_devuelve_1_si_un_archivo_no_existe(tmp_path, capsys):
    es = escribir(tmp_path / "README.md", SECCION_A)

    assert main([str(es), str(tmp_path / "no_existe.md")]) == 1
    assert "no_existe.md" in capsys.readouterr().err
