# Procedencia del snapshot Gold

| Campo | Valor |
|---|---|
| Repo de origen | https://github.com/AndreLopezRendon/Laboratorio-Apache-Airflow- (el ETL Green Data; en los planes aparece como `Laboratorio-MLOps-green-data-etl`) |
| Fuente oficial (D4) | Rama `feat/airflow-medallion-alignment`, commit `684fba9829b4ec9625cfae5690ca5cd4e9e1d95d` (2026-11-23) |
| Commit desde el que se copió | `aa4c813818344b8c773f79811b3a458e3916b45f` (merge del PR #1 del ETL en `main`, 2026-11-23) |
| Copia local usada | `C:\Airflow\Laboratorio-Apache-Airflow-` |
| Fecha de copia | 2026-11-24 |
| Copiado por | Majo (Data Engineer) |

## Por qué la copia cumple D4

La decisión D4 del Product Owner (23/11/2026) fija `feat/airflow-medallion-alignment` como única fuente válida. El merge `aa4c813` tiene **el mismo árbol de archivos** que `684fba9`, así que los dos CSV son byte a byte los de la rama oficial:

| Archivo en el ETL | Copia aquí | Blob git (igual en `684fba9` y `aa4c813`) | SHA-256 de la copia |
|---|---|---|---|
| `data/gold/gold_final.csv` | `datos/fuente/gold_final.csv` | `38a5d6d99a56dca570d7a5a2ed2f3c57069f5b41` | `0b17b1d70959b4a49d7f6031b5e9491445bc3365d128702397b095fdc263705e` |
| `reports/kpis.csv` | `datos/fuente/kpis.csv` | `492b34314a26d7d983f08cc03f4aa3d8875e5dc5` | `c49f4fb822bd5b816a134dbd2b547cb7bd48d601f27826db4c0b0fdf49bb985d` |

La igualdad de árboles es entre `684fba9` y `aa4c813`. Después, el `main` del ETL siguió avanzando (por ejemplo `b6148e5`, que agrega documentos del Product Owner) sin cambiar estos dos CSV. Para reproducir, usa siempre `684fba9`, no la punta de `main`.

Las copias tienen saltos de línea LF, como en el commit. En un clon de Windows con `core.autocrlf` los archivos del árbol de trabajo tienen CRLF; por eso hay que sacarlos del commit con `git show` y no copiarlos del árbol de trabajo.

## Cómo reproducirlo

En PowerShell 5.1, `>` escribe UTF-16 y `Set-Content` puede cambiar los saltos de línea, así que la redirección se hace con `cmd`, que copia los bytes sin tocarlos:

```powershell
$ETL = "C:\Airflow\Laboratorio-Apache-Airflow-"
git -C $ETL fetch origin
cmd /c "git -C $ETL show 684fba9:data/gold/gold_final.csv > datos\fuente\gold_final.csv"
cmd /c "git -C $ETL show 684fba9:reports/kpis.csv > datos\fuente\kpis.csv"

# Comprueba que los bytes son los de la tabla de arriba
Get-FileHash -Algorithm SHA256 datos\fuente\gold_final.csv, datos\fuente\kpis.csv
python scripts\validar_gold.py
```

Si el SHA-256 no coincide con la tabla, no sigas: los archivos cambiaron en la conversión o en el origen.

Son datos de laboratorio, no estadísticas oficiales. El repo ETL no tiene LICENSE (plan-equipo, advertencia 6).
