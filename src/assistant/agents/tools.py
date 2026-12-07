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
