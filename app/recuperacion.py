"""Orden de los fragmentos recuperados (modos de recuperacion del RAG).

- ``vector``: solo similitud coseno (comportamiento original).
- ``pais``: como ``vector``, pero las fichas de los paises nombrados en la
  pregunta pasan al primer lugar (reporte 03: la ficha quedaba detras de
  metodologia.txt y glosario.txt).
- ``hibrida``: como ``pais``, y ademas suma a la similitud un puntaje BM25
  lexico (normalizado a [0, 1] y multiplicado por ``PESO_LEXICO``), para que
  «mayor participación renovable» encuentre el ranking.
"""
import math
from collections import Counter

from paises import detectar_paises, normalizar

MODOS = ("vector", "pais", "hibrida")
PESO_LEXICO = 0.3
PALABRAS_VACIAS = {
    "a", "al", "cual", "cuales", "como", "con", "de", "del", "el", "en", "es",
    "esta", "estan", "la", "las", "lo", "los", "por", "que", "se", "su", "sus",
    "tiene", "tienen", "un", "una", "y", "the", "of", "is", "what",
}


def tokenizar(texto):
    return [t for t in normalizar(texto).split() if t not in PALABRAS_VACIAS]


def puntajes_bm25(pregunta, textos, k1=1.5, b=0.75):
    """BM25 de la pregunta contra cada texto (Python puro, sin dependencias)."""
    documentos = [tokenizar(t) for t in textos]
    n = len(documentos)
    largo_medio = (sum(len(d) for d in documentos) / n) if n else 0
    frecuencia_doc = Counter(t for d in documentos for t in set(d))
    puntajes = []
    for documento in documentos:
        conteo = Counter(documento)
        puntaje = 0.0
        for termino in set(tokenizar(pregunta)):
            if termino not in conteo:
                continue
            idf = math.log((n - frecuencia_doc[termino] + 0.5) / (frecuencia_doc[termino] + 0.5) + 1)
            tf = conteo[termino]
            puntaje += idf * tf * (k1 + 1) / (
                tf + k1 * (1 - b + b * len(documento) / (largo_medio or 1)))
        puntajes.append(puntaje)
    return puntajes


def _por_similitud(candidatos):
    return sorted(candidatos, key=lambda c: c["similitud"], reverse=True)


def _hibrido(pregunta, candidatos):
    bm25 = puntajes_bm25(pregunta, [c["texto"] for c in candidatos])
    maximo = max(bm25, default=0) or 1
    puntuados = [
        {**c, "puntaje": c["similitud"] + PESO_LEXICO * valor / maximo}
        for c, valor in zip(candidatos, bm25)
    ]
    return sorted(puntuados, key=lambda c: c["puntaje"], reverse=True)


def ordenar(pregunta, candidatos, modo, alias):
    """Devuelve los candidatos ordenados segun ``modo`` (no los recorta)."""
    if modo not in MODOS:
        raise ValueError(f"Recuperacion desconocida: {modo}. Opciones: {MODOS}")
    if modo == "vector":
        return _por_similitud(candidatos)
    ordenados = _hibrido(pregunta, candidatos) if modo == "hibrida" else _por_similitud(candidatos)
    fichas = {f"pais_{codigo}.txt" for codigo in detectar_paises(pregunta, alias)}
    primero = [c for c in ordenados if c["fuente"] in fichas]
    return primero + [c for c in ordenados if c["fuente"] not in fichas]
