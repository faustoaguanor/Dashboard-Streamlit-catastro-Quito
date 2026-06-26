# Dashboard Catastro Quito 2010-2022

Dashboard Streamlit con resultados agregados generados previamente mediante Spark sobre HDFS.

## Archivo principal

```text
scripts/app_streamlit.py
```

## Datos incluidos

La aplicacion lee resultados agregados desde:

```text
output/resultados/
```

No incluye los CSV crudos originales del catastro. El procesamiento pesado se realizo previamente en el entorno Big Data local con Docker, HDFS, Spark, Hive y PostgreSQL.

## Ejecucion local

```powershell
pip install -r requirements.txt
streamlit run scripts/app_streamlit.py
```

## Streamlit Cloud

Al crear la app en Streamlit Cloud, usar:

```text
scripts/app_streamlit.py
```

como `Main file path`.
