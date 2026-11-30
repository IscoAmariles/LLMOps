# Bitácora 05 · Reporte de ejecución · Apoyo de cierre · Iteración 2: GPU, recuperación y aceptación de riesgos

**Proyecto:** Laboratorio LLMOps, RAG de datos verdes  
**Fecha:** 2026-11-29  
**Elaborado por:** FA, como apoyo de cierre al equipo  
**Roles a los que apoya:** LLM Engineer (JH), Data Engineer (MJGG) y Product Owner (Andrés Fernando López Rendón)  
**Ramas y PR:** `feat/cierre-gpu-recuperacion` ([#6](https://github.com/IscoAmariles/LLMOps/pull/6)) y `feat/cierre-evidencias` (PR de evidencias)  
**Origen:** pendientes de las bitácoras 03 y 04  
**Trabajo preparado con asistencia de Claude Code.**

Trabajo de cierre realizado en apoyo al equipo, para que sus integrantes puedan atender otros proyectos en paralelo. La autoría de cada rol se mantiene: los planes, el corpus, la primera evaluación y las decisiones son de sus responsables. Este reporte solo registra lo que se hizo para cerrar.

## 1. Punto de partida

La bitácora 03 (JH) dejó el sistema funcionando y con observabilidad completa, pero lejos de las metas de calidad de D7:
- **Precisión:** 50 % (meta ≥ 85 %).
- **Recuperación:** 65 % (meta ≥ 90 %).
- **Abstención:** 67 % (meta 100 %).

Identificó dos límites:
1. **La recuperación:** la ficha correcta quedaba detrás de `metodologia.txt` y `glosario.txt`.
2. **El equipo:** con 7 GB de RAM no cabía un modelo mayor que `qwen2.5:1.5b`.

La bitácora 04 (MJGG) ajustó el conjunto de evaluación con términos más estrictos y la frase D5 en la pregunta 25.

## 2. Qué se hizo

| Tema | Cambio | Dónde |
|---|---|---|
| Recuperación | Modos `vector` (sin cambios), `pais` (prioriza la ficha del país nombrado, usando `alias_paises.csv`) e `hibrida` (`pais` más BM25). Probados con pruebas escritas antes del código. | `app/paises.py`, `app/recuperacion.py`, PR #6 |
| D6 | Nota de promedio simple agregada en código. La nota D3 se trasladó al mismo módulo. | `app/anotaciones.py`, PR #6 |
| Modelo | Configurable con `OLLAMA_MODEL` y `OLLAMA_NUM_CTX`. `OLLAMA_THINK=false` para modelos con razonamiento (qwen3). | `app/main.py`, PR #6 |
| GPU | `docker-compose.gpu.yml` opcional: Ollama en GPU NVIDIA y `qwen2.5:7b` con recuperación híbrida por defecto. El compose base no cambia. | PR #6 y PR de evidencias |
| Evaluación | `--recuperacion` en `evaluacion.py`, registrado en MLflow | PR #6 |
| Corridas | R0–R8 en una RTX 4050 de 6 GB | `docs/evidencias.md`, «Iteración 2» |
| Revisión manual | 30 respuestas de R5 calificadas con la rúbrica del PO. Pendiente de validación del PO. | `docs/evidencias.md` |
| Capturas | Dashboard de Grafana, traza más lenta y comparación de corridas | `docs/img/` |
| Aceptación | Documento de aceptación de riesgos para el docente (cliente del ejercicio) | `docs/aceptacion-riesgos.md` |

**Hallazgo sobre la pregunta 4:** el alias «EE. UU.» ya estaba en `alias_paises.csv` y en la ficha (bitácora 03, punto para el DE). El fallo venía del orden de la recuperación, no de los datos, así que el corpus no se tocó.

## 3. Resultado

Configuración final: **R5**, `qwen2.5:7b` con recuperación híbrida, `top_k=3` y temperatura 0.

| Meta D7 | Objetivo | Iteración 1 | Iteración 2 (R5) |
|---|---|---|---|
| Precisión | ≥ 85 % | 50 % | 80 % |
| Recuperación | ≥ 90 % | 65 % | 87,5 % |
| Abstención | 100 % | 67 % | 100 % ✅ |
| Alucinaciones | 0 | ~10 | 5 |
| MLflow, Prometheus y Grafana | 100 % | 100 % ✅ | 100 % ✅ |

La recuperación híbrida es lo que más mejora el sistema; el modelo mayor ayuda solo cuando recibe el contexto correcto. 4 de las 5 alucinaciones restantes están en indicadores globales y rankings. El detalle está en `docs/evidencias.md`.

## 4. Decisiones registradas en la sesión

| Decisión | Quién | Cuándo |
|---|---|---|
| Agregar `qwen3:8b` como corridas R6 y R7 | Product Owner, en llamada | 2026-11-29 |
| R8 es el último ajuste técnico; después, documento de aceptación de riesgos | Equipo, con el PO | 2026-11-29 |
| El cliente del ejercicio es el docente de la asignatura; el documento va en Markdown y lo firma solo el docente | Equipo | 2026-11-29 |

## 5. Incidencias de la sesión

- **Puerto 5000 ocupado** en el equipo por otro servidor MLflow. MLflow del laboratorio corrió en el puerto 5001 con un override local, no versionado. El repo sigue usando el 5000.
- **Corridas duplicadas:** una primera ejecución del script de corridas no se detuvo y corrió en paralelo con la segunda, mezclando modelos. Esos runs no se borraron (no hubo permiso) y quedan en `Evaluacion_RAG_Green` sin el sufijo `_final`. Solo cuentan los runs `_final`.
- **Codificación en Windows:** `evaluacion.py --mlflow` falla al imprimir el enlace del run en la consola cp1252. Se ejecuta con `PYTHONIOENCODING=utf-8`.

## 6. Pendientes para el cierre

- [ ] **PO:** validar la revisión manual de R5 y revisar el documento de aceptación antes de enviarlo.
- [ ] **Docente:** firmar `docs/aceptacion-riesgos.md`.
- [ ] **PO:** confirmar si `docs/04_Respuesta_Product_Owner_Aprobaciones.md` es un duplicado del 03 (el contenido es idéntico) y retirarlo si lo es.
- [ ] **Equipo:** fusionar el PR #6 antes del PR de evidencias, porque este último incluye sus commits.
- [ ] **Antes de compartir fuera de la asignatura:** verificar la licencia de los datos (el repo del ETL no tiene LICENSE).
