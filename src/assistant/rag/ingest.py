"""
Ingestão do conhecimento para o RAG (pgvector).

Fonte: arquivos markdown curados em `data/` (perfil do Wagner, sobre a CognosBR,
conteúdo do portal). Cada arquivo é quebrado em chunks, vira embeddings e é gravado
no pgvector. Reexecutar substitui a coleção inteira (idempotente).

Rode com:  PYTHONPATH=src python -m assistant.rag.ingest
"""

from pathlib import Path

from assistant.config import get_settings
from assistant.rag.retriever import COLLECTION, _sqlalchemy_url

DATA_DIR = Path(__file__).resolve().parents[3] / "data"


def load_documents() -> list:
    from langchain_core.documents import Document

    docs = []
    for md in sorted(DATA_DIR.glob("*.md")):
        docs.append(Document(page_content=md.read_text(encoding="utf-8"), metadata={"source": md.name}))
    return docs


def _store(pre_delete: bool):
    from langchain_postgres import PGVector

    from assistant.llm import get_embeddings

    return PGVector(
        embeddings=get_embeddings(),
        collection_name=COLLECTION,
        connection=_sqlalchemy_url(get_settings().database_url),
        use_jsonb=True,
        pre_delete_collection=pre_delete,
    )


def ingest() -> int:
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    docs = load_documents()
    if not docs:
        raise SystemExit(f"Nenhum .md encontrado em {DATA_DIR}")

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_documents(docs)

    store = _store(pre_delete=True)
    store.add_documents(chunks)
    return len(chunks)


if __name__ == "__main__":
    n = ingest()
    print(f"Ingestão concluída: {n} chunks de {DATA_DIR}")
