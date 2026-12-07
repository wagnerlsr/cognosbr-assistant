"""
Memória de conversa do assistente.

- Curta: Redis — contexto recente por session_id, com TTL (serve o loop do agente).
- Longa: Postgres — histórico completo da conversa, para CRM/análise depois.

Ambas são best-effort: se o Redis ou o Postgres estiverem fora, o chat continua
funcionando (cai no histórico enviado pelo cliente).
"""

import json
from functools import lru_cache

from assistant.config import get_settings

SHORT_TTL_SECONDS = 60 * 60 * 2  # 2h de inatividade e a memória curta expira
SHORT_MAX_TURNS = 20  # turnos recentes mantidos no Redis


@lru_cache
def _redis():
    import redis

    return redis.from_url(get_settings().redis_url, decode_responses=True)


def _key(session_id: str) -> str:
    return f"chat:hist:{session_id}"


def load_history(session_id: str | None) -> list[dict]:
    """Histórico recente da sessão (memória curta, Redis)."""
    if not session_id:
        return []
    try:
        bruto = _redis().lrange(_key(session_id), 0, -1)
        return [json.loads(x) for x in bruto]
    except Exception:
        return []


def append_turn(session_id: str | None, role: str, content: str) -> None:
    """Grava um turno na memória curta (Redis) e na longa (Postgres)."""
    if not session_id or not content:
        return
    turno = {"role": role, "content": content}
    try:
        r = _redis()
        chave = _key(session_id)
        r.rpush(chave, json.dumps(turno))
        r.ltrim(chave, -SHORT_MAX_TURNS, -1)
        r.expire(chave, SHORT_TTL_SECONDS)
    except Exception:
        pass
    try:
        _save_long_term(session_id, role, content)
    except Exception:
        pass


_long_term_ready = False


def _save_long_term(session_id: str, role: str, content: str) -> None:
    global _long_term_ready
    import psycopg

    settings = get_settings()
    with psycopg.connect(settings.database_url) as conn:
        if not _long_term_ready:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS conversas (
                    id BIGSERIAL PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    conteudo TEXT NOT NULL,
                    criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_conversas_session ON conversas (session_id, criado_em)"
            )
            _long_term_ready = True
        conn.execute(
            "INSERT INTO conversas (session_id, role, conteudo) VALUES (%s, %s, %s)",
            (session_id, role, content),
        )
        conn.commit()
