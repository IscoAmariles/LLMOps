"""Deteccion de los paises del dataset que nombra una pregunta.

Usa datos/alias_paises.csv (nombre en español, en ingles y alias) para que
«EE. UU.», «Egipto» o «Egypt» lleven a la misma ficha pais_XXX.txt.
"""
import csv
import re
import unicodedata
from pathlib import Path


def normalizar(texto):
    """Minusculas, sin tildes y con la puntuacion como espacio."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)
    )
    return " ".join(re.sub(r"[^0-9a-z]+", " ", sin_tildes.lower()).split())


def cargar_alias(ruta):
    """{codigo: [nombres]} con nombre_es, nombre_en y cada alias."""
    alias = {}
    with Path(ruta).open(encoding="utf-8", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            nombres = [fila["nombre_es"], fila["nombre_en"]]
            nombres += [a for a in (fila.get("alias") or "").split("|")]
            alias[fila["Country_Code"]] = [n.strip() for n in nombres if n.strip()]
    return alias


def _es_sigla(nombre):
    """«USA» o «EEUU»: una sola palabra en mayusculas. Se compara respetando
    mayusculas para no confundir «USA» con el verbo «usa»."""
    return nombre.isalpha() and nombre.isupper()


def _posicion(nombre, pregunta, texto_normalizado):
    if _es_sigla(nombre):
        coincidencia = re.search(rf"\b{re.escape(nombre)}\b", pregunta)
        return coincidencia.start() if coincidencia else -1
    return texto_normalizado.find(f" {normalizar(nombre)} ")


def detectar_paises(pregunta, alias):
    """Codigos ISO3 de los paises nombrados, en el orden en que aparecen."""
    texto = f" {normalizar(pregunta)} "
    encontrados = []
    for codigo, nombres in alias.items():
        posiciones = [_posicion(n, pregunta, texto) for n in nombres]
        posiciones = [p for p in posiciones if p >= 0]
        if posiciones:
            encontrados.append((min(posiciones), codigo))
    return [codigo for _, codigo in sorted(encontrados)]
