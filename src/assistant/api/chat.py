"""Endpoint de chat com streaming (Server-Sent Events) e rate limit."""

import json
from collections.abc import AsyncIterator
from functools import lru_cache

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from assistant import feiras
from assistant.agents.graph import answer_stream
from assistant.config import get_settings

router = APIRouter(prefix="/api")


class ChatTurn(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[ChatTurn] = Field(default_factory=list)
    session_id: str | None = None
    empresa_id: int | None = None  # modo demo de feira: atende como esta empresa


@router.get("/feira/empresa/{eid}")
def feira_empresa_publico(eid: int) -> dict:
    """Dados públicos de um expositor, para a página de demo (sem o dossiê)."""
    exp = feiras.obter_expositor(eid)
    if not exp:
        raise HTTPException(status_code=404, detail="Empresa não encontrada.")
    return {"id": exp["id"], "nome": exp["nome"], "segmento": exp.get("segmento")}


@lru_cache
def _redis():
    import redis.asyncio as redis

    return redis.from_url(get_settings().redis_url)


async def _check_rate_limit(request: Request) -> None:
    """Limite simples por IP (janela fixa). Se o Redis estiver fora, não bloqueia."""
    settings = get_settings()
    ip = request.client.host if request.client else "desconhecido"
    try:
        client = _redis()
        key = f"rl:{ip}"
        atual = await client.incr(key)
        if atual == 1:
            await client.expire(key, settings.rate_limit_window_seconds)
    except Exception:
        return
    if atual > settings.rate_limit_max:
        raise HTTPException(status_code=429, detail="Muitas mensagens. Tente novamente em instantes.")


def _sse(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


async def _event_stream(req: ChatRequest) -> AsyncIterator[str]:
    history = [turn.model_dump() for turn in req.history]
    empresa = feiras.obter_expositor(req.empresa_id) if req.empresa_id else None
    async for chunk in answer_stream(req.message, history, req.session_id, empresa):
        yield _sse(chunk)
    yield _sse({"type": "done"})


@router.post("/chat")
async def chat(req: ChatRequest, request: Request) -> StreamingResponse:
    await _check_rate_limit(request)
    return StreamingResponse(
        _event_stream(req),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
