-- Generado por export_to_s3.py --write-ddl a partir de los esquemas de Python.
-- No editar a mano: cambia VIDEO_COLUMNS / COMMENT_COLUMNS y vuelve a generarlo.
-- Particiones por proyeccion: Athena no necesita MSCK REPAIR ni crawlers.

DROP TABLE IF EXISTS {{SILVER_DB}}.videos;

CREATE EXTERNAL TABLE {{SILVER_DB}}.videos (
  `video_id` string COMMENT 'ID de YouTube del video (llave primaria)',
  `title` string COMMENT 'Titulo del video',
  `channel_id` string COMMENT 'ID del canal',
  `subscriber_count` bigint COMMENT 'Suscriptores del canal; NULL si el canal los oculta',
  `published_date` date COMMENT 'Fecha de publicacion (UTC)',
  `month` int COMMENT 'Mes de publicacion (1-12)',
  `age_days` int COMMENT 'Dias entre la publicacion y la descarga',
  `duration_s` double COMMENT 'Duracion en segundos',
  `format` string COMMENT 'short (<1 min), mid (1-10 min) o long (>10 min)',
  `category` string COMMENT 'Subtopico asignado por reglas sobre titulo y tags',
  `views` bigint COMMENT 'Vistas al momento de la descarga',
  `likes` bigint COMMENT 'Likes; NULL si el creador los oculta (no se imputan como 0)',
  `comment_count` bigint COMMENT 'Comentarios totales; NULL si estan desactivados',
  `is_mature` boolean COMMENT 'TRUE si el video tiene la edad minima para medir velocidad',
  `daily_velocity` double COMMENT 'Vistas por dia; NULL si el video no es maduro',
  `engagement_ratio` double COMMENT '(likes + comentarios) / vistas x 100; NULL si no aplica',
  `like_rate` double COMMENT 'likes / vistas x 100',
  `comment_rate` double COMMENT 'comentarios / vistas x 100',
  `rvi` double COMMENT 'Relative Velocity Index: velocidad / mediana de su periodo y edad',
  `rvi_quintile` int COMMENT 'Quintil del RVI (0-4); -1 si no aplica',
  `sentiment_index` double COMMENT 'Sentimiento medio de comentarios organicos (-100 a 100)',
  `comments_scored` int COMMENT 'Comentarios organicos en ingles puntuados',
  `positive_comments` int COMMENT 'Comentarios clasificados como positivos',
  `neutral_comments` int COMMENT 'Comentarios clasificados como neutrales',
  `negative_comments` int COMMENT 'Comentarios clasificados como negativos',
  `promo_comments` int COMMENT 'Comentarios promocionales coordinados detectados',
  `snapshot_date` date COMMENT 'Fecha de descarga de la API'
)
COMMENT 'Silver: 1 fila por video analizado (filtros de idioma, relevancia y duplicados ya aplicados).'
PARTITIONED BY (`period` string COMMENT 'prev = 2025 YTD (ene-sep), curr = 2026 YTD (ene-sep)')
STORED AS PARQUET
LOCATION 's3://{{BUCKET}}/silver/videos/'
TBLPROPERTIES (
  'parquet.compression' = 'SNAPPY',
  'projection.enabled' = 'true',
  'projection.period.type' = 'enum',
  'projection.period.values' = 'prev,curr',
  'storage.location.template' = 's3://{{BUCKET}}/silver/videos/period=${period}/'
);

DROP TABLE IF EXISTS {{SILVER_DB}}.comments;

CREATE EXTERNAL TABLE {{SILVER_DB}}.comments (
  `comment_id` string COMMENT 'Hash estable del comentario (no reversible al texto)',
  `video_id` string COMMENT 'Video al que pertenece (llave foranea a videos)',
  `compound` double COMMENT 'Puntaje VADER del comentario (-1 a 1)',
  `sentiment_class` string COMMENT 'positive, neutral o negative',
  `likes` bigint COMMENT 'Likes del comentario',
  `snapshot_date` date COMMENT 'Fecha de descarga de la API'
)
COMMENT 'Silver: 1 fila por comentario organico en ingles puntuado con VADER. Sin texto ni autor.'
PARTITIONED BY (`period` string COMMENT 'prev = 2025 YTD (ene-sep), curr = 2026 YTD (ene-sep)')
STORED AS PARQUET
LOCATION 's3://{{BUCKET}}/silver/comments/'
TBLPROPERTIES (
  'parquet.compression' = 'SNAPPY',
  'projection.enabled' = 'true',
  'projection.period.type' = 'enum',
  'projection.period.values' = 'prev,curr',
  'storage.location.template' = 's3://{{BUCKET}}/silver/comments/period=${period}/'
);
