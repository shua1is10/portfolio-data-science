"""
export_to_s3.py
Publica el dataset de YouTube Topic Intelligence en un data lake de S3 con arquitectura
medallion:

  bronze/  crudo de la API tal como llego (JSON comprimido). Expira a los 90 dias (lifecycle).
  silver/  tablas limpias y tipadas en Parquet, particionadas por periodo:
             videos    1 fila por video analizado
             comments  1 fila por comentario organico puntuado (sin texto ni autor)
           + un manifiesto por corrida con esquema, conteos y resultado de las pruebas.
  gold/    agregados de negocio en Iceberg; se construyen en Athena con sql/02_gold_tables.sql.

Antes de subir nada corre una compuerta de calidad de datos: si alguna prueba falla, no se
escribe en S3.

Uso (desde la raiz del repo, con el entorno de analytics/.venv):
  # Sin AWS: escribe la misma estructura en aws/_build/ para revisarla o probarla con DuckDB
  analytics/.venv/bin/python analytics/youtube-topic-intelligence/aws/export_to_s3.py --dry-run

  # Con AWS (credenciales por perfil o variables de entorno estandar de AWS)
  YTI_S3_BUCKET=<bucket> analytics/.venv/bin/python analytics/youtube-topic-intelligence/aws/export_to_s3.py
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable

import pyarrow as pa
import pyarrow.parquet as pq

AWS_DIR = Path(__file__).resolve().parent
PROJECT = AWS_DIR.parent
sys.path.insert(0, str(PROJECT / "scripts"))

from config import FORMATS, PERIODS, RAW_FILE, REPO  # noqa: E402
from extract_and_process import build_features, load_raw  # noqa: E402
import nlp  # noqa: E402

DEFAULT_BUILD_DIR = AWS_DIR / "_build"
SOURCE = "youtube_api"
PERIOD_KEYS = [p.key for p in PERIODS]
FORMAT_KEYS = [f[0] for f in FORMATS]

# -----------------------------------------------------------------------------
# Esquemas silver. La descripcion de cada columna viaja al manifiesto y a los COMMENT de
# la DDL de Athena, para que personas y agentes sepan que significa cada campo.
# -----------------------------------------------------------------------------
VIDEO_COLUMNS: list[tuple[str, pa.DataType, str]] = [
    ("video_id", pa.string(), "ID de YouTube del video (llave primaria)"),
    ("title", pa.string(), "Titulo del video"),
    ("channel_id", pa.string(), "ID del canal"),
    ("subscriber_count", pa.int64(), "Suscriptores del canal; NULL si el canal los oculta"),
    ("published_date", pa.date32(), "Fecha de publicacion (UTC)"),
    ("month", pa.int32(), "Mes de publicacion (1-12)"),
    ("age_days", pa.int32(), "Dias entre la publicacion y la descarga"),
    ("duration_s", pa.float64(), "Duracion en segundos"),
    ("format", pa.string(), "short (<1 min), mid (1-10 min) o long (>10 min)"),
    ("category", pa.string(), "Subtopico asignado por reglas sobre titulo y tags"),
    ("views", pa.int64(), "Vistas al momento de la descarga"),
    ("likes", pa.int64(), "Likes; NULL si el creador los oculta (no se imputan como 0)"),
    ("comment_count", pa.int64(), "Comentarios totales; NULL si estan desactivados"),
    ("is_mature", pa.bool_(), "TRUE si el video tiene la edad minima para medir velocidad"),
    ("daily_velocity", pa.float64(), "Vistas por dia; NULL si el video no es maduro"),
    ("engagement_ratio", pa.float64(), "(likes + comentarios) / vistas x 100; NULL si no aplica"),
    ("like_rate", pa.float64(), "likes / vistas x 100"),
    ("comment_rate", pa.float64(), "comentarios / vistas x 100"),
    ("rvi", pa.float64(), "Relative Velocity Index: velocidad / mediana de su periodo y edad"),
    ("rvi_quintile", pa.int32(), "Quintil del RVI (0-4); -1 si no aplica"),
    ("sentiment_index", pa.float64(), "Sentimiento medio de comentarios organicos (-100 a 100)"),
    ("comments_scored", pa.int32(), "Comentarios organicos en ingles puntuados"),
    ("positive_comments", pa.int32(), "Comentarios clasificados como positivos"),
    ("neutral_comments", pa.int32(), "Comentarios clasificados como neutrales"),
    ("negative_comments", pa.int32(), "Comentarios clasificados como negativos"),
    ("promo_comments", pa.int32(), "Comentarios promocionales coordinados detectados"),
    ("snapshot_date", pa.date32(), "Fecha de descarga de la API"),
]

COMMENT_COLUMNS: list[tuple[str, pa.DataType, str]] = [
    ("comment_id", pa.string(), "Hash estable del comentario (no reversible al texto)"),
    ("video_id", pa.string(), "Video al que pertenece (llave foranea a videos)"),
    ("compound", pa.float64(), "Puntaje VADER del comentario (-1 a 1)"),
    ("sentiment_class", pa.string(), "positive, neutral o negative"),
    ("likes", pa.int64(), "Likes del comentario"),
    ("snapshot_date", pa.date32(), "Fecha de descarga de la API"),
]

PARTITION = ("period", "prev = 2025 YTD (ene-sep), curr = 2026 YTD (ene-sep)")


def _schema(columns: list[tuple[str, pa.DataType, str]]) -> pa.Schema:
    return pa.schema([pa.field(name, dtype, metadata={"description": desc})
                      for name, dtype, desc in columns])


# -----------------------------------------------------------------------------
# DDL de Athena generada desde los mismos esquemas (una sola fuente de verdad).
# -----------------------------------------------------------------------------
ATHENA_TYPES = {pa.string(): "string", pa.int64(): "bigint", pa.int32(): "int",
                pa.float64(): "double", pa.bool_(): "boolean", pa.date32(): "date"}
DDL_FILE = AWS_DIR / "sql" / "01_silver_tables.sql"
TABLE_DESCRIPTIONS = {
    "videos": "Silver: 1 fila por video analizado (filtros de idioma, relevancia y duplicados ya aplicados).",
    "comments": "Silver: 1 fila por comentario organico en ingles puntuado con VADER. Sin texto ni autor.",
}


def render_silver_ddl() -> str:
    parts = [
        "-- Generado por export_to_s3.py --write-ddl a partir de los esquemas de Python.",
        "-- No editar a mano: cambia VIDEO_COLUMNS / COMMENT_COLUMNS y vuelve a generarlo.",
        "-- Particiones por proyeccion: Athena no necesita MSCK REPAIR ni crawlers.",
        "",
    ]
    for name, columns in (("videos", VIDEO_COLUMNS), ("comments", COMMENT_COLUMNS)):
        cols = ",\n".join(f"  `{n}` {ATHENA_TYPES[t]} COMMENT '{d.replace(chr(39), '')}'"
                          for n, t, d in columns)
        parts.append(f"""DROP TABLE IF EXISTS {{{{SILVER_DB}}}}.{name};

CREATE EXTERNAL TABLE {{{{SILVER_DB}}}}.{name} (
{cols}
)
COMMENT '{TABLE_DESCRIPTIONS[name]}'
PARTITIONED BY (`{PARTITION[0]}` string COMMENT '{PARTITION[1]}')
STORED AS PARQUET
LOCATION 's3://{{{{BUCKET}}}}/silver/{name}/'
TBLPROPERTIES (
  'parquet.compression' = 'SNAPPY',
  'projection.enabled' = 'true',
  'projection.period.type' = 'enum',
  'projection.period.values' = '{",".join(PERIOD_KEYS)}',
  'storage.location.template' = 's3://{{{{BUCKET}}}}/silver/{name}/period=${{period}}/'
);
""")
    return "\n".join(parts)


# =============================================================================
# 1. Construccion de tablas silver
# =============================================================================
def _comment_id(video_id: str, index: int, text: str) -> str:
    digest = hashlib.sha256(f"{video_id}|{index}|{text}".encode("utf-8")).hexdigest()
    return digest[:20]


def build_silver(records: list[dict[str, Any]], snapshot: date) -> dict[str, list[dict[str, Any]]]:
    videos: list[dict[str, Any]] = []
    comments: list[dict[str, Any]] = []
    for r in records:
        videos.append({
            "video_id": r["video_id"],
            "title": r["title"],
            "channel_id": r["channel_id"],
            "subscriber_count": r["subscriber_count"],
            "published_date": date.fromisoformat(r["published"]),
            "month": r["month"],
            "age_days": r["age_days"],
            "duration_s": float(r["duration_s"]),
            "format": r["format"],
            "category": r["category"],
            "views": r["views"],
            "likes": r["likes"],
            "comment_count": r["comment_count"],
            "is_mature": r["mature"],
            "daily_velocity": r["daily_velocity"],
            "engagement_ratio": r["engagement_ratio"],
            "like_rate": r["like_rate"],
            "comment_rate": r["comment_rate"],
            "rvi": r["rvi"],
            "rvi_quintile": r["rvi_quintile"],
            "sentiment_index": r["sentiment_index"],
            "comments_scored": r["comments_scored"],
            "positive_comments": r["positive_comments"],
            "neutral_comments": r["neutral_comments"],
            "negative_comments": r["negative_comments"],
            "promo_comments": r["promo_comments"],
            "snapshot_date": snapshot,
            "period": r["period"],
        })
        # Gobierno de datos: el texto y la identidad de quien comenta no salen de la maquina
        # local; a silver solo llegan el hash, el puntaje y los likes.
        for i, c in enumerate(r["_scored_comments"]):
            comments.append({
                "comment_id": _comment_id(r["video_id"], i, c["text"]),
                "video_id": r["video_id"],
                "compound": float(c["compound"]),
                "sentiment_class": nlp.sentiment_class(c["compound"]),
                "likes": int(c.get("likes") or 0),
                "snapshot_date": snapshot,
                "period": r["period"],
            })
    return {"videos": videos, "comments": comments}


# =============================================================================
# 2. Compuerta de calidad de datos
# =============================================================================
@dataclass
class QualityReport:
    results: list[dict[str, Any]] = field(default_factory=list)

    def check(self, name: str, passed: bool, detail: str = "") -> None:
        self.results.append({"check": name, "passed": bool(passed), "detail": detail})

    @property
    def ok(self) -> bool:
        return all(r["passed"] for r in self.results)


def _all(rows: list[dict[str, Any]], pred: Callable[[dict[str, Any]], bool]) -> tuple[bool, int]:
    bad = sum(1 for row in rows if not pred(row))
    return bad == 0, bad


def run_quality_checks(tables: dict[str, list[dict[str, Any]]]) -> QualityReport:
    videos, comments = tables["videos"], tables["comments"]
    rep = QualityReport()

    rep.check("videos_not_empty", len(videos) > 0, f"{len(videos)} filas")
    dup = [k for k, n in Counter(v["video_id"] for v in videos).items() if n > 1]
    rep.check("videos_unique_video_id", not dup, f"{len(dup)} duplicados")
    for name, pred in [
        ("videos_required_fields",
         lambda v: all(v[k] is not None for k in ("video_id", "channel_id", "published_date", "period"))),
        ("videos_period_in_domain", lambda v: v["period"] in PERIOD_KEYS),
        ("videos_format_in_domain", lambda v: v["format"] in FORMAT_KEYS),
        ("videos_views_non_negative", lambda v: v["views"] >= 0),
        ("videos_duration_positive", lambda v: v["duration_s"] > 0),
        ("videos_engagement_in_range",
         lambda v: v["engagement_ratio"] is None or 0 <= v["engagement_ratio"] <= 100),
        ("videos_sentiment_in_range",
         lambda v: v["sentiment_index"] is None or -100 <= v["sentiment_index"] <= 100),
        ("videos_rvi_quintile_in_domain", lambda v: v["rvi_quintile"] in (-1, 0, 1, 2, 3, 4)),
        ("videos_sentiment_counts_consistent",
         lambda v: v["positive_comments"] + v["neutral_comments"] + v["negative_comments"] == v["comments_scored"]),
    ]:
        passed, bad = _all(videos, pred)
        rep.check(name, passed, f"{bad} filas fallan")

    rep.check("comments_not_empty", len(comments) > 0, f"{len(comments)} filas")
    dup_c = [k for k, n in Counter(c["comment_id"] for c in comments).items() if n > 1]
    rep.check("comments_unique_comment_id", not dup_c, f"{len(dup_c)} duplicados")
    video_ids = {v["video_id"] for v in videos}
    for name, pred in [
        ("comments_video_fk_exists", lambda c: c["video_id"] in video_ids),
        ("comments_compound_in_range", lambda c: -1 <= c["compound"] <= 1),
        ("comments_class_in_domain", lambda c: c["sentiment_class"] in ("positive", "neutral", "negative")),
    ]:
        passed, bad = _all(comments, pred)
        rep.check(name, passed, f"{bad} filas fallan")

    scored_total = sum(v["comments_scored"] for v in videos)
    rep.check("comments_reconcile_with_videos", scored_total == len(comments),
              f"videos dice {scored_total}, comments tiene {len(comments)}")
    return rep


# =============================================================================
# 3. Escritura (local o S3)
# =============================================================================
class Sink:
    """Destino de los objetos: carpeta local (--dry-run) o bucket de S3."""

    def __init__(self, bucket: str | None, local_dir: Path) -> None:
        self.bucket = bucket
        self.local_dir = local_dir
        self.s3 = None
        if bucket:
            import boto3   # solo se necesita si se sube a S3
            self.s3 = boto3.client("s3")

    def clear_prefix(self, prefix: str) -> None:
        """Borra lo que haya bajo el prefijo para que cada corrida sea idempotente."""
        if self.s3 is None:
            target = self.local_dir / prefix
            if target.exists():
                for p in sorted(target.rglob("*"), reverse=True):
                    p.unlink() if p.is_file() else p.rmdir()
            return
        paginator = self.s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix):
            keys = [{"Key": o["Key"]} for o in page.get("Contents", [])]
            if keys:
                self.s3.delete_objects(Bucket=self.bucket, Delete={"Objects": keys, "Quiet": True})

    def put(self, key: str, body: bytes, content_type: str) -> str:
        if self.s3 is None:
            path = self.local_dir / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
            return str(path.relative_to(REPO))
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=body, ContentType=content_type,
                           ServerSideEncryption="AES256")
        return f"s3://{self.bucket}/{key}"


def _parquet_bytes(rows: list[dict[str, Any]], schema: pa.Schema) -> bytes:
    table = pa.Table.from_pylist(rows, schema=schema)
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink, compression="snappy")
    return sink.getvalue().to_pybytes()


def write_table(sink: Sink, name: str, rows: list[dict[str, Any]],
                columns: list[tuple[str, pa.DataType, str]]) -> list[str]:
    schema = _schema(columns)
    prefix = f"silver/{name}/"
    sink.clear_prefix(prefix)
    written = []
    for period in PERIOD_KEYS:
        part = [{k: v for k, v in r.items() if k != "period"} for r in rows if r["period"] == period]
        if part:
            key = f"{prefix}period={period}/part-00000.parquet"
            written.append(sink.put(key, _parquet_bytes(part, schema), "application/vnd.apache.parquet"))
    return written


def _git_commit() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO,
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def build_manifest(tables: dict[str, list[dict[str, Any]]], report: QualityReport,
                   snapshot: date, run_id: str, audit: dict[str, int]) -> dict[str, Any]:
    def table_meta(name: str, columns: list[tuple[str, pa.DataType, str]]) -> dict[str, Any]:
        rows = tables[name]
        return {
            "location": f"silver/{name}/",
            "format": "parquet",
            "partition_keys": [{"name": PARTITION[0], "description": PARTITION[1]}],
            "row_count": len(rows),
            "rows_by_partition": dict(Counter(r["period"] for r in rows)),
            "columns": [{"name": n, "type": str(t), "description": d} for n, t, d in columns],
        }

    return {
        "run_id": run_id,
        "source": SOURCE,
        "snapshot_date": snapshot.isoformat(),
        "git_commit": _git_commit(),
        "periods": {p.key: {"label": p.label, "start": p.start.isoformat(), "end": p.end.isoformat()}
                    for p in PERIODS},
        "tables": {
            "videos": table_meta("videos", VIDEO_COLUMNS),
            "comments": table_meta("comments", COMMENT_COLUMNS),
        },
        "pipeline_audit": audit,
        "quality_checks": report.results,
    }


# =============================================================================
# 4. Orquestacion
# =============================================================================
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bucket", default=os.environ.get("YTI_S3_BUCKET"),
                    help="Bucket del data lake (o variable YTI_S3_BUCKET).")
    ap.add_argument("--dry-run", action="store_true",
                    help="No usa AWS: escribe la estructura del lake en --out.")
    ap.add_argument("--out", type=Path, default=DEFAULT_BUILD_DIR,
                    help="Carpeta local para --dry-run (por defecto aws/_build/).")
    ap.add_argument("--skip-bronze", action="store_true",
                    help="No sube el crudo de la API a bronze.")
    ap.add_argument("--write-ddl", action="store_true",
                    help="Solo regenera sql/01_silver_tables.sql desde los esquemas y termina.")
    args = ap.parse_args()

    if args.write_ddl:
        DDL_FILE.write_text(render_silver_ddl(), encoding="utf-8")
        print(f"DDL escrita en {DDL_FILE.relative_to(REPO)}")
        return

    if not args.dry_run and not args.bucket:
        raise SystemExit("Falta el bucket: usa --bucket, define YTI_S3_BUCKET o corre con --dry-run.")

    payload = load_raw(refresh=False)
    records, audit, _edges, snapshot = build_features(payload)
    tables = build_silver(records, snapshot)

    print("[3/5] Compuerta de calidad de datos...")
    report = run_quality_checks(tables)
    for r in report.results:
        print(f"  {'OK  ' if r['passed'] else 'FAIL'} {r['check']:<38} {r['detail']}")
    if not report.ok:
        raise SystemExit("Pruebas de calidad fallidas: no se escribio nada en el lake.")

    sink = Sink(None if args.dry_run else args.bucket, args.out)
    dest = args.out.relative_to(REPO) if args.dry_run else f"s3://{args.bucket}"
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    print(f"[4/5] Escribiendo en {dest} (run {run_id})...")

    if not args.skip_bronze:
        key = f"bronze/{SOURCE}/fetched_date={snapshot.isoformat()}/{RAW_FILE.name}.gz"
        print("  bronze  ", sink.put(key, gzip.compress(RAW_FILE.read_bytes()), "application/gzip"))
    for name, columns in (("videos", VIDEO_COLUMNS), ("comments", COMMENT_COLUMNS)):
        for path in write_table(sink, name, tables[name], columns):
            print("  silver  ", path)

    manifest = build_manifest(tables, report, snapshot, run_id, audit)
    body = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
    print("  manifest", sink.put(f"silver/_manifests/run={run_id}/manifest.json", body, "application/json"))

    print(f"[5/5] Listo: {len(tables['videos'])} videos y {len(tables['comments'])} comentarios en silver.")
    if not args.dry_run:
        print("  Siguiente paso: python aws/run_athena.py sql/01_silver_tables.sql sql/02_gold_tables.sql")


if __name__ == "__main__":
    main()
