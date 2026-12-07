# Testes

- Teste **comportamento**, não implementação interna.
- Nomes descrevem o cenário: `test_deve_qualificar_lead_quando_usuario_informa_empresa`.
- Cobertura mínima: **caminho feliz + principais casos de borda**.
- Testes de integração preferem **banco real** (Testcontainers / Postgres do compose) a mocks.
- Não mockar o que não precisa — mocks escondem bugs reais. Mocke só o que é caro/externo
  (ex.: a chamada à API da OpenAI) usando um provedor fake atrás da interface.
- Não testar getters/setters triviais.

## Avaliação do agente (evals)
Como a saída do LLM não é determinística, além dos testes unitários mantenha um
pequeno conjunto de **evals**: perguntas → critérios (respondeu pelo contexto? citou
fonte? qualificou o lead?). Serve de "gate" antes de promover mudanças de prompt.

## Cobertura / qualidade
Rodar os testes cobrindo os caminhos principais. Se houver **SonarQube** no pipeline,
usar para code smells e vulnerabilidades.
