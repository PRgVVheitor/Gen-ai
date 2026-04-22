from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .service import EcommerceAnalyticsAgent


app = FastAPI(title="E-commerce GenAI Agent", version="1.0.0")
agent: EcommerceAnalyticsAgent | None = None


class AskRequest(BaseModel):
    question: str


def get_agent() -> EcommerceAnalyticsAgent:
    global agent
    if agent is None:
        agent = EcommerceAnalyticsAgent()
    return agent


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/ask")
def ask(request: AskRequest) -> dict:
    try:
        return get_agent().ask(request.question)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
