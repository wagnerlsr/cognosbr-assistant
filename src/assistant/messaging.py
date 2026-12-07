"""Fila de mensagens (RabbitMQ) para o WhatsApp, via aio-pika."""

import json
import logging

import aio_pika

from assistant.config import get_settings

logger = logging.getLogger(__name__)

QUEUE_NAME = "whatsapp.incoming"

_connection: aio_pika.abc.AbstractRobustConnection | None = None
_channel: aio_pika.abc.AbstractChannel | None = None


async def _get_channel() -> aio_pika.abc.AbstractChannel:
    global _connection, _channel
    if _channel is None or _channel.is_closed:
        settings = get_settings()
        _connection = await aio_pika.connect_robust(settings.rabbitmq_url)
        _channel = await _connection.channel()
        await _channel.declare_queue(QUEUE_NAME, durable=True)
    return _channel


async def publish_whatsapp(payload: dict) -> None:
    """Publica uma mensagem recebida na fila (persistente)."""
    channel = await _get_channel()
    await channel.default_exchange.publish(
        aio_pika.Message(
            body=json.dumps(payload).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            content_type="application/json",
        ),
        routing_key=QUEUE_NAME,
    )
