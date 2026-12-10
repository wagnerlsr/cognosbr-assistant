"""Feiras/eventos e seus expositores — base interna para preparar ofertas.

Guardado no Postgres do assistente (mesmo banco das conversas). Alimentado e lido
pela intranet (endpoints de operador). Datas ficam como texto 'AAAA-MM-DD' (simples
de ordenar e exibir; é informação, não cálculo).
"""

import psycopg
from psycopg.rows import dict_row

from assistant.config import get_settings

_ready = False

_CAMPOS_FEIRA = ("nome", "local", "inicio", "fim", "url", "publico", "observacoes")
_CAMPOS_EXP = ("nome", "estande", "segmento", "contato", "site", "interesse", "observacoes", "dossie")


def _conn():
    return psycopg.connect(get_settings().database_url, row_factory=dict_row)


def _ensure(conn) -> None:
    global _ready
    if _ready:
        return
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS feiras (
            id BIGSERIAL PRIMARY KEY,
            nome TEXT NOT NULL,
            local TEXT,
            inicio TEXT,
            fim TEXT,
            url TEXT,
            publico TEXT,
            observacoes TEXT,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS feira_expositores (
            id BIGSERIAL PRIMARY KEY,
            feira_id BIGINT NOT NULL REFERENCES feiras(id) ON DELETE CASCADE,
            nome TEXT NOT NULL,
            estande TEXT,
            segmento TEXT,
            contato TEXT,
            site TEXT,
            interesse TEXT,
            observacoes TEXT,
            dossie TEXT,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    conn.execute("ALTER TABLE feira_expositores ADD COLUMN IF NOT EXISTS dossie TEXT")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_feira_exp ON feira_expositores (feira_id)")
    conn.commit()
    _ready = True


def _limpar(dados: dict, campos: tuple[str, ...]) -> dict:
    """Mantém só os campos esperados; string vazia vira None."""
    saida = {}
    for c in campos:
        v = dados.get(c)
        saida[c] = v.strip() if isinstance(v, str) and v.strip() else (None if isinstance(v, str) else v)
    return saida


def listar_feiras() -> list[dict]:
    with _conn() as c:
        _ensure(c)
        return c.execute(
            "SELECT f.*, "
            "  (SELECT count(*) FROM feira_expositores e WHERE e.feira_id = f.id) AS expositores "
            "FROM feiras f ORDER BY f.inicio DESC NULLS LAST, f.id DESC"
        ).fetchall()


def obter_feira(fid: int) -> dict | None:
    with _conn() as c:
        _ensure(c)
        feira = c.execute("SELECT * FROM feiras WHERE id = %s", (fid,)).fetchone()
        if not feira:
            return None
        expositores = c.execute(
            "SELECT * FROM feira_expositores WHERE feira_id = %s ORDER BY nome", (fid,)
        ).fetchall()
        return {"feira": feira, "expositores": expositores}


def criar_feira(dados: dict) -> dict:
    d = _limpar(dados, _CAMPOS_FEIRA)
    with _conn() as c:
        _ensure(c)
        row = c.execute(
            "INSERT INTO feiras (nome, local, inicio, fim, url, publico, observacoes) "
            "VALUES (%(nome)s, %(local)s, %(inicio)s, %(fim)s, %(url)s, %(publico)s, %(observacoes)s) "
            "RETURNING *",
            d,
        ).fetchone()
        c.commit()
        return row


def atualizar_feira(fid: int, dados: dict) -> dict | None:
    d = _limpar(dados, _CAMPOS_FEIRA)
    d["id"] = fid
    with _conn() as c:
        _ensure(c)
        row = c.execute(
            "UPDATE feiras SET nome=%(nome)s, local=%(local)s, inicio=%(inicio)s, fim=%(fim)s, "
            "url=%(url)s, publico=%(publico)s, observacoes=%(observacoes)s WHERE id=%(id)s RETURNING *",
            d,
        ).fetchone()
        c.commit()
        return row


def excluir_feira(fid: int) -> None:
    with _conn() as c:
        _ensure(c)
        c.execute("DELETE FROM feiras WHERE id = %s", (fid,))
        c.commit()


def criar_expositor(feira_id: int, dados: dict) -> dict:
    d = _limpar(dados, _CAMPOS_EXP)
    d["feira_id"] = feira_id
    with _conn() as c:
        _ensure(c)
        row = c.execute(
            "INSERT INTO feira_expositores "
            "(feira_id, nome, estande, segmento, contato, site, interesse, observacoes, dossie) "
            "VALUES (%(feira_id)s, %(nome)s, %(estande)s, %(segmento)s, %(contato)s, %(site)s, "
            "%(interesse)s, %(observacoes)s, %(dossie)s) RETURNING *",
            d,
        ).fetchone()
        c.commit()
        return row


def atualizar_expositor(eid: int, dados: dict) -> dict | None:
    d = _limpar(dados, _CAMPOS_EXP)
    d["id"] = eid
    with _conn() as c:
        _ensure(c)
        row = c.execute(
            "UPDATE feira_expositores SET nome=%(nome)s, estande=%(estande)s, segmento=%(segmento)s, "
            "contato=%(contato)s, site=%(site)s, interesse=%(interesse)s, observacoes=%(observacoes)s, "
            "dossie=%(dossie)s WHERE id=%(id)s RETURNING *",
            d,
        ).fetchone()
        c.commit()
        return row


def obter_expositor(eid: int) -> dict | None:
    with _conn() as c:
        _ensure(c)
        return c.execute("SELECT * FROM feira_expositores WHERE id = %s", (eid,)).fetchone()


def listar_com_dossie() -> list[dict]:
    """Expositores que já têm dossiê (os que dá pra demonstrar), com o nome da feira."""
    with _conn() as c:
        _ensure(c)
        return c.execute(
            "SELECT e.id, e.nome, e.segmento, f.nome AS feira "
            "FROM feira_expositores e JOIN feiras f ON f.id = e.feira_id "
            "WHERE e.dossie IS NOT NULL AND btrim(e.dossie) <> '' "
            "ORDER BY f.nome, e.nome"
        ).fetchall()


def excluir_expositor(eid: int) -> None:
    with _conn() as c:
        _ensure(c)
        c.execute("DELETE FROM feira_expositores WHERE id = %s", (eid,))
        c.commit()
