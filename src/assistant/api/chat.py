"""Endpoint de chat com streaming (Server-Sent Events)."""

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from assistant.agents.graph import answer_stream

router = APIRouter(prefix="/api")


class ChatTurn(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[ChatTurn] = Field(default_factory=list)
    session_id: str | None = None


def _sse(event: dict) -> str:
    """Formata um evento como linha SSE."""
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


async def _event_stream(req: ChatRequest) -> AsyncIterator[str]:
    history = [turn.model_dump() for turn in req.history]
    async for chunk in answer_stream(req.message, history, req.session_id):
        yield _sse(chunk)
    yield _sse({"type": "done"})


@router.post("/chat")
async def chat(req: ChatRequest) -> StreamingResponse:
    return StreamingResponse(_event_stream(req), media_type="text/event-stream")
