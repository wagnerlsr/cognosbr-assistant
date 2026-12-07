"""Provedor de LLM e embeddings. Isolado atrás de funções para ficar plugável."""

from functools import lru_cache

from assistant.config import get_settings


@lru_cache
def get_chat_model():
    """Modelo de chat (streaming). Import tardio: só exige langchain-openai quando usado."""
    from langchain_openai import ChatOpenAI

    settings = get_settings()
    return ChatOpenAI(
        model=settings.openai_chat_model,
        api_key=settings.openai_api_key,
        temperature=0.3,
        streaming=True,
    )


@lru_cache
def get_embeddings():
    """Modelo de embeddings para o RAG."""
    from langchain_openai import OpenAIEmbeddings

    settings = get_settings()
    return OpenAIEmbeddings(
        model=settings.openai_embedding_model,
        api_key=settings.openai_api_key,
    )
