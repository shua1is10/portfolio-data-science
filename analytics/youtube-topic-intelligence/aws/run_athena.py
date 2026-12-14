"""
run_athena.py
Ejecuta archivos .sql en Amazon Athena, sentencia por sentencia y en orden. Espera a que cada
una termine, imprime los resultados de los SELECT y reporta los datos escaneados y su costo
aproximado.

Uso (desde analytics/youtube-topic-intelligence/aws):
  export YTI_S3_BUCKET=<bucket del lake>
  python run_athena.py sql/01_silver_tables.sql sql/02_gold_tables.sql sql/03_analysis.sql

Variables de entorno (con sus valores por defecto, los mismos de infra/template.yaml):
  YTI_S3_BUCKET          bucket del data lake (obligatoria)
  YTI_ATHENA_WORKGROUP   yti-wg
  YTI_SILVER_DB          yti_silver
  YTI_GOLD_DB            yti_gold
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path
from typing import Any

import boto3

from sql_utils import load

USD_PER_TB = 5.0          # precio de Athena por TB escaneado (verificar en tu region)
POLL_SECONDS = 1.0
MAX_ROWS_PRINTED = 50


def settings() -> dict[str, str]:
    bucket = os.environ.get("YTI_S3_BUCKET")
    if not bucket:
        raise SystemExit("Define YTI_S3_BUCKET con el nombre del bucket del lake.")
    return {
        "BUCKET": bucket,
        "WORKGROUP": os.environ.get("YTI_ATHENA_WORKGROUP", "yti-wg"),
        "SILVER_DB": os.environ.get("YTI_SILVER_DB", "yti_silver"),
        "GOLD_DB": os.environ.get("YTI_GOLD_DB", "yti_gold"),
    }


def run(client: Any, sql: str, workgroup: str) -> dict[str, Any]:
    qid = client.start_query_execution(QueryString=sql, WorkGroup=workgroup)["QueryExecutionId"]
    while True:
        execution = client.get_query_execution(QueryExecutionId=qid)["QueryExecution"]
        state = execution["Status"]["State"]
        if state in ("SUCCEEDED", "FAILED", "CANCELLED"):
            break
        time.sleep(POLL_SECONDS)
    if state != "SUCCEEDED":
        reason = execution["Status"].get("StateChangeReason", "sin detalle")
        raise RuntimeError(f"Athena {state}: {reason}\n--- SQL ---\n{sql}")
    return execution


def print_results(client: Any, qid: str) -> None:
    paginator = client.get_paginator("get_query_results")
    rows: list[list[str]] = []
    for page in paginator.paginate(QueryExecutionId=qid):
        for row in page["ResultSet"]["Rows"]:
            rows.append([c.get("VarCharValue", "NULL") for c in row["Data"]])
            if len(rows) > MAX_ROWS_PRINTED:
                break
        if len(rows) > MAX_ROWS_PRINTED:
            break
    if not rows:
        return
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    for n, r in enumerate(rows):
        print("  " + " | ".join(v.ljust(w) for v, w in zip(r, widths)))
        if n == 0:
            print("  " + "-+-".join("-" * w for w in widths))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path, help="Archivos .sql a ejecutar, en orden.")
    args = ap.parse_args()

    cfg = settings()
    client = boto3.client("athena")
    total_bytes = 0
    for path in args.files:
        statements = load(path, cfg)
        print(f"\n== {path} ({len(statements)} sentencias)")
        for sql in statements:
            first_line = sql.splitlines()[0][:90]
            execution = run(client, sql, cfg["WORKGROUP"])
            scanned = execution["Statistics"].get("DataScannedInBytes", 0)
            total_bytes += scanned
            print(f"\n> {first_line}  [{scanned / 1024:.1f} KB escaneados]")
            if sql.lstrip().upper().startswith(("SELECT", "WITH")):
                print_results(client, execution["QueryExecutionId"])

    cost = total_bytes / 1024**4 * USD_PER_TB
    print(f"\nTotal escaneado: {total_bytes / 1024**2:.2f} MB (~USD {cost:.6f})")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        sys.exit(str(exc))
