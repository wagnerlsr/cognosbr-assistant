"""Recuperação de trechos relevantes do portal (RAG) via pgvector."""

from functools import lru_cache

from assistant.config import get_settings

COLLECTION = "portal_conhecimentos"


def _sqlalchemy_url(url: str) -> str:
    """langchain-postgres espera o driver explícito (postgresql+psycopg://)."""
    if url.startswith("postgresql+"):
        return url
    return url.replace("postgresql://", "postgresql+psycopg://", 1)


@lru_cache
def get_vectorstore():
    from langchain_postgres import PGVector

    from assistant.llm import get_embeddings

    settings = get_settings()
    return PGVector(
        embeddings=get_embeddings(),
        collection_name=COLLECTION,
        connection=_sqlalchemy_url(settings.database_url),
        use_jsonb=True,
        async_mode=True,
    )


async def retrieve(query: str, k: int = 4) -> list:
    """Retorna os k trechos mais relevantes para a pergunta."""
    store = get_vectorstore()
    return await store.asimilarity_search(query, k=k)
