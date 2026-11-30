"""Pruebas de app/recuperacion.py: orden de los fragmentos recuperados.

Los candidatos ya traen la similitud coseno (la calidad real de los
embeddings se mide con evaluacion.py, no aqui).
"""
from pathlib import Path

import pytest

import paises
import recuperacion as rc

RUTA_ALIAS = Path(__file__).resolve().parent.parent / "datos" / "alias_paises.csv"


@pytest.fixture(scope="module")
def alias():
    return paises.cargar_alias(RUTA_ALIAS)


def candidato(fuente, similitud, texto="texto"):
    return {"fuente": fuente, "fragmento": 0, "texto": texto, "similitud": similitud}


def fuentes(resultado):
    return [r["fuente"] for r in resultado]


def test_modo_pais_sube_la_ficha_del_pais_nombrado(alias):
    candidatos = [
        candidato("metodologia.txt", 0.80),
        candidato("glosario.txt", 0.75),
        candidato("pais_USA.txt", 0.60),
    ]
    resultado = rc.ordenar("¿Cuál es el consumo de energía de EE. UU.?", candidatos, "pais", alias)
    assert fuentes(resultado) == ["pais_USA.txt", "metodologia.txt", "glosario.txt"]


def test_modo_vector_conserva_el_orden_por_similitud(alias):
    candidatos = [candidato("pais_USA.txt", 0.60), candidato("metodologia.txt", 0.80)]
    resultado = rc.ordenar("consumo de EE. UU.", candidatos, "vector", alias)
    assert fuentes(resultado) == ["metodologia.txt", "pais_USA.txt"]


def test_modo_hibrida_sube_el_fragmento_con_los_terminos_de_la_pregunta(alias):
    candidatos = [
        candidato("resumen_por_region.txt", 0.82,
                  "Resumen de la región Europe & Central Asia. Participación renovable "
                  "promedio (promedio simple de los países): 35.4 %."),
        candidato("glosario.txt", 0.80,
                  "Glosario: Country. Country: nombre del país en inglés."),
        candidato("ranking_participacion_renovable.txt", 0.78,
                  "Ranking de participación renovable, puestos 1 a 5 (de mayor a menor). "
                  "1. Noruega (NOR): 90.9 %, Green (verde)."),
    ]
    resultado = rc.ordenar("¿Qué país tiene la mayor participación renovable?",
                           candidatos, "hibrida", alias)
    assert fuentes(resultado)[0] == "ranking_participacion_renovable.txt"


def test_modo_hibrida_tambien_prioriza_la_ficha_del_pais(alias):
    candidatos = [
        candidato("glosario.txt", 0.80, "Glosario: consumo de energía."),
        candidato("pais_USA.txt", 0.60,
                  "Ficha de país: Estados Unidos (United States). Consumo de energía: 1200."),
    ]
    resultado = rc.ordenar("¿Cuál es el consumo de energía de EE. UU.?",
                           candidatos, "hibrida", alias)
    assert fuentes(resultado)[0] == "pais_USA.txt"


def test_modo_desconocido_falla(alias):
    with pytest.raises(ValueError, match="Opciones"):
        rc.ordenar("hola", [candidato("kpis.txt", 0.5)], "magico", alias)
