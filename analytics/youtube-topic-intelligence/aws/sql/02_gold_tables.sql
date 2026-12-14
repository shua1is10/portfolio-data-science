-- Capa gold: agregados de negocio en Apache Iceberg, construidos con CTAS sobre silver.
-- Cada tabla se reconstruye completa en cada corrida (DROP + CTAS), asi que el script es
-- idempotente. Son la fuente unica para el dashboard y para consultas de agentes.
-- Placeholders: {{BUCKET}}, {{SILVER_DB}}, {{GOLD_DB}} (los reemplaza run_athena.py).

-- KPIs principales por periodo -------------------------------------------------------
DROP TABLE IF EXISTS {{GOLD_DB}}.kpi_by_period;

CREATE TABLE {{GOLD_DB}}.kpi_by_period
WITH (table_type = 'ICEBERG', is_external = false,
      location = 's3://{{BUCKET}}/gold/kpi_by_period/')
AS
SELECT
  period,
  COUNT(*)                                                         AS videos,
  SUM(views)                                                       AS total_views,
  ROUND(approx_percentile(duration_s, 0.5) / 60, 2)                AS median_duration_min,
  ROUND(approx_percentile(engagement_ratio, 0.5), 3)               AS median_engagement_pct,
  SUM(comments_scored)                                             AS comments_scored,
  ROUND(100.0 * SUM(negative_comments) / NULLIF(SUM(comments_scored), 0), 2) AS negative_comment_pct,
  ROUND(100.0 * COUNT_IF(promo_comments > 0) / COUNT(*), 2)        AS videos_with_promo_pct
FROM {{SILVER_DB}}.videos
GROUP BY period;

-- Mezcla de formatos (short / mid / long) por periodo ---------------------------------
DROP TABLE IF EXISTS {{GOLD_DB}}.format_mix;

CREATE TABLE {{GOLD_DB}}.format_mix
WITH (table_type = 'ICEBERG', is_external = false,
      location = 's3://{{BUCKET}}/gold/format_mix/')
AS
SELECT
  period,
  format,
  COUNT(*)                                                         AS videos,
  ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY period), 2) AS share_pct,
  ROUND(approx_percentile(duration_s, 0.5) / 60, 2)                AS median_duration_min,
  ROUND(approx_percentile(engagement_ratio, 0.5), 3)               AS median_engagement_pct,
  ROUND(approx_percentile(rvi, 0.5), 3)                            AS median_rvi
FROM {{SILVER_DB}}.videos
GROUP BY period, format;

-- Desempeno por subtopico --------------------------------------------------------------
DROP TABLE IF EXISTS {{GOLD_DB}}.category_performance;

CREATE TABLE {{GOLD_DB}}.category_performance
WITH (table_type = 'ICEBERG', is_external = false,
      location = 's3://{{BUCKET}}/gold/category_performance/')
AS
SELECT
  period,
  category,
  COUNT(*)                                                         AS videos,
  ROUND(approx_percentile(engagement_ratio, 0.5), 3)               AS median_engagement_pct,
  ROUND(approx_percentile(rvi, 0.5), 3)                            AS median_rvi,
  ROUND(AVG(sentiment_index), 2)                                   AS avg_sentiment_index,
  ROUND(100.0 * SUM(negative_comments) / NULLIF(SUM(comments_scored), 0), 2) AS negative_comment_pct
FROM {{SILVER_DB}}.videos
GROUP BY period, category;
