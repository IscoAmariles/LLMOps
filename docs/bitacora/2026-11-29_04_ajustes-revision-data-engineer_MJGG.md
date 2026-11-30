# Bitácora 04 · Reporte de ejecución · Data Engineer · Ajustes de la revisión del PR #2, evaluación y recuperación

**Proyecto:** Laboratorio LLMOps, RAG de datos verdes  
**Fecha:** 2026-11-29  
**Elaborado por:** MJGG  
**Rol:** Data Engineer  
**Rama:** `fix/de-ajustes-revision` · **PR:** de seguimiento al [#2](https://github.com/IscoAmariles/LLMOps/pull/2)  
**Origen:** [comentario de revisión del PR #2](https://github.com/IscoAmariles/LLMOps/pull/2#issuecomment-7181723134) y pendientes 1 a 3 del Scrum Master  
**Trabajo preparado con asistencia de Claude Code; los commits y el PR los hace MJGG.**

## 1. Pendiente 1: ajustes del PR #2

| # | Pedido en la revisión | Qué se hizo | Evidencia |
|---|---|---|---|
| 1 (alta) | C10 daba PASS con `kpis.csv` vacío | C10 falla si el archivo no existe, está vacío, solo tiene cabecera, si falta o se repite un KPI, o si no hay filas numéricas. El generador también se detiene si no hay KPIs | `scripts/validar_gold.py`, `scripts/generar_documentos.py`; pruebas `test_kpis_solo_cabecera_falla_c10`, `test_kpis_inexistente_falla_c10`, `test_kpi_repetido_falla_c10`, `test_falla_con_kpis_vacio` |
| 2 (alta) | Tolerancias demasiado amplias | C7, C8 y C10 usan `1e-9`. `tests/conftest.py` usa precisión completa. Pruebas de fallo nuevas para C5, C7 y C8, incluido el caso de una participación algo desviada y una razón redondeada | `test_participacion_algo_desviada_falla_c7`, `test_razon_redondeada_falla_c8`, `test_kpi_con_desviacion_pequena_falla_c10`, `test_consumo_*_falla_c5` |
| 3 (media) | Fichas huérfanas | El generador borra los `pais_*.txt` que ya no están en el Gold y termina con error si hay cualquier otro `.txt` ajeno en `documentos/` | `test_elimina_fichas_huerfanas`, `test_otros_txt_en_la_carpeta_terminan_con_error` |
| 4 (media) | Comandos de `PROCEDENCIA.md` en PowerShell 5.1 | Redirección con `cmd /c` (copia los bytes) y verificación con `Get-FileHash` contra la tabla de SHA-256. **Pendiente de probar en Windows** | `datos/fuente/PROCEDENCIA.md` |
| 5 (baja) | Contrato y validador no coincidían | Nuevos controles C11 (coordenadas) y C12 (`Income_Level`). El contrato aclara que `Unknown` no puede aparecer en este snapshot y que `Region` no se valida | `docs/contrato-datos.md`; `test_coordenadas_fuera_de_rango_fallan_c11`, `test_nivel_de_ingreso_desconocido_falla_c12` |
| 6 (baja) | `validar_evaluacion.py` | Falla con un CSV de solo cabecera; mensaje claro si el archivo no existe; los términos numéricos no coinciden dentro de otro número (`9.0` ya no coincide con `29.0`, `200` no coincide con `1200`) | `test_solo_cabecera_falla`, `test_archivo_inexistente_da_mensaje_claro`, `test_contiene_termino` |
| 7 (baja) | Documentación | `PROCEDENCIA.md` y la bitácora 01 precisan que la igualdad de árboles es entre `684fba9` y `aa4c813`, y que los comandos usan `684fba9` (D4). `docs/README.md` ya enlazaba el contrato y la bitácora | `datos/fuente/PROCEDENCIA.md`, bitácora 01 |

Resultado: **12 de 12 controles en PASS** con el snapshot actual (antes 10 de 10; los datos no cambiaron) y **51 pruebas en verde** (antes 32).

Hallazgo al aplicar el punto 6: el término `10|30` de la pregunta 23 solo «coincidía» porque `10` estaba dentro de `0.10`. Se corrigió en el documento: `metodologia.txt` ahora dice los umbrales también en porcentaje («≥ 0.10 (10 %) y < 0.30 (30 %)»). Es el único documento del corpus que cambia.

## 2. Pendiente 2: revisión de las respuestas esperadas

Se revisaron las 30 filas de `datos/preguntas_evaluacion_green.csv` contra los documentos y las decisiones aprobadas por el PO (`docs/04_Respuesta_Product_Owner_Aprobaciones.md`). Los `id`, `tipo` y `pregunta` no cambian.

| id | Cambio | Motivo |
|---|---|---|
| 25 (Italia) | `respuesta_esperada` = «El país consultado no se encuentra incluido en el dataset utilizado por este asistente.»; `terminos_clave` = `no se encuentra incluido` | Frase aprobada en D5 para país fuera del dataset |
| 11, 14 | `6|Green`, `9|Critical` | Un número suelto (`6`, `9`) aparece en casi cualquier respuesta; con el estado se exige que hable del conteo correcto |
| 20 | `3|Critical` | Mismo motivo |
| 15, 16, 17 | `Noruega|90.9`, `Estados Unidos|1.7`, `China|3000` | Con solo el nombre, una respuesta con la cifra equivocada pasaba (en la línea base, Noruega con 35.4 %) |

Las demás 23 filas se revisaron y quedan igual: sus respuestas esperadas coinciden con las fichas, el ranking, los resúmenes y la metodología. `python scripts/validar_evaluacion.py` pasa.

Efecto esperado en la evaluación del LLM Engineer: el chequeo automático de términos será más estricto en 7 preguntas, así que la cifra automática puede bajar aunque las respuestas no cambien. La clasificación manual no se ve afectada.

## 3. Pendiente 3: recuperación de la pregunta 4 («EE. UU.»)

**Lo que dice el PR #4:** con `top_k=3` la pregunta 4 no trae `pais_USA.txt` y el modelo se abstiene. Además, `metodologia.txt`, `glosario.txt` y `resumen_por_region.txt` superan en similitud a la ficha correcta en varias preguntas (Noruega quedó 4.ª).

**Lo que se revisó del lado del corpus:**

- La ficha sí contiene el alias: su primera línea es «Ficha de país: Estados Unidos (United States), código USA. También conocido como: EE. UU., EEUU, EE.UU., Estados Unidos de América.» No es un problema de alias faltante.
- La pregunta 4 combina «consumo de energía», que aparece en `glosario.txt` (entrada `Energy_Consumption`) y en `kpis.txt`, con una abreviatura con puntos y espacios («EE. UU.») que pesa poco en el embedding. El texto genérico gana.
- `app/rag.py` llama a `nomic-embed-text` sin los prefijos de tarea que pide ese modelo (`search_query: ` para la pregunta y `search_document: ` para cada fragmento). Sin ellos, el modelo compara la pregunta y los documentos como textos del mismo tipo, y los documentos que más repiten las palabras de la pregunta (glosario, metodología) suben. **Es la primera causa a descartar**, y el cambio es del LLM Engineer.

**No se pudo medir aquí:** el entorno de trabajo no tiene acceso a Ollama ni a los modelos, así que estas son hipótesis, no resultados. Hay que confirmarlas con el índice real.

**Propuesta para coordinar con Jean (LLM Engineer), en este orden:**

1. Agregar los prefijos de `nomic-embed-text`, reindexar y repetir la línea base. Es un cambio de dos líneas y no toca el corpus.
2. Si `glosario.txt` y `metodologia.txt` siguen desplazando a las fichas: probar indexarlos con el chunker por párrafos (cada entrada en su fragmento) o, como experimento, moverlos a una subcarpeta para que no se indexen y medir qué pasa con las preguntas 23 y 24, que sí los necesitan.
3. Si la pregunta 4 sigue fallando: detectar el país con `datos/alias_paises.csv` antes de recuperar (ya propuesto en el PR #4). La tabla de alias tiene «EE. UU.», «EEUU», «EE.UU.» y «USA».

El DE no cambia el texto de glosario ni metodología hasta tener esa medición, para no mover dos variables a la vez.

## 4. Para el seguimiento del Scrum Master

| Pendiente | Estado al 2026-11-29 | Siguiente acción |
|---|---|---|
| 1. Ajustes del PR #2 | Hecho en la rama `fix/de-ajustes-revision` | Revisión y merge del PR de seguimiento. Probar en Windows los comandos de `PROCEDENCIA.md` |
| 2. Conjunto de evaluación | Revisado; 7 filas ajustadas, incluida la 25 | Que el LLM Engineer repita su corrida con el CSV nuevo |
| 3. Recuperación «EE. UU.» | Analizado; hipótesis sin medir | Jean prueba los prefijos de `nomic-embed-text` y reporta |
| 4. Cambios del banco | No aplica por ahora | Si el PO cambia el banco, actualizar la evaluación con los mismos `id` |

Riesgos:

- El PR #4 también agrega una fila al índice de la bitácora; quien haga merge segundo tendrá un conflicto pequeño en `docs/bitacora/README.md`.
- Las fichas usan una nota más corta que la frase D3 aprobada («Los datos utilizados corresponden a información de laboratorio y no poseen unidad de medida ni año documentado.»). El LLM Engineer ya agrega la frase aprobada en código a las respuestas. Si el PO la quiere literal también en los documentos, cabe en las 20 fichas (se simuló), aunque en varias se recortarían alias o la traducción de la región. No se cambió sin esa confirmación.

## 5. Cómo reproducir

```powershell
git checkout fix/de-ajustes-revision
.venv\Scripts\Activate.ps1
python -m pytest                       # 51 passed
python scripts\validar_gold.py         # 12 de 12 controles en PASS
python scripts\generar_documentos.py   # 27 documentos ... (0 con cambios)
python scripts\validar_evaluacion.py   # PASS
```
