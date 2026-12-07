"""
Processamento de uma mensagem de WhatsApp: roda o agente e responde pela API do
Evolution. Sem dependência de FastAPI — usado pelo worker (RabbitMQ) e pelo
fallback inline do webhook.
"""

import logging

import httpx

from assistant.agents.graph import answer_text
from assistant.config import get_settings

logger = logging.getLogger(__name__)


async def send_reply(number: str, text: str) -> None:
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


async def process_incoming(remote_jid: str, texto: str) -> None:
    """Gera a resposta do agente para um contato e devolve pelo WhatsApp."""
    number = remote_jid.split("@", 1)[0]
    resposta = await answer_text(texto, session_id=f"wa:{remote_jid}")
    if resposta:
        await send_reply(number, resposta)
