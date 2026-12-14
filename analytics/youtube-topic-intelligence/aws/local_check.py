"""
local_check.py
Prueba los SQL de gold y de analisis sin cuenta de AWS: carga en DuckDB el Parquet que genero
`export_to_s3.py --dry-run` y ejecuta los mismos archivos .sql, traduciendo lo poco que cambia
entre Athena (Trino) y DuckDB. Sirve para detectar errores de logica antes de gastar en Athena.

Uso (desde la raiz del repo):
  analytics/.venv/bin/python analytics/youtube-topic-intelligence/aws/export_to_s3.py --dry-run
  analytics/.venv/bin/python analytics/youtube-topic-intelligence/aws/local_check.py
"""

from __future__ import annotations

import re
from pathlib import Path

import duckdb

from sql_utils import load

AWS_DIR = Path(__file__).resolve().parent
BUILD = AWS_DIR / "_build"
VALUES = {"BUCKET": "local", "SILVER_DB": "silver", "GOLD_DB": "gold"}

# Athena -> DuckDB: CTAS con propiedades de Iceberg y nombre de la funcion de percentil.
TRANSLATIONS = [
    (re.compile(r"WITH\s*\(table_type\s*=\s*'ICEBERG'.*?\)\s*AS", re.S | re.I), "AS"),
    (re.compile(r"approx_percentile\(", re.I), "quantile_cont("),
]


def to_duckdb(sql: str) -> str:
    for pattern, repl in TRANSLATIONS:
        sql = pattern.sub(repl, sql)
    return sql


def print_table(columns: list[str], rows: list[tuple]) -> None:
    cells = [columns] + [["NULL" if v is None else str(v) for v in r] for r in rows]
    widths = [max(len(row[i]) for row in cells) for i in range(len(columns))]
    print()
    for n, row in enumerate(cells):
        print("  " + " | ".join(v.ljust(w) for v, w in zip(row, widths)))
        if n == 0:
            print("  " + "-+-".join("-" * w for w in widths))


def main() -> None:
    if not (BUILD / "silver").exists():
        raise SystemExit("No hay datos en aws/_build: corre primero export_to_s3.py --dry-run.")
    con = duckdb.connect()
    con.execute("CREATE SCHEMA silver; CREATE SCHEMA gold;")
    for table in ("videos", "comments"):
        files = (BUILD / "silver" / table).as_posix() + "/*/*.parquet"
        con.execute(f"CREATE VIEW silver.{table} AS "
                    f"SELECT * FROM read_parquet('{files}', hive_partitioning = true)")
        n = con.execute(f"SELECT COUNT(*) FROM silver.{table}").fetchone()[0]
        print(f"silver.{table}: {n} filas")

    for name in ("02_gold_tables.sql", "03_analysis.sql"):
        print(f"\n== sql/{name}")
        for sql in load(AWS_DIR / "sql" / name, VALUES):
            cur = con.execute(to_duckdb(sql))
            if sql.lstrip().upper().startswith("SELECT"):
                print_table([d[0] for d in cur.description], cur.fetchall())
            else:
                print(f"OK  {sql.splitlines()[0][:80]}")


if __name__ == "__main__":
    main()
