import os
import time
from contextlib import asynccontextmanager

import requests
import mlflow

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from anotaciones import anotar_respuesta
from rag import indexar_documentos, recuperar_documentos
from metricas import (
    CONSULTAS,
    TOKENS_ENTRADA,
    TOKENS_SALIDA,
    DURACION_TOTAL,
    DURACION_RAG,
    SIMILITUD_RAG
)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MLFLOW_URL = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
# Modelo y ventana de contexto configurables: en un equipo con GPU se usa
# docker-compose.gpu.yml (por defecto qwen2.5:7b). Sin GPU sigue el 1.5b.
MODELO = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
# Modelos con razonamiento (p. ej. qwen3): OLLAMA_THINK=false evita el bloque
# <think> en la respuesta. Sin la variable no se envia (qwen2.5 no lo usa).
OLLAMA_THINK = os.getenv("OLLAMA_THINK") or None

# Frases aprobadas por el Product Owner el 23/11/2026
# (docs/03_Respuesta_Product_Owner_Aprobaciones.md, D3 y D5). evaluacion.py
# reconoce las dos frases de abstencion: deben usarse literalmente.
FRASE_ABSTENCION = "No existe información suficiente en los documentos."
FRASE_PAIS_FUERA = (
    "El país consultado no se encuentra incluido en el dataset utilizado por este asistente."
)
# Prompt corto a proposito: con qwen2.5:1.5b, agregar reglas (lista de paises,
# nota D3, promedios D6) empeoro la evaluacion (run prompt_d7 en MLflow).
# Las notas D3 y D6 se agregan en codigo (anotaciones.py), no se le piden al modelo.
INSTRUCCIONES = f"""
Eres un asistente de datos verdes: respondes preguntas sobre consumo de
energía, participación renovable y estado ambiental de 20 países.

Reglas:
1. Responde SOLO con la información del CONTEXTO. No uses conocimiento propio.
2. Cita entre paréntesis el nombre del documento fuente, por ejemplo (pais_NOR.txt).
3. Si el contexto no respalda la respuesta, responde exactamente:
   "{FRASE_ABSTENCION}"
   Si preguntan por un país que no aparece en el contexto, responde exactamente:
   "{FRASE_PAIS_FUERA}"
4. No inventes unidades, años ni conversiones.
5. Copia las cifras tal como aparecen en el contexto (punto decimal, porcentajes
   con un decimal).
6. Responde siempre en español, de forma breve y clara.
"""


mlflow.set_tracking_uri(MLFLOW_URL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # MLflow puede tardar en iniciar: esperamos a que esté disponible
    for intento in range(20):
        try:
            mlflow.set_experiment("Laboratorio_RAG_Ollama")
            print("MLflow conectado")
            break
        except Exception as error:
            if intento == 19:
                raise
            print("Esperando MLflow:", error)
            time.sleep(2)
    yield


app = FastAPI(
    title="Laboratorio LLMOps",
    description="Ollama + RAG + Observabilidad",
    version="1.0",
    lifespan=lifespan
)


class Pregunta(BaseModel):
    pregunta: str = Field(min_length=1)
    top_k: int = Field(default=3, ge=1, le=10)
    temperatura: float = Field(default=0.2, ge=0, le=2)
    # vector, pais o hibrida (recuperacion.py). Sin valor: variable RECUPERACION.
    recuperacion: str | None = None


@app.get("/")
def inicio():
    return {"mensaje": "Plataforma LLMOps activa"}


@app.get("/health")
def health():
    return {"estado": "ok"}


@app.post("/indexar")
def indexar(chunker: str | None = None):
    """Reindexa documentos/. ``chunker``: caracteres o parrafos (por defecto,
    la variable de entorno CHUNKER o «caracteres»)."""
    try:
        return indexar_documentos(chunker)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@mlflow.trace(name="generar_respuesta_llm")
def generar_respuesta(pregunta, fragmentos, temperatura):
    contexto = "\n\n".join(
        f"Fuente: {item['fuente']}\nContenido: {item['texto']}"
        for item in fragmentos
    )

    instrucciones = INSTRUCCIONES

    prompt = f"""
CONTEXTO:
{contexto}

PREGUNTA:
{pregunta}

RESPUESTA:
"""

    cuerpo = {
        "model": MODELO,
        "system": instrucciones,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperatura, "num_ctx": NUM_CTX}
    }
    if OLLAMA_THINK is not None:
        cuerpo["think"] = OLLAMA_THINK.lower() == "true"

    respuesta = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json=cuerpo,
        timeout=300
    )
    respuesta.raise_for_status()
    datos = respuesta.json()

    return {
        "respuesta": anotar_respuesta(
            datos["response"], [item["fuente"] for item in fragmentos]
        ),
        "tokens_entrada": datos.get("prompt_eval_count", 0),
        "tokens_salida": datos.get("eval_count", 0),
        "duracion_ollama": datos.get("total_duration", 0) / 1e9,
        "duracion_generacion": datos.get("eval_duration", 0) / 1e9
    }


@mlflow.trace(name="pipeline_rag")
def ejecutar_rag(datos: Pregunta):
    recuperacion = recuperar_documentos(
        pregunta=datos.pregunta,
        top_k=datos.top_k,
        recuperacion=datos.recuperacion
    )
    fragmentos = recuperacion["fragmentos"]

    respuesta = generar_respuesta(
        pregunta=datos.pregunta,
        fragmentos=fragmentos,
        temperatura=datos.temperatura
    )

    DURACION_RAG.observe(recuperacion["tiempo_recuperacion"])
    for fragmento in fragmentos:
        SIMILITUD_RAG.observe(fragmento["similitud"])

    TOKENS_ENTRADA.inc(respuesta["tokens_entrada"])
    TOKENS_SALIDA.inc(respuesta["tokens_salida"])

    return {
        "pregunta": datos.pregunta,
        "respuesta": respuesta["respuesta"],
        "top_k": datos.top_k,
        "recuperacion": recuperacion["recuperacion"],
        "temperatura": datos.temperatura,
        "modelo": MODELO,
        "tokens_entrada": respuesta["tokens_entrada"],
        "tokens_salida": respuesta["tokens_salida"],
        "duracion_ollama": respuesta["duracion_ollama"],
        "duracion_generacion": respuesta["duracion_generacion"],
        "tiempo_recuperacion": recuperacion["tiempo_recuperacion"],
        "fuentes": fragmentos
    }


@app.post("/preguntar")
def preguntar(datos: Pregunta):
    inicio = time.perf_counter()
    try:
        resultado = ejecutar_rag(datos)
        CONSULTAS.labels(estado="exito").inc()
        return resultado
    except Exception as error:
        CONSULTAS.labels(estado="error").inc()
        raise HTTPException(status_code=500, detail=str(error))
    finally:
        DURACION_TOTAL.observe(time.perf_counter() - inicio)


@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
