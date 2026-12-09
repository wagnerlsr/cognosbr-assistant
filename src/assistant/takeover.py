"""Estado de atendimento humano por sessão (Redis).

Quando uma sessão está em "modo humano", o bot para de responder e quem conduz é
o operador (Wagner). Best-effort: se o Redis estiver fora, assume modo bot.
"""

from functools import lru_cache

from assistant.config import get_settings

HUMAN_TTL_SECONDS = 60 * 60 * 2  # 2h de inatividade e o modo humano expira


@lru_cache
def _redis():
    import redis

    return redis.from_url(get_settings().redis_url, decode_responses=True)


def _key(session_id: str) -> str:
    return f"chat:human:{session_id}"


def is_human(session_id: str | None) -> bool:
    if not session_id:
        return False
    try:
        return _redis().get(_key(session_id)) == "1"
    except Exception:
        return False


def set_human(session_id: str | None, on: bool) -> None:
    if not session_id:
        return
    try:
        r = _redis()
        if on:
            r.set(_key(session_id), "1", ex=HUMAN_TTL_SECONDS)
        else:
            r.delete(_key(session_id))
    except Exception:
        pass
