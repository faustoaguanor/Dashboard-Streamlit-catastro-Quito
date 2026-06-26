# Nota metodologica

## Arquitectura de procesamiento

El dashboard es la ultima capa de un flujo Big Data. El procesamiento pesado fue realizado previamente en un entorno local con Docker y componentes del ecosistema Hadoop:

- HDFS para almacenamiento distribuido;
- PostgreSQL como fuente relacional raw auxiliar;
- Spark para limpieza, transformacion y agregacion;
- Hive para consulta sobre datos curados en Parquet;
- Streamlit para visualizacion final.

## Capas de datos

```text
Raw      -> CSV originales en HDFS
Curated  -> datos limpios y tipados en Parquet
Analytics -> agregados CSV/Parquet para visualizacion
```

## Consideraciones de calidad

Durante la exploracion se identificaron:

- formato numerico regional con coma decimal;
- valores nulos o vacios;
- areas de terreno no validas;
- campos categoricos heterogeneos;
- limitaciones para trazabilidad predio a predio entre anios.

## Alcance analitico

El dashboard presenta resultados descriptivos:

- evolucion anual del valor catastral;
- rankings por parroquia;
- valor catastral por metro cuadrado;
- distribucion por uso principal y destino economico;
- controles de calidad;
- ventana descriptiva de quiebre 2018-2022.

No se presentan inferencias causales ni predicciones.
