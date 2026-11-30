"""Notas que el PO aprobo para toda respuesta (23/11/2026).

Se agregan en codigo porque el modelo pequeno no las escribe de forma fiable
(reporte 03, hallazgo 6).
- D3: toda respuesta con cifras termina con la nota de datos de laboratorio.
- D6: toda respuesta agregada explicita que usa promedio simple.
"""
NOTA_DATOS = (
    "Los datos utilizados corresponden a información de laboratorio y no poseen "
    "unidad de medida ni año documentado."
)
NOTA_PROMEDIO = "Los promedios son promedios simples sobre los países disponibles en el dataset."
FUENTES_AGREGADAS = ("resumen_por_", "kpis.txt")


def _es_agregada(texto, fuentes):
    usa_agregados = any(f.startswith(FUENTES_AGREGADAS) for f in fuentes)
    return usa_agregados and "promedio" in texto.lower()


def anotar_respuesta(texto, fuentes=()):
    texto = (texto or "").strip()
    notas = []
    if _es_agregada(texto, fuentes) and NOTA_PROMEDIO not in texto:
        notas.append(NOTA_PROMEDIO)
    if any(c.isdigit() for c in texto) and NOTA_DATOS not in texto:
        notas.append(NOTA_DATOS)
    return "\n\n".join([texto, *notas]) if notas else texto
