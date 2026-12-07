"""Ferramentas do agente (tool calling). Executadas pelo código, não pelo modelo."""

from langchain_core.tools import tool


@tool
async def search_knowledge(query: str) -> str:
    """Busca informações sobre Wagner Rodrigues, a CognosBR, seus serviços e o conteúdo
    técnico do portal. Use SEMPRE que a pergunta for sobre o profissional, a empresa ou
    algum tema técnico — e responda com base no que for retornado."""
    from assistant.rag.retriever import retrieve

    docs = await retrieve(query, k=6)
    if not docs:
        return "Nada encontrado na base de conhecimento."
    return "\n\n".join(f"[fonte: {d.metadata.get('source', '?')}]\n{d.page_content}" for d in docs)


@tool
def web_search(query: str) -> str:
    """Busca informações ATUAIS ou gerais na internet (notícias, cotações, fatos recentes,
    novidades de tecnologia) que NÃO estão na base da CognosBR. Use somente quando
    search_knowledge não cobrir a pergunta. Não use para dados sobre o Wagner, a CognosBR
    ou o portal — para isso use search_knowledge."""
    try:
        from ddgs import DDGS
    except ImportError:
        return "Busca na internet indisponível no momento."

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
    except Exception:
        return "Não consegui buscar na internet agora; tente novamente em instantes."

    if not results:
        return "Nada encontrado na internet para essa busca."
    return "\n\n".join(
        f"[{r.get('title', '')}] {r.get('body', '')} (fonte: {r.get('href', '')})"
        for r in results
    )


@tool
def register_lead(
    nome: str,
    empresa: str = "",
    necessidade: str = "",
    email: str = "",
    whatsapp: str = "",
) -> str:
    """Registra o contato de um possível cliente/interessado. Use quando a pessoa
    demonstrar interesse comercial e fornecer ao menos nome e empresa, com e-mail OU
    WhatsApp. Confirme os dados com a pessoa antes de registrar."""
    from assistant.leads.repository import Lead, ensure_schema, save_lead

    ensure_schema()
    lead_id = save_lead(
        Lead(
            nome=nome,
            empresa=empresa or None,
            necessidade=necessidade or None,
            email=email or None,
            whatsapp=whatsapp or None,
            origem="web-chat",
        )
    )
    return f"Contato registrado (id {lead_id}). O Wagner vai retornar em breve."
