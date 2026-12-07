"""
Webhook do WhatsApp via Evolution API.

O Evolution recebe a mensagem do WhatsApp e chama este webhook; aqui rodamos o
mesmo agente do chat do portal e devolvemos a resposta pela API do Evolution.
A memória é por contato (session_id = o JID do WhatsApp).
"""

import asyncio
import logging

import httpx
from fastapi import APIRouter, HTTPException, Request

from assistant.agents.graph import answer_text
from assistant.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()


def _extract_text(message: dict) -> str:
    """Texto de uma mensagem (texto simples ou texto estendido)."""
    if not isinstance(message, dict):
        return ""
    texto = message.get("conversation") or (message.get("extendedTextMessage") or {}).get("text")
    return (texto or "").strip()


async def _send_reply(number: str, text: str) -> None:
    settings = get_settings()
    url = f"{settings.evolution_url}/message/sendText/{settings.evolution_instance}"
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            await client.post(
                url,
                headers={"apikey": settings.evolution_api_key},
                json={"number": number, "text": text},
            )
    except Exception:
        logger.exception("Falha ao enviar resposta pelo WhatsApp")


async def _process(remote_jid: str, texto: str) -> None:
    number = remote_jid.split("@", 1)[0]
    resposta = await answer_text(texto, session_id=f"wa:{remote_jid}")
    if resposta:
        await _send_reply(number, resposta)


@router.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request) -> dict:
    settings = get_settings()

    # Endpoint público: exige o token combinado (header ou query).
    token = request.headers.get("x-webhook-token") or request.query_params.get("token")
    if settings.whatsapp_webhook_secret and token != settings.whatsapp_webhook_secret:
        raise HTTPException(status_code=403, detail="Token inválido.")

    body = await request.json()
    if body.get("event") != "messages.upsert":
        return {"ok": True}

    data = body.get("data") or {}
    if isinstance(data, list):
        data = data[0] if data else {}
    key = data.get("key") or {}
    remote_jid = key.get("remoteJid") or ""

    # Ignora o que nós mesmos enviamos e mensagens de grupo.
    if key.get("fromMe") or remote_jid.endswith("@g.us") or not remote_jid:
        return {"ok": True}

    texto = _extract_text(data.get("message") or {})
    if not texto:
        return {"ok": True}

    # Processa em segundo plano para devolver 200 na hora (evita reenvio do Evolution).
    asyncio.create_task(_process(remote_jid, texto))
    return {"ok": True}
