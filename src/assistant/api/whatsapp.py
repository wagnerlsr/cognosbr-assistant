"""
Webhook do WhatsApp via Evolution API.

O Evolution recebe a mensagem do WhatsApp e chama este webhook; aqui validamos,
extraímos o texto e publicamos na fila (RabbitMQ) para o worker processar. Se a
fila estiver indisponível, processa inline como fallback.
"""

import asyncio
import logging

from fastapi import APIRouter, HTTPException, Request

from assistant.config import get_settings
from assistant.messaging import publish_whatsapp
from assistant.whatsapp_service import process_incoming

logger = logging.getLogger(__name__)
router = APIRouter()


def _extract_text(message: dict) -> str:
    """Texto de uma mensagem (texto simples ou texto estendido)."""
    if not isinstance(message, dict):
        return ""
    texto = message.get("conversation") or (message.get("extendedTextMessage") or {}).get("text")
    return (texto or "").strip()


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

    payload = {"remote_jid": remote_jid, "texto": texto}
    try:
        await publish_whatsapp(payload)
    except Exception:
        logger.exception("Falha ao publicar no RabbitMQ; processando inline")
        asyncio.create_task(process_incoming(remote_jid, texto))

    return {"ok": True}
