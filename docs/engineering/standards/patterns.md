# Design Patterns

Patterns são ferramentas com trade-offs — use quando resolvem um problema real,
não para "deixar bonito".

Relevantes neste projeto:

- **Strategy / DIP** — provedor de LLM e `Retriever` plugáveis por trás de uma interface.
- **Repository** — acesso a dados (leads, vetores) isolado atrás de um repositório.
- **Facade** — o grafo do agente expõe uma entrada simples (`answer(message, history)`)
  escondendo a orquestração.
- **Factory** — construção do modelo/embeddings a partir da configuração.

Evite: Singleton global mutável, herança profunda, e abstrações com um único
implementador "por via das dúvidas".
