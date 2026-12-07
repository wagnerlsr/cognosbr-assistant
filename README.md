# Assistente CognosBR

Chatbot multiagente (demo e ferramenta real do site) que responde dúvidas técnicas
usando **RAG sobre o conteúdo do portal** e **qualifica leads** salvando no Postgres.
O mesmo backend atende **web** (widget React no portal) e, numa fase seguinte, **WhatsApp**.

> Vitrine técnica da CognosBR: RAG + multiagente (LangGraph) + tool calling + streaming,
> construído com padrões de engenharia e testes.

## Stack

- **Python 3.12 + FastAPI** — API e streaming (SSE).
- **LangChain + LangGraph** — orquestração multiagente.
- **OpenAI** — LLM e embeddings (chave só no servidor).
- **pgvector (PostgreSQL)** — base vetorial do RAG.
- **Redis** — sessão/memória curta e rate limit.

## Rodar local

```bash
# 1. Infra (Postgres+pgvector e Redis)
docker compose up -d

# 2. Ambiente Python
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# 3. Configuração
cp .env.example .env    # preencha OPENAI_API_KEY

# 4. API
uvicorn assistant.main:app --reload --port 8083
# health: http://localhost:8083/health

# 5. Testes
pytest
```

## Estrutura

```
src/assistant/
├── main.py          app FastAPI + CORS + rotas
├── config.py        configurações (pydantic-settings)
├── llm.py           provedor de LLM/embeddings (OpenAI, plugável)
├── api/chat.py      endpoint de chat com streaming (SSE)
├── agents/graph.py  grafo multiagente (LangGraph)
├── rag/             ingestão (scraping do portal) + retriever (pgvector)
└── leads/           repositório de leads (Postgres)
```

Padrões de engenharia do projeto: ver `AGENTS.md` e `docs/engineering/`.

## Fases

1. **MVP web** — backend (FastAPI + LangGraph + pgvector) + widget React no portal.
2. **WhatsApp** — Evolution API + n8n reusando o mesmo backend.
3. **Portfólio** — página no portal com arquitetura, código sanitizado e "experimente".
