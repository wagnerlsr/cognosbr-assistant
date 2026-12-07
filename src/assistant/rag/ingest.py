"""
Ingestão do conteúdo do portal para o RAG (pgvector).

ATENÇÃO: o portal é uma SPA (React) — o HTML cru NÃO traz o texto; ele é montado
pelo JavaScript. Por isso a coleta renderiza cada rota com um navegador headless
(Playwright) e extrai o texto visível. É também uma vitrine do tópico de scraping.

Fluxo: rotas → render (Playwright) → texto → chunking → embeddings → pgvector.

Rode com:  python -m assistant.rag.ingest
(a implementação completa entra na Fase 1, passo 2)
"""

PORTAL_BASE = "https://cognosbr.com.br"


def portal_routes() -> list[str]:
    """
    Rotas de conteúdo a indexar. TODO: gerar a lista a partir dos domínios/tópicos
    de knowledge.ts (ex.: exportar um knowledge.json no build do portal) em vez de
    manter à mão.
    """
    return [f"{PORTAL_BASE}/conhecimentos"]


async def render_text(url: str) -> str:
    """Renderiza a rota (SPA) e devolve o texto visível. TODO: Playwright."""
    raise NotImplementedError("Ingestão com Playwright entra no passo 2 da Fase 1.")


async def ingest() -> None:
    """Coleta, faz chunking, gera embeddings e grava no pgvector. TODO."""
    raise NotImplementedError


if __name__ == "__main__":
    import asyncio

    asyncio.run(ingest())
