# Agent Harness Engineering

Projetando ambientes inteligentes, confiáveis e eficientes para o desenvolvimento de software com agentes de IA.

**Descrição para o GitHub:** Livro técnico em Markdown sobre arquitetura, práticas e ferramentas para desenvolver software com agentes de IA, com foco em confiabilidade, qualidade e eficiência.

Repositório indicado pelo autor: https://github.com/natanaeldgsantos/ebook-agent-harness-engineering.

**Versão editorial:** 0.1.0 · **Idioma:** português brasileiro · **Estado:** edição em desenvolvimento.

Este projeto usa Markdown como fonte única de verdade. O conteúdo cresce capítulo por capítulo. Não é necessário instalar o Quarto para ler ou editar o livro.

## Comece por aqui

- [Página inicial](book/index.md)
- [Prefácio](book/preface.md)
- [Introdução](book/introduction.md)
- [Capítulo 01 — Fundamentos do Agent Harness](book/part_01_foundations/01_agent_harness.md)
- [Roadmap editorial](editorial/roadmap.md)
- [Glossário](book/appendices/glossary.md)

## Sumário

### I — Fundamentos

- [01 — Fundamentos do Agent Harness](book/part_01_foundations/01_agent_harness.md)
- [02 — Agent Runtime](book/part_01_foundations/02_agent_runtime.md)

### II — Arquitetura

- [03 — Estrutura do projeto](book/part_02_architecture/03_project_structure.md)
- [04 — Context Engineering](book/part_02_architecture/04_context_engineering.md)
- [05 — Rules & Policies](book/part_02_architecture/05_rules_and_policies.md)

### III — Capacidades

- [06 — Skill Engineering](book/part_03_capabilities/06_skill_engineering.md)
- [07 — Tools & MCP](book/part_03_capabilities/07_tools_and_mcp.md)

### IV — Metodologias

- [08 — Discovery & Grill Me](book/part_04_methodologies/08_discovery_and_grill_me.md)
- [09 — Spec-Driven Development](book/part_04_methodologies/09_spec_driven_development.md)
- [10 — Planning & State Management](book/part_04_methodologies/10_planning_and_state.md)

### V — Execução e orquestração

- [11 — Agent Orchestration](book/part_05_execution/11_agent_orchestration.md)
- [12 — Execution Environment](book/part_05_execution/12_execution_environment.md)
- [13 — Hooks & Lifecycle](book/part_05_execution/13_hooks_and_lifecycle.md)

### VI — Qualidade e segurança

- [14 — Verification & Quality Gates](book/part_06_quality/14_verification.md)
- [15 — Security Engineering](book/part_06_quality/15_security_engineering.md)

### VII — Otimização

- [16 — Observability & Evals](book/part_07_optimization/16_observability_and_evals.md)
- [17 — Harness Optimization](book/part_07_optimization/17_harness_optimization.md)

### VIII — Implementação

- [18 — Harness Blueprint](book/part_08_implementation/18_harness_blueprint.md)

## Organização

- `book/`: conteúdo canônico do livro, em Markdown.
- `editorial/`: regras, template, revisão e acompanhamento, incluindo [método e ferramentas editoriais](editorial/editorial_tools.md).
- `references/`: catálogo bibliográfico BibTeX, auxiliar às referências em Markdown.
- `assets/`: imagens e diagramas auxiliares; diagramas do livro podem ser definidos inline em Mermaid.
- `scripts/`: validação local.
- `dist/`: saída derivada da publicação.
- `_quarto.yml` e `index.qmd`: adaptadores de publicação, não são fontes duplicadas de conteúdo.
- `.github/workflows/`: validação em CI, caso o projeto seja enviado ao GitHub.

## Comandos

Com Python 3.10 ou posterior, na raiz do projeto:

```bash
python scripts/validate_book.py
```

Para publicar localmente, instale o [Quarto](https://quarto.org/docs/get-started/) e execute:

```bash
quarto check
quarto preview
quarto render
```

A saída HTML fica em `dist/`. PDF, EPUB e DOCX são formatos futuros, não habilitados nesta edição.

Em um futuro repositório GitHub, recomenda-se começar privado e revisar o conteúdo antes de torná-lo público. Nenhum remoto é necessário para trabalhar localmente. Os termos de licença e a atribuição final de autoria ainda dependem de decisão editorial (consulte LICENSE).

## Referências de produção

- [Estrutura de livros no Quarto](https://quarto.org/docs/books/book-structure)
- [Inclusões de Markdown no Quarto](https://quarto.org/docs/authoring/includes.html)
