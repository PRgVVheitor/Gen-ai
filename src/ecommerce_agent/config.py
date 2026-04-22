from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(slots=True)
class Settings:
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    sqlite_db_path: str = os.getenv("SQLITE_DB_PATH", "banco.db")
    max_sql_rows: int = int(os.getenv("MAX_SQL_ROWS", "200"))

    def validate(self) -> None:
        if not self.gemini_api_key:
            raise ValueError("A variável GEMINI_API_KEY não foi configurada.")
