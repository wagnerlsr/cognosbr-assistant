# Git workflow

- Mensagem de commit: imperativo, presente, foco no **porquê**.
  - Bom: `Trata timeout na chamada da OpenAI com retry e fallback`
  - Ruim: `fix bug` / `ajustes`
- Commits pequenos e focados em uma mudança lógica.
- Nunca commitar segredos (`.env`, chaves).

## Ao FINAL de todo desenvolvimento
- **Revise o diff** inteiro contra os padrões (`docs/engineering/standards/`).
- **Rode os testes** cobrindo os caminhos principais.
- Rode o **SonarQube** se houver no pipeline (code smells, vulnerabilidades, cobertura).
