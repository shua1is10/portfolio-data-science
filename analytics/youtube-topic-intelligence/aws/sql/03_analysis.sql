-- Preguntas de negocio sobre gold y silver. Cada consulta responde una pregunta concreta
-- del caso de estudio y se puede correr por separado.

-- 1. Cuanto cambio la mezcla de formatos de un ano a otro (puntos porcentuales)
SELECT
  format,
  MAX(CASE WHEN period = 'prev' THEN share_pct END)                     AS share_2025_pct,
  MAX(CASE WHEN period = 'curr' THEN share_pct END)                     AS share_2026_pct,
  ROUND(MAX(CASE WHEN period = 'curr' THEN share_pct END)
      - MAX(CASE WHEN period = 'prev' THEN share_pct END), 2)           AS change_pp
FROM {{GOLD_DB}}.format_mix
GROUP BY format
ORDER BY change_pp DESC;

-- 2. Que subtopicos generan mas interaccion en 2026 y como se movieron contra 2025
SELECT
  c.category,
  c.videos                                                              AS videos_2026,
  c.median_engagement_pct                                               AS engagement_2026,
  p.median_engagement_pct                                               AS engagement_2025,
  ROUND(c.median_engagement_pct - p.median_engagement_pct, 3)           AS change
FROM {{GOLD_DB}}.category_performance c
LEFT JOIN {{GOLD_DB}}.category_performance p
  ON p.category = c.category AND p.period = 'prev'
WHERE c.period = 'curr'
ORDER BY engagement_2026 DESC;

-- 3. Videos de 2026 con mayor alcance relativo a su edad (RVI) y su interaccion
SELECT
  video_id,
  title,
  format,
  category,
  ROUND(rvi, 2)                                                         AS rvi,
  ROUND(engagement_ratio, 2)                                            AS engagement_pct,
  views
FROM {{SILVER_DB}}.videos
WHERE period = 'curr' AND rvi IS NOT NULL
ORDER BY rvi DESC
LIMIT 10;

-- 4. Distribucion del sentimiento de comentarios por formato y periodo
SELECT
  v.period,
  v.format,
  COUNT(*)                                                              AS comments,
  ROUND(100.0 * COUNT_IF(c.sentiment_class = 'positive') / COUNT(*), 2) AS positive_pct,
  ROUND(100.0 * COUNT_IF(c.sentiment_class = 'negative') / COUNT(*), 2) AS negative_pct,
  ROUND(AVG(c.compound), 3)                                             AS avg_compound
FROM {{SILVER_DB}}.comments c
JOIN {{SILVER_DB}}.videos v
  ON v.video_id = c.video_id AND v.period = c.period
GROUP BY v.period, v.format
ORDER BY v.period, v.format;
