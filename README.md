# Agent Harness Engineering

Projetando ambientes inteligentes, confiáveis e eficientes para o desenvolvimento de software com agentes de IA.

**Descrição para o GitHub:** Livro técnico em Markdown sobre arquitetura, práticas e ferramentas para desenvolver software com agentes de IA, com foco em confiabilidade, qualidade e eficiência.

Repositório indicado pelo autor: https://github.com/natanaeldgsantos/ebook-agent-harness-engineering.

**Versão editorial:** 0.1.0 · **Idioma:** português brasileiro · **Estado:** edição em desenvolvimento.

Este projeto usa GitHub Flavored Markdown (GFM) como fonte única de verdade. O conteúdo cresce capítulo por capítulo. Não é necessário instalar o Quarto para ler ou editar o livro.

## Comece por aqui

- [Sumário completo do livro](book/table_of_contents.md)
- [Página inicial](book/index.md)
- [Prefácio](book/preface.md)
- [Introdução](book/introduction.md)
- [Capítulo 01 — Fundamentos do Agent Harness](book/part_01_foundations/01_agent_harness.md)
- [Capítulo 02 — Agent Runtime](book/part_01_foundations/02_agent_runtime.md)
- [Capítulo 03 — Estrutura do projeto](book/part_02_architecture/03_project_structure.md)
- [Roadmap editorial](editorial/roadmap.md)
- [Glossário](book/appendices/glossary.md)

## Sumário

[Consulte o sumário completo](book/table_of_contents.md) para navegar pelas oito partes, pelos 18 capítulos e pelos apêndices.

## Organização

- `book/`: conteúdo canônico do livro, em Markdown.
- `editorial/`: regras, template, revisão e acompanhamento, incluindo [playbook de desenvolvimento](editorial/playbooks/develop_chapter.md), papéis, especificações e registros de revisão.
- `references/`: catálogo bibliográfico BibTeX, auxiliar às referências em Markdown.
- `assets/`: imagens e diagramas auxiliares; diagramas do livro podem ser definidos inline em Mermaid.
- `scripts/`: validação local.
- `dist/`: saída derivada da publicação.
- `_quarto.yml` e `index.qmd`: adaptadores de publicação, não são fontes duplicadas de conteúdo.
- `.github/workflows/`: validação em CI, caso o projeto seja enviado ao GitHub.

## Comandos

Com Python 3.10 ou posterior, na raiz do projeto:

```bash
python scripts/sync_toc.py
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/validate_book.py
python scripts/sync_toc.py --check
```

O marcador literal `[pending]` indica capítulos planejados ou em escrita; é removido dos capítulos em revisão ou aprovados. Atualize o status no capítulo e no roadmap e sincronize o sumário antes de preparar o commit.

Ative o hook versionado uma vez em cada clone local (Git Bash ou terminal):

```bash
git config core.hooksPath .githooks
```

A partir do capítulo 03, o gate exige especificação para capítulos em escrita; para capítulos em revisão ou aprovados, também verifica registro de revisão, critérios de aceite, referências e status da aprovação humana. Ele verifica consistência dos registros, não sua veracidade. O pré-commit verifica os arquivos preparados no índice Git e bloqueia inconsistências. A mesma validação é executada pelo GitHub Actions em cada push e pull request, inclusive quando o commit não passa pelo hook local. Para apenas conferir os marcadores, use `python scripts/sync_toc.py --check`.

Para publicar localmente, instale o [Quarto](https://quarto.org/docs/get-started/) e execute:

```bash
quarto check
python scripts/publish_book.py preview
python scripts/publish_book.py render
```

O script prepara uma cópia temporária compatível com Quarto, preservando os títulos e diagramas do Markdown original. A prévia usa uma cópia instantânea: execute novamente para carregar novas alterações. A saída HTML de render fica em `dist/`. PDF, EPUB e DOCX são formatos futuros, não habilitados nesta edição.

Em um futuro repositório GitHub, recomenda-se começar privado e revisar o conteúdo antes de torná-lo público. Nenhum remoto é necessário para trabalhar localmente. Os termos de licença e a atribuição final de autoria ainda dependem de decisão editorial (consulte LICENSE).

## Referências de produção

- [Estrutura de livros no Quarto](https://quarto.org/docs/books/book-structure)
- [Inclusões de Markdown no Quarto](https://quarto.org/docs/authoring/includes.html)
