# Especificação — capítulo 03: Estrutura do projeto

## Objetivo

Ensinar a estruturar um repositório de software legível por agentes e pessoas, separando conhecimento, regras, artefatos de trabalho, automação e integrações específicas de runtime.

## Escopo

- Dentro: responsabilidades das pastas; arquitetura mínima e evolutiva; fonte canônica e adaptadores Codex/Claude Code; estrutura de documentação, regras, skills, especificações, testes e evidências; versionamento, validação e isolamento.
- Fora: construir SDK, runtime ou ferramenta de software completa; detalhar engenharia de contexto, políticas, skills, MCP, SDD, hooks, segurança ou orquestração que terão capítulos próprios.
- Premissas: o harness híbrido é a estratégia inicial do livro; o layout é uma proposta, não um padrão universal; convenções snake_case são adotadas onde não conflitam com protocolos ou ferramentas.

## Objetivos de aprendizagem

- Distinguir responsabilidades do produto, harness de projeto e runtime.
- Organizar um layout mínimo e expandi-lo conforme necessidades reais.
- Identificar fonte canônica, projeções específicas de runtime e caminhos de descoberta.
- Distinguir artefatos versionados, derivados e estado local/sensível.
- Verificar uma estrutura antes de adicionar um novo runtime.

## Estrutura planejada

- Introdução e princípios.
- Camadas e estrutura mínima/evolutiva, com árvores e diagramas.
- Responsabilidades dos artefatos, adaptadores e convenções.
- Ciclo de trabalho e verificação, aplicação prática, antipadrões, checklist e síntese.

## Critérios de aceite

| ID | Critério | Verificação |
|---|---|---|
| CA-01 | Distinguir produto, núcleo portátil e adaptadores, incluindo dependências e fronteiras | Conceitos e diagrama de camadas |
| CA-02 | Propor árvore mínima e evolução justificada, sem pastas vazias obrigatórias | Layouts e tabela de responsabilidades |
| CA-03 | Diferenciar convenções reais de Codex, Claude Code e Agent Skills da proposta do livro | Documentação oficial consultada e exceções de nomes |
| CA-04 | Explicar fonte canônica, rastreabilidade e descoberta; evitar duplicação e segredos | Estratégia de versionamento e auditoria |
| CA-05 | Mostrar procedimento de adoção incremental, critérios de verificação e antipadrões | Aplicação prática, checklist e gates |
| CA-06 | Manter continuidade do capítulo 02, preparar capítulo 04 e preservar regras GFM | Revisão editorial, fontes, links, navegação e validação |

## Plano de verificação

Pesquisa primária independente, revisão técnica por outro subagente, análise das árvores e diagramas, testes negativos do gate editorial, sincronização do sumário e validação estrutural. Render Quarto e Mermaid nativo somente se disponíveis; registrar limitações. O capítulo será encaminhado em revisão, não aprovado.
