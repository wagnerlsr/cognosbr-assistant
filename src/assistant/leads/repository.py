"""Repositório de leads (CRM-lite) no Postgres."""

from dataclasses import dataclass

from assistant.config import get_settings

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS leads (
    id          BIGSERIAL PRIMARY KEY,
    nome        TEXT        NOT NULL,
    empresa     TEXT,
    email       TEXT,
    whatsapp    TEXT,
    necessidade TEXT,
    origem      TEXT        NOT NULL DEFAULT 'web',
    session_id  TEXT,
    criado_em   TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""


@dataclass
class Lead:
    nome: str
    empresa: str | None = None
    email: str | None = None
    whatsapp: str | None = None
    necessidade: str | None = None
    origem: str = "web"
    session_id: str | None = None


def _connect():
    import psycopg

    return psycopg.connect(get_settings().database_url)


def ensure_schema() -> None:
    with _connect() as conn, conn.cursor() as cur:
        cur.execute(CREATE_TABLE)
        conn.commit()


def save_lead(lead: Lead) -> int:
    """Grava o lead e devolve o id. É a tool que o agente Qualificador vai chamar."""
    with _connect() as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO leads (nome, empresa, email, whatsapp, necessidade, origem, session_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                lead.nome,
                lead.empresa,
                lead.email,
                lead.whatsapp,
                lead.necessidade,
                lead.origem,
                lead.session_id,
            ),
        )
        lead_id = cur.fetchone()[0]
        conn.commit()
        return lead_id
