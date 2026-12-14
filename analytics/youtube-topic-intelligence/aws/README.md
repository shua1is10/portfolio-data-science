# YouTube Topic Intelligence en AWS

Extensión del pipeline de YouTube Topic Intelligence a un data lake en AWS. Los datos que hoy se procesan en local se publican en S3 con arquitectura **medallion**, se catalogan en Glue y se consultan con **Athena**. La capa gold queda en tablas **Apache Iceberg**.

```
YouTube Data API v3
        │  scripts/extract_and_process.py (ingesta, limpieza, NLP)
        ▼
export_to_s3.py ── compuerta de calidad (17 pruebas) ──► si falla, no se escribe nada
        │
        ├─► s3://<lake>/bronze/   JSON crudo de la API, comprimido. Expira a los 90 días.
        ├─► s3://<lake>/silver/   Parquet tipado, particionado por periodo:
        │                           videos (375 filas), comments (5,459 filas)
        │                           + _manifests/ con esquema, conteos y pruebas por corrida
        ▼
run_athena.py sql/01_silver_tables.sql    tablas externas con proyección de particiones
run_athena.py sql/02_gold_tables.sql      CTAS a Iceberg: kpi_by_period, format_mix,
        │                                 category_performance
        ▼
s3://<lake>/gold/   agregados de negocio: fuente única para dashboards y agentes
```

## Decisiones de diseño

- **Infraestructura como código.** Todo se crea con [`infra/template.yaml`](infra/template.yaml) (CloudFormation): bucket del lake, bucket de resultados de Athena, bases de datos de Glue y workgroup.
- **Seguridad por defecto.** Los buckets son privados, están cifrados (SSE-S3) y rechazan conexiones sin TLS. El workgroup limita cada consulta a 1 GiB escaneado para evitar costos inesperados.
- **Gobierno de datos.** El texto de los comentarios es de terceros. Por eso bronze expira a los 90 días, y silver guarda solo un hash del comentario, su puntaje de sentimiento y sus likes, nunca el texto ni el autor.
- **Calidad antes de publicar.** `export_to_s3.py` valida unicidad, dominios, rangos, llaves foráneas y que los conteos de silver cuadren con el pipeline. Si una prueba falla, la corrida se detiene antes de escribir.
- **Metadatos para personas y agentes.** Cada columna tiene una descripción que viaja al `COMMENT` de la DDL de Athena y al manifiesto de cada corrida. La DDL de silver se genera desde los esquemas de Python (`--write-ddl`), así que hay una sola fuente de verdad.
- **Sin crawlers ni `MSCK REPAIR`.** Las particiones se resuelven con proyección de particiones de Athena.
- **Idempotencia.** Cada corrida reemplaza su prefijo en silver, y cada tabla gold se reconstruye con `DROP` + `CTAS`.

## Requisitos

- El entorno del proyecto (`analytics/.venv`) con `analytics/requirements.txt` instalado.
- Las dependencias de esta extensión:

```bash
analytics/.venv/bin/pip install -r analytics/youtube-topic-intelligence/aws/requirements.txt
```

- El crudo de la API en `data/raw/youtube_topic_raw.json`. Si no existe, el pipeline lo descarga con `YOUTUBE_API_KEY`.
- Para la parte en la nube: una cuenta de AWS y la AWS CLI configurada (`aws configure` o un perfil en `AWS_PROFILE`).

## 1. Probar todo sin AWS

Genera la misma estructura del lake en `aws/_build/` (ignorada por git) y ejecuta los SQL de gold y de análisis en DuckDB:

```bash
analytics/.venv/bin/python analytics/youtube-topic-intelligence/aws/export_to_s3.py --dry-run
```

```bash
analytics/.venv/bin/python analytics/youtube-topic-intelligence/aws/local_check.py
```

`local_check.py` traduce lo poco que cambia entre Athena y DuckDB (las propiedades de Iceberg del CTAS y `approx_percentile`). Sirve para detectar errores de lógica antes de gastar en Athena.

## 2. Desplegar la infraestructura

```bash
aws cloudformation deploy --stack-name yti-data-lake --template-file analytics/youtube-topic-intelligence/aws/infra/template.yaml
```

```bash
aws cloudformation describe-stacks --stack-name yti-data-lake --query "Stacks[0].Outputs" --output table
```

El segundo comando muestra el nombre del bucket (`DataLakeBucketName`), que se usa en los pasos siguientes.

## 3. Publicar los datos y construir las tablas

```bash
export YTI_S3_BUCKET=<DataLakeBucketName>
```

```bash
analytics/.venv/bin/python analytics/youtube-topic-intelligence/aws/export_to_s3.py
```

```bash
cd analytics/youtube-topic-intelligence/aws && ../../.venv/bin/python run_athena.py sql/01_silver_tables.sql sql/02_gold_tables.sql sql/03_analysis.sql
```

`run_athena.py` ejecuta cada sentencia en orden, imprime los resultados de los `SELECT` y reporta los datos escaneados con su costo aproximado. Si usaste otro `ProjectName` en el template, define también `YTI_ATHENA_WORKGROUP`, `YTI_SILVER_DB` y `YTI_GOLD_DB`.

## Preguntas que responde `sql/03_analysis.sql`

1. Cuánto cambió la mezcla de formatos de un año a otro. El formato largo pasa de 43.9% a 67.0% de los videos y los Shorts de 32.6% a 12.2%, lo mismo que reporta el caso de estudio.
2. Qué subtópicos generan más interacción en 2026 y cómo se movieron contra 2025.
3. Qué videos de 2026 tienen más alcance relativo a su edad (RVI).
4. Cómo se distribuye el sentimiento de los comentarios por formato y periodo.

## Costo

Con este volumen (menos de 1 MB entre todas las capas), una corrida completa escanea unos pocos MB en Athena. El costo es de fracciones de centavo de dólar, más el almacenamiento en S3, que también es mínimo. Para no dejar nada activo:

```bash
aws s3 rm s3://$YTI_S3_BUCKET --recursive
```

```bash
aws cloudformation delete-stack --stack-name yti-data-lake
```

El bucket del lake tiene `DeletionPolicy: Retain` para no perder datos por accidente: después de vaciarlo y borrar el stack, elimínalo con `aws s3 rb s3://$YTI_S3_BUCKET`. Como tiene versionado, si `rb` falla, borra primero las versiones anteriores desde la consola de S3.

## Archivos

| Archivo | Qué hace |
|---|---|
| `infra/template.yaml` | Infraestructura en CloudFormation |
| `export_to_s3.py` | Construye bronze y silver, corre la compuerta de calidad y escribe el manifiesto |
| `sql/01_silver_tables.sql` | DDL de silver (generada con `export_to_s3.py --write-ddl`) |
| `sql/02_gold_tables.sql` | Tablas gold en Iceberg (CTAS) |
| `sql/03_analysis.sql` | Consultas de negocio |
| `run_athena.py` | Ejecuta archivos SQL en Athena |
| `local_check.py` | Ejecuta los SQL sobre el build local con DuckDB |
| `sql_utils.py` | Lectura de SQL, placeholders y separación de sentencias |
