"""
Worker do WhatsApp: consome a fila do RabbitMQ e processa cada mensagem com o
agente, respondendo pelo Evolution. Roda como serviço separado da API.
"""

import asyncio
import json
import logging

import aio_pika

from assistant.config import get_settings
from assistant.messaging import QUEUE_NAME
from assistant.whatsapp_service import process_incoming

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("assistant.worker")


async def _on_message(message: aio_pika.abc.AbstractIncomingMessage) -> None:
    # requeue=False: mensagem com erro é descartada, não reenfileirada em loop.
    async with message.process(requeue=False):
        payload = json.loads(message.body)
        await process_incoming(payload["remote_jid"], payload["texto"])


async def main() -> None:
    settings = get_settings()
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=5)
    queue = await channel.declare_queue(QUEUE_NAME, durable=True)
    await queue.consume(_on_message)
    logger.info("Worker consumindo a fila %s", QUEUE_NAME)
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
