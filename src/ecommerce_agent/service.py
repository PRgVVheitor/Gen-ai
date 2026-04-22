from __future__ import annotations

import argparse
import json
import sqlite3
from typing import Any

from .config import Settings
from .db import SQLiteRepository
from .guardrails import ensure_limit, validate_read_only_sql
from .llm import GeminiClient
from .prompts import (
    RESULT_SYSTEM_PROMPT,
    SQL_SYSTEM_PROMPT,
    build_result_user_prompt,
    build_sql_retry_prompt,
    build_sql_user_prompt,
)


class EcommerceAnalyticsAgent:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or Settings()
        self.repo = SQLiteRepository(self.settings.sqlite_db_path)
        self.llm = GeminiClient(self.settings)

    def ask(self, question: str) -> dict[str, Any]:
        schema_summary = self.repo.get_schema_summary()
        sql_payload = self.llm.generate_json(
            system_prompt=SQL_SYSTEM_PROMPT,
            user_prompt=build_sql_user_prompt(question, schema_summary),
        )

        query_result, safe_sql, sql_payload = self._execute_with_retry(
            question=question,
            schema_summary=schema_summary,
            sql_payload=sql_payload,
        )

        answer = self.llm.generate_text(
            system_prompt=RESULT_SYSTEM_PROMPT,
            user_prompt=build_result_user_prompt(question, safe_sql, query_result),
        )

        return {
            "question": question,
            "sql": safe_sql,
            "sql_explanation": sql_payload.get("explanation", ""),
            "answer": answer,
            "result": query_result,
        }

    def _execute_with_retry(
        self,
        question: str,
        schema_summary: str,
        sql_payload: dict[str, Any],
    ) -> tuple[dict[str, Any], str, dict[str, Any]]:
        raw_sql = sql_payload["sql"]
        safe_sql = validate_read_only_sql(raw_sql)
        safe_sql = ensure_limit(safe_sql, self.settings.max_sql_rows)

        try:
            query_result = self.repo.execute_read_query(
                sql=safe_sql,
                limit=self.settings.max_sql_rows,
            )
            return query_result, safe_sql, sql_payload
        except sqlite3.Error as exc:
            retry_payload = self.llm.generate_json(
                system_prompt=SQL_SYSTEM_PROMPT,
                user_prompt=build_sql_retry_prompt(
                    question=question,
                    schema_summary=schema_summary,
                    failed_sql=safe_sql,
                    sqlite_error=str(exc),
                ),
            )

            retried_sql = validate_read_only_sql(retry_payload["sql"])
            retried_sql = ensure_limit(retried_sql, self.settings.max_sql_rows)
            query_result = self.repo.execute_read_query(
                sql=retried_sql,
                limit=self.settings.max_sql_rows,
            )
            return query_result, retried_sql, retry_payload


def run_cli() -> None:
    parser = argparse.ArgumentParser(
        description="Agente GenAI para análise de dados de e-commerce."
    )
    parser.add_argument("--question", type=str, help="Pergunta em linguagem natural.")
    args = parser.parse_args()

    agent = EcommerceAnalyticsAgent()

    if args.question:
        response = agent.ask(args.question)
        print(json.dumps(response, ensure_ascii=False, indent=2))
        return

    print("Modo interativo iniciado. Digite 'sair' para encerrar.")
    while True:
        question = input("\nPergunta: ").strip()
        if question.lower() in {"sair", "exit", "quit"}:
            print("Encerrando.")
            break
        if not question:
            continue

        response = agent.ask(question)
        print("\nResposta:")
        print(response["answer"])
        print("\nSQL:")
        print(response["sql"])
        print("\nPreview:")
        print(json.dumps(response["result"], ensure_ascii=False, indent=2))
