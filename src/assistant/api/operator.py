"""Atendimento humano: endpoints do operador (protegidos) e atualização do widget.

O operador (Wagner) lista sessões, lê a transcrição, assume uma conversa e manda
mensagens que vão para o visitante. O widget consulta /api/chat/updates (público,
escopo pelo session_id) para receber as falas do operador e saber se o bot pausou.
"""

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, Field

from assistant import feiras, memory, takeover
from assistant.config import get_settings

router = APIRouter(prefix="/api")


def _auth(token: str | None) -> None:
    secret = get_settings().operator_token
    if not secret or token != secret:
        raise HTTPException(status_code=403, detail="Acesso negado.")


class LoginIn(BaseModel):
    user: str = Field(min_length=1)
    senha: str = Field(min_length=1)


@router.post("/op/login")
def op_login(body: LoginIn) -> dict:
    """Valida usuário/senha da intranet e devolve o token de operador."""
    settings = get_settings()
    esperado = settings.operator_user_map.get(body.user.strip().lower())
    if not settings.operator_token or esperado is None or esperado != body.senha:
        raise HTTPException(status_code=403, detail="Usuário ou senha inválidos.")
    return {"token": settings.operator_token}


@router.get("/op/sessions")
def op_sessions(
    x_operator_token: str | None = Header(default=None),
    limit: int = 30,
) -> dict:
    _auth(x_operator_token)
    sessoes = memory.list_sessions(min(max(limit, 1), 100))
    for s in sessoes:
        s["humano"] = takeover.is_human(s["session_id"])
    return {"sessions": sessoes}


@router.get("/op/messages")
def op_messages(
    session_id: str,
    x_operator_token: str | None = Header(default=None),
) -> dict:
    _auth(x_operator_token)
    return {
        "session_id": session_id,
        "humano": takeover.is_human(session_id),
        "messages": memory.full_messages(session_id),
    }


class SayIn(BaseModel):
    session_id: str = Field(min_length=1)
    text: str = Field(min_length=1, max_length=2000)


@router.post("/op/say")
def op_say(body: SayIn, x_operator_token: str | None = Header(default=None)) -> dict:
    _auth(x_operator_token)
    takeover.set_human(body.session_id, True)  # falar já assume a conversa
    memory.append_turn(body.session_id, "operator", body.text)
    return {"ok": True}


class TakeoverIn(BaseModel):
    session_id: str = Field(min_length=1)
    on: bool = True


@router.post("/op/takeover")
def op_takeover(body: TakeoverIn, x_operator_token: str | None = Header(default=None)) -> dict:
    _auth(x_operator_token)
    takeover.set_human(body.session_id, body.on)
    return {"ok": True, "humano": body.on}


class FeiraIn(BaseModel):
    nome: str = Field(min_length=1)
    local: str | None = None
    inicio: str | None = None
    fim: str | None = None
    url: str | None = None
    publico: str | None = None
    observacoes: str | None = None


class ExpositorIn(BaseModel):
    nome: str = Field(min_length=1)
    estande: str | None = None
    segmento: str | None = None
    contato: str | None = None
    site: str | None = None
    interesse: str | None = None
    observacoes: str | None = None
    dossie: str | None = None


@router.get("/op/feiras")
def op_feiras(x_operator_token: str | None = Header(default=None)) -> dict:
    _auth(x_operator_token)
    return {"feiras": feiras.listar_feiras()}


@router.post("/op/feiras")
def op_criar_feira(body: FeiraIn, x_operator_token: str | None = Header(default=None)) -> dict:
    _auth(x_operator_token)
    return feiras.criar_feira(body.model_dump())


@router.get("/op/feiras/{fid}")
def op_feira(fid: int, x_operator_token: str | None = Header(default=None)) -> dict:
    _auth(x_operator_token)
    feira = feiras.obter_feira(fid)
    if not feira:
        raise HTTPException(status_code=404, detail="Feira não encontrada.")
    return feira


@router.put("/op/feiras/{fid}")
def op_atualizar_feira(
    fid: int, body: FeiraIn, x_operator_token: str | None = Header(default=None)
) -> dict:
    _auth(x_operator_token)
    feira = feiras.atualizar_feira(fid, body.model_dump())
    if not feira:
        raise HTTPException(status_code=404, detail="Feira não encontrada.")
    return feira


@router.delete("/op/feiras/{fid}")
def op_excluir_feira(fid: int, x_operator_token: str | None = Header(default=None)) -> dict:
    _auth(x_operator_token)
    feiras.excluir_feira(fid)
    return {"ok": True}


@router.post("/op/feiras/{fid}/expositores")
def op_criar_expositor(
    fid: int, body: ExpositorIn, x_operator_token: str | None = Header(default=None)
) -> dict:
    _auth(x_operator_token)
    return feiras.criar_expositor(fid, body.model_dump())


@router.put("/op/expositores/{eid}")
def op_atualizar_expositor(
    eid: int, body: ExpositorIn, x_operator_token: str | None = Header(default=None)
) -> dict:
    _auth(x_operator_token)
    exp = feiras.atualizar_expositor(eid, body.model_dump())
    if not exp:
        raise HTTPException(status_code=404, detail="Expositor não encontrado.")
    return exp


@router.delete("/op/expositores/{eid}")
def op_excluir_expositor(eid: int, x_operator_token: str | None = Header(default=None)) -> dict:
    _auth(x_operator_token)
    feiras.excluir_expositor(eid)
    return {"ok": True}


@router.get("/chat/updates")
def chat_updates(session_id: str = Query(min_length=1), after_id: int = 0) -> dict:
    """Público (só com o session_id): novas falas do operador para o widget."""
    return {
        "humano": takeover.is_human(session_id),
        "messages": memory.messages_after(session_id, after_id, roles=("operator",)),
    }
