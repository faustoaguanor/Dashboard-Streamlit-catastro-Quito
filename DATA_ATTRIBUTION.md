# Atribucion y uso de datos

## Fuente

Los datos utilizados para generar los agregados visualizados en este dashboard corresponden a registros catastrales historicos del Distrito Metropolitano de Quito para el periodo 2010-2022.

## Uso

Los datos fueron utilizados con fines academicos en el marco de un proyecto final de Big Data.

## Transformaciones realizadas

El conjunto original fue procesado mediante un flujo Big Data que incluyo:

- ingesta hacia HDFS;
- carga raw en PostgreSQL;
- limpieza y transformacion con Spark;
- normalizacion de decimales con coma;
- conversion de tipos numericos;
- validacion de granularidad;
- agregacion por anio, parroquia, uso y destino economico;
- exportacion de resultados agregados para visualizacion.

## Datos incluidos en este repositorio

Este repositorio incluye solo resultados agregados derivados del procesamiento.

No incluye los CSV crudos originales por razones de tamano, reproducibilidad de despliegue y separacion entre procesamiento Big Data y visualizacion.

## Responsabilidad

Las interpretaciones, calculos, visualizaciones y conclusiones presentadas en el dashboard son responsabilidad del autor del proyecto.

La licencia MIT del repositorio aplica al codigo fuente desarrollado, no a los datos originales.
