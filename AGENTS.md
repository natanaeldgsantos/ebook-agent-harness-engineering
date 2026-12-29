# Instruções para agentes — projeto editorial

## Objetivo

Manter um livro técnico em português brasileiro, com Markdown como fonte canônica.

## Fluxo de trabalho

A partir do capítulo 03, siga o [playbook editorial](editorial/playbooks/develop_chapter.md), com os papéis de editor, pesquisador e revisor. Ao desenvolver capítulo, realizar pesquisa e revisão independente por dois subagentes quando a delegação estiver disponível e autorizada; registrar a limitação se não estiver. Use spec antes da escrita e registre evidências da revisão.

1. Leia o roadmap, o guia de estilo e o capítulo pertinente.
2. Delimite o escopo solicitado; não desenvolva capítulos planejados sem autorização.
3. Consulte fontes primárias para afirmações técnicas verificáveis; não invente referências, resultados ou versões.
4. Preserve a separação entre fatos, propostas arquiteturais e hipóteses.
5. Edite os arquivos Markdown do livro, não as saídas geradas em `dist/`.
6. Registre mudanças relevantes em CHANGELOG.md e atualize o status do capítulo e o roadmap em conjunto.
7. Execute `python scripts/sync_toc.py` para sincronizar os marcadores `[pending]`, `python -m unittest discover -s scripts -p 'test_*.py'` e `python scripts/validate_book.py` antes de preparar o commit; quando possível, renderize com Quarto.
8. Em clones locais, ative o hook versionado com `git config core.hooksPath .githooks`. Nunca desative a validação para contornar erros.

## Skills editoriais selecionadas

- [Doc Coauthoring — Anthropic](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md): consultar na escrita e revisão de capítulos.
- [Mermaid Diagrams — Softaworks](https://github.com/softaworks/agent-toolkit/blob/main/skills/mermaid-diagrams/SKILL.md): consultar quando o conteúdo exigir um diagrama.

Priorizar o conteúdo; não ampliar o catálogo de skills ou introduzir novas dependências sem necessidade e aprovação.

## Restrições

- Manter cabeçalho e rodapé de navegação idênticos nas páginas do livro, com links relativos para início, sumário, anterior e próximo quando aplicável.
- Priorizar GitHub Flavored Markdown em todos os arquivos do livro: títulos simples e blocos Mermaid com identificador `mermaid`, sem chaves.
- Manter adaptações específicas do Quarto na camada de publicação.
- UTF-8, nomes em snake_case, exceto convenções de ferramentas (README.md, AGENTS.md, LICENSE, CHANGELOG.md).
- Não alterar autoria, licença, publicação ou estrutura global sem decisão editorial.
- Não expor secrets nem incluir dados internos de sistemas reais.
- Não declarar revisão, teste ou publicação que não tenha sido realizado.
- Não criar repositório remoto, executar push ou publicar sem autorização.
