# Princípios

Tratados como ferramentas, não como regras de "código perfeito".

## SOLID
- **SRP** — uma classe/módulo, uma razão para mudar.
- **OCP** — aberto a extensão, fechado a modificação (ex.: novo provedor de LLM sem mexer no resto).
- **LSP** — subtipos substituíveis sem surpresa.
- **ISP** — interfaces pequenas e específicas.
- **DIP** — dependa de abstrações (ex.: o agente depende de um `Retriever`, não do pgvector direto).

## Clean Code
- Nomes expressivos; sem magic numbers.
- Funções pequenas, com responsabilidade única.
- Guard clauses / early return em vez de `else` aninhado.
- Não comentar o óbvio; comentar o "porquê".

## YAGNI / KISS
- Não abstraia por antecipação — três linhas parecidas não justificam extração.
- Não adicione tratamento para cenários impossíveis; confie nas garantias do framework.
- Sem feature flags/shims de retrocompatibilidade quando dá para mudar o código direto.
