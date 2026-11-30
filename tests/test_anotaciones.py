"""Pruebas de app/anotaciones.py: notas aprobadas por el PO (D3 y D6)."""
import anotaciones as an

NOTA_D3 = ("Los datos utilizados corresponden a información de laboratorio y no poseen "
           "unidad de medida ni año documentado.")
NOTA_D6 = "Los promedios son promedios simples sobre los países disponibles en el dataset."


def test_promedio_de_un_resumen_lleva_la_nota_d6():
    texto = an.anotar_respuesta(
        "El promedio de Europa y Asia Central es 35.4 %.",
        ["resumen_por_region.txt", "glosario.txt"],
    )
    assert NOTA_D6 in texto


def test_las_notas_no_se_duplican():
    original = f"El promedio simple es 69.7.\n\n{NOTA_D6}\n\n{NOTA_D3}"
    texto = an.anotar_respuesta(original, ["kpis.txt"])
    assert texto.count(NOTA_D6) == 1
    assert texto.count(NOTA_D3) == 1


def test_ficha_lleva_solo_d3_y_abstencion_ninguna():
    ficha = an.anotar_respuesta("Noruega tiene 90.9 % (pais_NOR.txt).", ["pais_NOR.txt"])
    assert ficha == f"Noruega tiene 90.9 % (pais_NOR.txt).\n\n{NOTA_D3}"
    abstencion = "No existe información suficiente en los documentos."
    assert an.anotar_respuesta(abstencion, ["resumen_por_region.txt"]) == abstencion
