"""
Modo demonstração de feira pelo WhatsApp.

Quem conversa com o assistente pode pedir "feira", escolher uma empresa (expositor
com dossiê) e, a partir daí, o assistente responde COMO aquela empresa e capta leads
— até mandar "sair". Usa o dossiê já cadastrado na intranet (nada de base separada).
Estado por número no Redis, com expiração (não precisa limpar à mão).
"""

import asyncio
from functools import lru_cache

from assistant.config import get_settings

_TTL = 60 * 60 * 2  # 2h de inatividade e o modo empresa expira sozinho
_SEL_TTL = 60 * 10  # 10 min para escolher a empresa

_ENTRAR = {"feira", "modo feira", "demo", "demonstração", "demonstracao", "modo demonstração"}
_SAIR = {"sair", "sair da feira", "encerrar", "voltar", "modo normal"}


@lru_cache
def _redis():
    import redis.asyncio as redis

    return redis.from_url(get_settings().redis_url, decode_responses=True)


def _emp_key(wa: str) -> str:
    return f"feira:emp:{wa}"


def _sel_key(wa: str) -> str:
    return f"feira:sel:{wa}"


async def _menu(r, wa: str) -> str:
    itens = await asyncio.to_thread(_listar)
    if not itens:
        return (
            "Ainda não há empresa com dossiê cadastrado para demonstrar. "
            "Cadastre o dossiê na intranet (Feiras) e tente de novo."
        )
    await r.set(_sel_key(wa), "1", ex=_SEL_TTL)
    linhas = [f"{i + 1}. {x['nome']} — {x['feira']}" for i, x in enumerate(itens)]
    return (
        "🎪 *Modo demonstração de feira.* Qual empresa quer demonstrar?\n\n"
        + "\n".join(linhas)
        + "\n\nResponda com o número. (ou 'sair')"
    )


def _listar() -> list[dict]:
    from assistant import feiras

    return feiras.listar_com_dossie()


async def tratar(remote_jid: str, texto: str) -> str | None:
    """Devolve a resposta quando o modo feira trata a mensagem; None para seguir normal."""
    from assistant.agents.graph import answer_text
    from assistant.feiras import obter_expositor

    wa = remote_jid
    t = texto.strip()
    low = t.lower()
    r = _redis()

    if low in _SAIR:
        if await r.get(_emp_key(wa)) or await r.get(_sel_key(wa)):
            await r.delete(_emp_key(wa), _sel_key(wa))
            return "Saí do modo demonstração. 👋 Voltei ao atendimento normal da CognosBR."
        return None

    # Aguardando a escolha da empresa.
    if await r.get(_sel_key(wa)):
        itens = await asyncio.to_thread(_listar)
        alvo = None
        if t.isdigit() and 1 <= int(t) <= len(itens):
            alvo = itens[int(t) - 1]
        else:
            alvo = next((x for x in itens if x["nome"].lower() == low), None)
        if not alvo:
            return "Não entendi. Responda com o *número* da empresa da lista (ou 'sair')."
        await r.delete(_sel_key(wa))
        await r.set(_emp_key(wa), str(alvo["id"]), ex=_TTL)
        return (
            f"✅ Pronto! Agora respondo *como {alvo['nome']}*. "
            "Pergunte sobre a empresa e os produtos. Mande 'sair' quando quiser encerrar."
        )

    # Modo empresa ativo: o assistente responde como a empresa.
    emp_id = await r.get(_emp_key(wa))
    if emp_id:
        exp = await asyncio.to_thread(obter_expositor, int(emp_id))
        if exp:
            await r.expire(_emp_key(wa), _TTL)
            return await answer_text(t, session_id=f"wa:{wa}:feira", empresa=exp)
        await r.delete(_emp_key(wa))  # empresa sumiu; volta ao normal

    # Entrada no modo feira.
    if low in _ENTRAR or low.startswith("feira "):
        return await _menu(r, wa)

    return None
