"""
sql_utils.py
Utilidades compartidas por run_athena.py y local_check.py para leer los archivos .sql.
"""

from __future__ import annotations

import re
from pathlib import Path

PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")


def render(sql: str, values: dict[str, str]) -> str:
    """Reemplaza {{NOMBRE}} por su valor; falla si falta alguno."""
    def sub(m: re.Match[str]) -> str:
        if m.group(1) not in values:
            raise KeyError(f"Falta el valor para {{{{{m.group(1)}}}}}")
        return values[m.group(1)]
    return PLACEHOLDER.sub(sub, sql)


def split_statements(sql: str) -> list[str]:
    """Separa un archivo en sentencias: quita las lineas de comentario y corta en los ';' que
    cierran una linea. Un ';' dentro de un COMMENT o de una cadena no corta la sentencia."""
    body = "\n".join(line for line in sql.splitlines() if not line.lstrip().startswith("--"))
    return [s.strip() for s in re.split(r";[ \t]*$", body, flags=re.M) if s.strip()]


def load(path: Path, values: dict[str, str]) -> list[str]:
    return split_statements(render(path.read_text(encoding="utf-8"), values))
