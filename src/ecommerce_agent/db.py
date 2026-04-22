from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class SQLiteRepository:
    def __init__(self, db_path: str) -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        if not self.db_path.exists():
            raise FileNotFoundError(
                f"Banco SQLite não encontrado em: {self.db_path.resolve()}"
            )

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def get_schema_summary(self) -> str:
        with self.connect() as conn:
            tables = conn.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                  AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
            ).fetchall()

            lines: list[str] = []
            for table in tables:
                table_name = table["name"]
                columns = conn.execute(f"PRAGMA table_info('{table_name}')").fetchall()
                column_defs = []
                for col in columns:
                    nullable = "NULL" if col["notnull"] == 0 else "NOT NULL"
                    pk = " PK" if col["pk"] else ""
                    column_defs.append(
                        f"{col['name']} {col['type'] or 'TEXT'} {nullable}{pk}".strip()
                    )

                lines.append(f"Tabela: {table_name}")
                lines.append("Colunas:")
                for item in column_defs:
                    lines.append(f"- {item}")
                lines.append("")

            return "\n".join(lines).strip()

    def execute_read_query(self, sql: str, limit: int) -> dict[str, Any]:
        with self.connect() as conn:
            rows = conn.execute(sql).fetchmany(limit)
            data = [dict(row) for row in rows]
            columns = list(data[0].keys()) if data else []
            return {
                "columns": columns,
                "rows": data,
                "row_count": len(data),
            }
