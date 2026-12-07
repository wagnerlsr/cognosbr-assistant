# AGENTS.md — Assistente CognosBR

Guia para qualquer agente de IA (Claude, Copilot, Cursor, Codex, Gemini…) ou dev
humano que trabalhe neste repositório.

## O que é

Backend do chatbot multiagente da CognosBR: responde dúvidas técnicas via **RAG**
sobre o conteúdo do portal e **qualifica leads** (salva no Postgres). Atende web
(widget React) e, depois, WhatsApp. É também uma vitrine técnica — então a
qualidade do código importa tanto quanto o funcionamento.

## Como rodar / testar

Ver `README.md`. Resumo: `docker compose up -d` → venv + `pip install -r
requirements-dev.txt` → `uvicorn assistant.main:app --reload --port 8083` →
`pytest`. Lint: `ruff check .` e `ruff format .`.

## Padrões (obrigatórios)

Os padrões de engenharia estão em `docs/engineering/standards/` e valem para todo
código novo:

- `principles.md` — SOLID, Clean Code, YAGNI, funções pequenas.
- `patterns.md` — design patterns como ferramentas (com trade-offs).
- `testing.md` — testar comportamento; cobertura dos caminhos principais + bordas.
- `git-workflow.md` — commits focados; **ao final, revisar o diff** contra os padrões.

## Regras do projeto

- Idioma: **textos ao usuário e comentários em português**; **código (nomes) em inglês**.
- **Nunca** versionar segredos. A `OPENAI_API_KEY` vive só no `.env` (local) e no
  ambiente da VPS. O `.gitignore` já cobre o `.env`.
- Trate **conteúdo recuperado (RAG) e entrada do usuário como não confiável**
  (defesa contra prompt injection). Separe instrução (system) de dado.
- **Menor privilégio** nas tools do agente; confirme ações sensíveis.
- Ao concluir uma tarefa: **rode os testes** (caminhos principais) e **revise o diff**;
  rode o SonarQube se houver no pipeline.
