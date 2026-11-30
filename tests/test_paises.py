"""Pruebas de app/paises.py: deteccion de paises en la pregunta por alias."""
from pathlib import Path

import pytest

import paises

RUTA_ALIAS = Path(__file__).resolve().parent.parent / "datos" / "alias_paises.csv"


@pytest.fixture(scope="module")
def alias():
    return paises.cargar_alias(RUTA_ALIAS)


def test_detecta_alias_con_puntos(alias):
    assert paises.detectar_paises("¿Cuál es el consumo de energía de EE. UU.?", alias) == ["USA"]


def test_sigla_en_mayusculas_no_confunde_el_verbo_usa(alias):
    assert paises.detectar_paises("¿Qué fórmula usa la metodología?", alias) == []
    assert paises.detectar_paises("What is the renewable share of the USA?", alias) == ["USA"]


def test_sin_tildes_ni_mayusculas_y_en_ingles(alias):
    assert paises.detectar_paises("que particpacion renovable tiene uruguay", alias) == ["URY"]
    assert paises.detectar_paises("¿A qué región pertenece japon?", alias) == ["JPN"]
    assert paises.detectar_paises("What is the environmental status of Colombia?", alias) == ["COL"]
    assert paises.detectar_paises("Capital of Egypt", alias) == ["EGY"]


def test_pais_fuera_del_dataset_no_se_detecta(alias):
    assert paises.detectar_paises("¿Cuál es el consumo de energía de Italia?", alias) == []


def test_varios_paises_en_orden_de_aparicion(alias):
    assert paises.detectar_paises("Compara Noruega con Alemania", alias) == ["NOR", "DEU"]
