# Aceptación de riesgos: asistente Green Data RAG

| | |
|---|---|
| **Proyecto** | Green Data RAG sobre Plataforma LLMOps (ejercicio académico de la asignatura) |
| **Cliente** | Docente de la asignatura |
| **Versión evaluada** | `qwen2.5:7b` con recuperación híbrida (corrida R5), 29/11/2026 |
| **Preparado por** | Equipo del laboratorio LLMOps (Product Owner, Data Engineer, LLM Engineer y apoyo de cierre) |
| **Estado** | Pendiente de firma del cliente |

## 1. Propósito

La propuesta aprobada el 23/11/2026 (decisión D7) fijó metas de calidad para el asistente. Tras dos iteraciones de mejora, el asistente cumple parte de esas metas y no alcanza otras.

Este documento resume el resultado final y los riesgos que implica usar el asistente en su estado actual. Al firmarlo, el cliente (el docente de la asignatura) **acepta esos riesgos** y recibe el asistente con las condiciones de uso de la sección 6.

## 2. Qué se entrega

Un asistente que responde en español preguntas sobre los 20 países del dataset Green Data: consumo de energía, energía renovable, participación renovable, estado ambiental, región y nivel de ingreso.

- Responde **solo** con los 27 documentos generados a partir de los datos del ETL.
- Cada respuesta muestra los documentos que consultó (campo `fuentes`).
- Toda respuesta con cifras termina con la nota aprobada en D3: *«Los datos utilizados corresponden a información de laboratorio y no poseen unidad de medida ni año documentado.»*
- Las respuestas con promedios aclaran que son promedios simples (D6).
- Cuando no hay información, responde con las frases aprobadas en D5.
- Cada consulta queda registrada: trazas en MLflow, métricas en Prometheus y un panel en Grafana.

Se usa la configuración que obtuvo el mejor resultado en las pruebas:
- **Modelo:** `qwen2.5:7b`.
- **Búsqueda de documentos:** recuperación híbrida, que combina significado y palabras clave y da prioridad a la ficha del país nombrado.
- **Equipo necesario:** una tarjeta gráfica NVIDIA de al menos 6 GB.

## 3. Resultado frente a lo comprometido

Medido con las 30 preguntas de evaluación aprobadas. La precisión se calificó una por una con la rúbrica del Product Owner: correcta, incompleta o inventada.

| Meta aprobada (D7) | Objetivo | Resultado | ¿Se cumple? |
|---|---|---|---|
| Precisión de respuestas | ≥ 85 % | **80 %** (24 de 30) | No |
| Recuperación correcta de fuentes | ≥ 90 % | **87,5 %** (21 de 24) | No |
| Abstenciones correctas | 100 % | **100 %** (6 de 6) | Sí |
| Alucinaciones verificadas | 0 | **5** de 30 respuestas | No |
| Registro en MLflow | 100 % | 100 % | Sí |
| Métricas en Prometheus | 100 % | 100 % | Sí |
| Dashboard de Grafana operativo | 100 % | 100 % | Sí |

**Avance frente a la primera versión**, que usaba un modelo más pequeño en un equipo sin tarjeta gráfica:

| Indicador | Primera versión | Versión entregada |
|---|---|---|
| Precisión | 50 % | 80 % |
| Recuperación | 65 % | 87,5 % |
| Abstenciones correctas | 67 % | 100 % |
| Alucinaciones | ~10 | 5 |

## 4. Dónde es confiable y dónde no

| Tipo de pregunta | Ejemplo | Correctas | Confiabilidad |
|---|---|---|---|
| Dato de un país | «¿Qué participación renovable tiene Noruega?» | 10 de 10 | Alta |
| Explicación de la metodología | «¿Qué condición debe cumplir un país para estar en estado Moderate?» | 2 de 2 | Alta |
| Preguntas sin información | «¿Cuál es la población de Colombia?» | 6 de 6 (se abstiene) | Alta |
| Comparaciones entre regiones o niveles de ingreso | «¿Qué región tiene la mayor participación renovable promedio?» | 3 de 4 | Media |
| Indicadores globales | «¿Cuántos países están en estado Critical?» | 2 de 4 | Baja |
| Rankings | «¿Qué país tiene la menor participación renovable?» | 1 de 4 | Baja |

## 5. Riesgos que se aceptan

| # | Riesgo | Qué puede pasar | Cómo se reduce |
|---|---|---|---|
| 1 | **Respuestas inventadas en indicadores globales, rankings y comparaciones** | En 5 de 30 preguntas el asistente dio una cifra o un país equivocado con total seguridad. Ejemplos: dijo 3 países en estado Critical cuando son 9, y nombró a Francia y Australia como los de menor participación renovable cuando es Estados Unidos (1,7 %). | Verificar estas respuestas contra `kpis.txt` y `ranking_participacion_renovable.txt` antes de usarlas en una decisión o un informe. |
| 2 | **Citas de fuente imprecisas** | El texto de la respuesta a veces cita un archivo equivocado o que no existe. | Para la trazabilidad, usar la lista `fuentes` de la respuesta (los documentos que realmente consultó) y no la cita escrita dentro del texto. |
| 3 | **Unidades agregadas por el modelo** | En una respuesta agregó «%» a un valor de energía que no tiene unidad. | La nota D3 se agrega siempre en código y advierte que no hay unidad. Ignorar cualquier unidad que aparezca en el texto. |
| 4 | **Datos de laboratorio** | Los datos no son estadísticas oficiales, no tienen unidad ni año y no permiten ver cambios en el tiempo. Los umbrales Green, Moderate y Critical son una regla del laboratorio. | No presentar las cifras como oficiales ni compararlas con fuentes externas. |
| 5 | **Licencia de los datos sin verificar** | El repositorio del ETL no declara licencia y no se revisaron los términos de uso de los datos del World Bank. | Usar el asistente solo dentro del ejercicio académico. No publicarlo ni compartirlo fuera de la asignatura hasta verificar la licencia. |
| 6 | **Dependencia del equipo** | La calidad descrita requiere una tarjeta gráfica NVIDIA de al menos 6 GB. En un equipo sin ella, el asistente funciona con el modelo pequeño (`qwen2.5:1.5b`), con unos 13 puntos menos de acierto en la verificación automática (67 % frente a 80 %) y menos abstenciones correctas. | Usar el asistente en un equipo con la tarjeta gráfica indicada. |
| 7 | **Tiempos de respuesta** | Cada respuesta tarda unos 5 a 7 segundos. La primera consulta después de arrancar puede tardar de 1 a 3 minutos mientras se carga el modelo. | Mantener el servicio encendido durante la jornada (el modelo queda cargado 30 minutos entre consultas). |
| 8 | **Evaluación con una muestra pequeña** | Las cifras salen de 30 preguntas. Con preguntas distintas, sobre todo de rankings y agregados, el resultado puede ser peor. | Revisar periódicamente las consultas reales con las trazas de MLflow. |

## 6. Condiciones de uso

1. El asistente es un apoyo de consulta, **no una fuente oficial**. Las cifras de indicadores globales, rankings y comparaciones se verifican antes de usarlas.
2. La trazabilidad se apoya en la lista `fuentes` de cada respuesta y en las trazas de MLflow.
3. El asistente y sus respuestas se usan dentro de la asignatura y no se publican fuera de ella hasta verificar la licencia de los datos (riesgo 5).
4. Si el docente detecta una respuesta inventada, la reporta al equipo con la pregunta exacta para incluirla en la siguiente evaluación.

## 7. Qué haría falta para cumplir todas las metas

No forma parte de esta entrega. Queda como propuesta para una fase posterior:

- **Indicadores globales y rankings calculados en código:** responder estas preguntas con los datos directamente, sin depender de que el modelo encuentre y lea la cifra. Es lo que más se espera que mejore, porque concentra 4 de las 5 respuestas inventadas.
- **Un modelo mayor o un equipo con más memoria gráfica**, para que el modelo razone mejor sobre resúmenes y tablas.
- **Datos con unidad y año documentados**, acordados con quien creó el dataset.

## 8. Evidencia

- Resultados y experimentos: [`docs/evidencias.md`](evidencias.md).
- Revisión pregunta por pregunta de la versión entregada: sección «Iteración 2» de `docs/evidencias.md`.
- Corridas registradas en MLflow: experimento `Evaluacion_RAG_Green`, runs que terminan en `_final`. Versión entregada: `R5_qwen2.5_7b_hibrida_final`.
- Decisiones D1–D7: [`docs/03_Respuesta_Product_Owner_Aprobaciones.md`](03_Respuesta_Product_Owner_Aprobaciones.md).

## 9. Aceptación

El docente de la asignatura, como cliente del ejercicio, declara que:

- Conoce los resultados de la sección 3 y sabe que no se alcanzan las metas de precisión, recuperación y alucinaciones aprobadas en D7.
- Acepta los riesgos de la sección 5.
- Recibe el asistente con las condiciones de uso de la sección 6.

| | |
|---|---|
| **Asignatura** | |
| **Docente** | |
| **Fecha** | |
| **Firma** | |
