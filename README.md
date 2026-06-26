# Dashboard Catastro Quito 2010-2022

Dashboard interactivo desarrollado en Streamlit para visualizar resultados agregados del procesamiento Big Data de registros catastrales historicos del Distrito Metropolitano de Quito.

La aplicacion resume indicadores de evolucion catastral, distribucion territorial, uso del suelo, calidad de datos y una ventana descriptiva de quiebre 2018-2022.

## Objetivo

Presentar de forma visual e interpretable los resultados generados previamente mediante un flujo Big Data con HDFS, Spark, Hive y PostgreSQL.

El dashboard responde preguntas como:

- Como evoluciono el valor catastral total entre 2010 y 2022?
- Que parroquias concentran mayor valor catastral?
- Que parroquias tienen mayor valor catastral por metro cuadrado?
- Que usos principales y destinos economicos dominan el catastro?
- Que problemas de calidad afectan el analisis?
- Existe un posible quiebre descriptivo alrededor de 2020?

## Fuente de datos

Los datos originales corresponden a archivos catastrales historicos del Distrito Metropolitano de Quito para el periodo 2010-2022.

Por restricciones de tamano y buenas practicas de publicacion, este repositorio **no incluye los CSV crudos originales**. La aplicacion utiliza solo resultados agregados generados previamente por Spark.

## Atribucion de datos

Datos catastrales historicos del Distrito Metropolitano de Quito, utilizados con fines academicos para el proyecto final de la asignatura Big Data.

La responsabilidad por el procesamiento, limpieza, agregacion, visualizacion e interpretacion de los datos corresponde al autor del proyecto.

## Metodologia resumida

El procesamiento completo se realizo fuera de Streamlit mediante una arquitectura Big Data local:

1. Ingesta de archivos CSV historicos.
2. Almacenamiento en HDFS.
3. Carga raw en PostgreSQL como fuente relacional auxiliar.
4. Procesamiento distribuido con Spark.
5. Limpieza de formatos numericos regionales, nulos y areas no validas.
6. Escritura de datos curados en Parquet.
7. Creacion de tabla externa en Hive.
8. Exportacion de agregados analiticos para visualizacion.

Streamlit Cloud solo ejecuta la capa de visualizacion. No ejecuta Spark, Hadoop ni Hive.

## Estructura del repositorio

```text
.
├── scripts/
│   └── app_streamlit.py
├── output/
│   └── resultados/
│       ├── resumen_anual_csv/
│       ├── top_parroquias_2022_csv/
│       ├── top_valor_m2_parroquia_2022_csv/
│       ├── crecimiento_parroquia_csv/
│       ├── uso_anio_csv/
│       ├── destino_economico_2022_csv/
│       ├── calidad_csv/
│       ├── granularidad_csv/
│       └── derechos_anio_csv/
├── .streamlit/
│   └── config.toml
├── requirements.txt
├── LICENSE
└── README.md
```

## Datos usados por la aplicacion

La app lee archivos generados por Spark en formato CSV distribuido. Cada carpeta contiene archivos `part-*.csv`.

Ejemplo:

```text
output/resultados/resumen_anual_csv/part-00000-....csv
```

La funcion de lectura busca automaticamente los archivos `part-*.csv` dentro de cada carpeta de resultados.

## Ejecucion local

Instalar dependencias:

```powershell
pip install -r requirements.txt
```

Ejecutar la aplicacion:

```powershell
streamlit run scripts/app_streamlit.py
```

## Despliegue en Streamlit Cloud

Al crear la aplicacion en Streamlit Cloud, usar:

```text
scripts/app_streamlit.py
```

como `Main file path`.

## Limitaciones

- Los resultados son descriptivos, no causales.
- El analisis de quiebre 2018-2022 no atribuye la caida observada a un evento externo especifico.
- Los indicadores por metro cuadrado se calculan solo sobre predios con area valida.
- La trazabilidad predio a predio entre anios puede verse afectada por fusiones, subdivisiones o recatastros.
- La aplicacion no contiene los datos crudos originales, solo agregados analiticos.

## Licencia

El codigo fuente de este repositorio se publica bajo licencia MIT. Ver [LICENSE](LICENSE).

La licencia MIT aplica al codigo desarrollado para el dashboard, no necesariamente a los datos originales utilizados como fuente.
