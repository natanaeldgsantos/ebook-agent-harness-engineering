# Registro de revisão — capítulo 03: Estrutura do projeto

## Resultado

- **Resultado da revisão técnica:** encaminhar
- **Bloqueadores abertos:** 0
- **Aprovação humana:** pendente

Data do trabalho editorial: 2026-12-29. Primeiro piloto do playbook formalizado; o conteúdo está destinado ao estado em revisão, sem aprovação pelo autor.

## Fontes e pesquisa

Um subagente pesquisador consultou documentação primária e entregou uma matriz de afirmações, URLs e restrições. O editor também consultou as fontes e limitou as afirmações ao que estava documentado. As dez fontes distintas utilizadas constam no capítulo, no apêndice e no catálogo bibliográfico.

| Afirmação ou tema | Fonte | Limite |
|---|---|---|
| AGENTS.md como mapa para conhecimento organizado no repositório | [Lopopolo, OpenAI](https://openai.com/pt-BR/index/harness-engineering/) | Relato de experiência, não regra de tamanho nem benchmark |
| AGENTS.md como convenção aberta | [AGENTS.md](https://agents.md/) | Não implica descoberta universal |
| Descoberta Codex e escopo | [Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md) | Depende da configuração e do diretório de trabalho |
| Claude Code: AGENTS.md e importações de CLAUDE.md | [How Claude remembers your project](https://code.claude.com/docs/en/memory) | Suporte depende da versão/configuração; importação usada quando necessária |
| Formato e nomes de skills | [Specification](https://agentskills.io/specification) | Padrão do pacote, não descoberta universal |
| Caminho de skills do Codex | [Build skills](https://developers.openai.com/codex/skills) | Escopos específicos; não implica equivalência com outros clientes |
| Caminho de skills do Claude Code | [Extend Claude with skills](https://code.claude.com/docs/en/skills) | Escopo de projeto; diferenças de configuração |
| Arquivos ignorados | [gitignore](https://git-scm.com/docs/gitignore) | Não remove arquivos já rastreados |
| Hooks do Git | [githooks](https://git-scm.com/docs/githooks) | Controle local, não garantia universal |
| Workflows em CI | [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) | A proteção de merge depende da configuração |

## Critérios de aceite

| ID | Resultado | Evidência |
|---|---|---|
| CA-01 | atendido | Três fronteiras e diagrama |
| CA-02 | atendido | Estruturas mínima e evolutiva, responsabilidades |
| CA-03 | atendido | Instruções, regras e descoberta; documentação primária |
| CA-04 | atendido | Adaptadores, fonte canônica, versionamento |
| CA-05 | atendido | Quality gates, aplicação prática, antipadrões e checklist |
| CA-06 | atendido | Introdução, síntese e referências; navegação padronizada |

## Parecer e correções

Participaram um editor e dois subagentes distintos: pesquisador e revisor. O revisor concluiu que CA-01 a CA-06 estavam atendidos pelo conteúdo e desenho do fluxo, condicionado à validação estrutural final. Nenhum bloqueador técnico foi identificado.

- Corrigido o termo estrangeiro hyphen para hífen no capítulo.
- Refinada a definição de fonte canônica no playbook: Markdown versionado no repositório GitHub.
- O revisor executou independentemente os 13 testes unitários e a verificação do sumário; confirmou que o validador rejeitava o parecer ainda pendente.
- Sugestões não bloqueantes para evoluções futuras: exemplos mais detalhados de descoberta em runtimes quando disponíveis; vínculo do parecer ao hash do conteúdo revisado; validação semântica da data de aprovação.

## Verificações executadas

- Teste negativo com o registro provisório: o validador rejeitou revisão não encaminhada, bloqueadores não registrados e critérios pendentes.
- Testes unitários de `validate_editorial.py`: 13 testes executados com sucesso.
- `python scripts/sync_toc.py` e `python scripts/sync_toc.py --check`: sumário sincronizado.
- `python scripts/validate_book.py`: aprovado com registro final; 18 capítulos e 15 pendentes no sumário.
- Hook local sobre o snapshot do índice Git: cenário válido aceito; alteração proposital da aprovação humana sem mudança de status rejeitada; registro correto restaurado.
- Pandoc GFM para HTML: um H1 e três blocos Mermaid preservados. Não confirma a renderização visual dos diagramas.

## Limitações e próximos passos

- Não foram executadas as CLIs Codex/Claude Code nem um projeto de software das árvores ilustrativas.
- Quarto e Mermaid CLI não estão disponíveis no ambiente; renderização visual não verificada.
- O gate verifica consistência declarativa, não identidade/autenticidade da revisão ou da aprovação, nem correção científica; não vincula o parecer a um hash do texto. Alterações substantivas exigem nova revisão pelo processo editorial.
- Não foram medidos tokens, custo ou desempenho dos agentes.
- Revisão humana pendente.
