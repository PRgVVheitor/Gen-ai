from __future__ import annotations

import re


FORBIDDEN_SQL_PATTERNS = [
    r"\bINSERT\b",
    r"\bUPDATE\b",
    r"\bDELETE\b",
    r"\bDROP\b",
    r"\bALTER\b",
    r"\bTRUNCATE\b",
    r"\bCREATE\b",
    r"\bREPLACE\b",
    r"\bATTACH\b",
    r"\bDETACH\b",
    r"\bPRAGMA\b",
    r"\bVACUUM\b",
]


def normalize_sql(sql: str) -> str:
    return re.sub(r"\s+", " ", sql).strip()


def validate_read_only_sql(sql: str) -> str:
    normalized = normalize_sql(sql)
    upper_sql = normalized.upper()

    if not normalized:
        raise ValueError("A consulta SQL está vazia.")

    if ";" in normalized.rstrip(";"):
        raise ValueError("Múltiplas instruções SQL não são permitidas.")

    if not (upper_sql.startswith("SELECT") or upper_sql.startswith("WITH")):
        raise ValueError("A consulta deve começar com SELECT ou WITH.")

    for pattern in FORBIDDEN_SQL_PATTERNS:
        if re.search(pattern, upper_sql):
            raise ValueError("A consulta contém um comando não permitido.")

    return normalized.rstrip(";")


def ensure_limit(sql: str, default_limit: int) -> str:
    upper_sql = sql.upper()
    if " LIMIT " in upper_sql:
        return sql
    return f"{sql} LIMIT {default_limit}"
