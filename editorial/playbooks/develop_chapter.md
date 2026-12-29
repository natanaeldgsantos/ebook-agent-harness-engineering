# Playbook — desenvolvimento de capítulos

## Objetivo e limites

Produzir capítulos tecnicamente fundamentados, legíveis e verificáveis, em incrementos pequenos. O conteúdo em Markdown versionado no repositório GitHub é a fonte canônica; somente o capítulo autorizado e seus artefatos associados podem ser atualizados. Este fluxo é editorial, não um runtime próprio: a coordenação pode ser realizada pelo agente principal com subagentes, ferramentas e scripts existentes.

## Papéis

| Papel | Responsabilidade | Entrega |
|---|---|---|
| [Editor](../agents/editor.md) | Orquestrar, delimitar, escrever, resolver conflitos e verificar | Especificação, capítulo e consolidação |
| [Pesquisador](../agents/researcher.md) | Pesquisar fontes primárias e verificar afirmações | Relatório de fontes e limitações |
| [Revisor](../agents/reviewer.md) | Ler o rascunho independentemente, confrontar critérios e contestar afirmações | Parecer, defeitos e recomendações |
| Autor humano | Decidir escopo, resolver escolhas relevantes e aprovar edição | Aprovação registrada |

Utilizar normalmente um editor e dois subagentes distintos (pesquisa e revisão) quando a delegação estiver disponível e autorizada. Para uma correção pequena, o editor pode executar as verificações sozinho; nesse caso não declarar revisão independente. Nenhum papel pode aprovar em nome do autor.

## Entradas

- Roadmap, capítulo anterior, placeholder atual e glossário.
- Guia de estilo, regras de escrita, checklist e template.
- Especificação do capítulo, em `editorial/specs/chapter_NN.md`.
- Fontes primárias acessíveis e autorizadas.

## Fluxo de trabalho

```mermaid
flowchart TD
    A["Ler contexto e definir escopo"] --> B["Especificar objetivos e critérios"]
    B --> C["Pesquisar fontes primárias"]
    B --> D["Planejar estrutura e diagramas"]
    C --> E["Escrever capítulo"]
    D --> E
    E --> F["Revisão técnica e editorial independente"]
    F --> G{"Há bloqueadores?"}
    G -->|Sim| E
    G -->|Não| H["Consolidar referências e registro de revisão"]
    H --> I["Sincronizar sumário e executar verificadores"]
    I --> J{"Gates estruturais passaram?"}
    J -->|Não| H
    J -->|Sim| K["Commit e verificação da CI"]
    K --> L["Aguardar aprovação humana"]
```

| Etapa | Procedimento | Critério de saída |
|---|---|---|
| 1. Contexto e discovery | Ler artefatos, identificar lacunas e decisões | Escopo claro e sem sobreposição; perguntar somente se houver decisão bloqueante |
| 2. SDD editorial | Criar spec com objetivos, escopo, seções, critérios identificados e verificação planejada | Spec explicitamente registrada antes de produzir o capítulo |
| 3. Pesquisa | Usar subagente pesquisador; verificar fontes oficiais, datas, versão e limitações | Matriz de afirmações e fontes realmente consultadas |
| 4. Escrita | Redigir seguindo template; usar Mermaid quando útil; identificar exemplos hipotéticos | Rascunho atende aos objetivos e critérios |
| 5. Revisão | Entregar rascunho e spec a um revisor diferente do autor; corrigir bloqueadores e pedir reconferência quando alterado substancialmente | Parecer sem bloqueadores para disponibilizar em revisão |
| 6. Evidências | Registrar critérios, fontes, parecer, correções e limitações no relatório do capítulo | Registro rastreável; não confundir evidência estrutural com aprovação técnica |
| 7. Verificação | Atualizar capítulo, roadmap, glossário, referências e changelog; sincronizar sumário; executar testes e validador | Saídas registradas, sem erro estrutural |
| 8. Commit e CI | Conferir diff, preservar alterações anteriores, commit conforme autorização e verificar CI | Commit confirmado; resultado da CI informado sem presumir sucesso |
| 9. Aprovação | Autor lê e aprova explicitamente | Somente então atualizar status para aprovado |

Grill Me é a abordagem para esclarecer decisões ambíguas, não uma exigência de realizar uma entrevista a cada capítulo. Aplicar perguntas focadas quando houver alternativas significativas não resolvidas; se o escopo já foi definido, avançar com premissas explícitas. Não desenvolver capítulos seguintes sem autorização.

## Estados editoriais e quality gates

- **Planejado:** placeholder e marcador `[pending]`.
- **Em escrita:** spec registrada; ainda pendente no sumário.
- **Em revisão:** conteúdo desenvolvido, spec, relatório de revisão, fontes, validador e testes. Pendências não bloqueantes são registradas; aprovação humana ainda não concedida.
- **Aprovado:** aprovação humana explícita registrada no relatório, com referência e data; status coerente em capítulo, roadmap e sumário.

A revisão automatizada não é revisão científica por pares. Verificadores estruturais não comprovam a veracidade das fontes, a qualidade do texto nem a autoria de uma aprovação. Uma falha bloqueante, ausência de fonte para afirmação central ou resultado de verificação inconsistente impede entregar o capítulo como em revisão. Quando uma verificação opcional não puder ser executada (por exemplo, Quarto ausente), registrar a limitação sem alegar aprovação desse teste.

## Artefatos e evidências

Cada capítulo a partir do 03 que entrar em escrita precisa de uma spec Markdown. Ao avançar para em revisão ou aprovado, precisa também de um relatório em `editorial/reviews/chapter_NN.md`, usando o [modelo](../reviews/review_template.md). Os capítulos 01 e 02 precedem este fluxo e não recebem retrospectivamente pareceres fictícios.

- Spec: usar [modelo](../specs/spec_template.md), critérios com IDs CA-01, CA-02 etc.
- Relatório: um registro por capítulo; manter evidências relevantes e fonte das afirmações, não raciocínio interno ou logs de conversas.
- Mudanças substantivas exigem nova revisão e atualização do relatório. Registrar o conteúdo efetivamente revisado; não reutilizar parecer antigo como se fosse atual.
- Métricas: quando mensuráveis, registrar número de fontes distintas, critérios atendidos/pendentes, testes e bloqueadores. Tokens, custos ou tempo só se houver medição confiável.
- Rodar na raiz do projeto:

```bash
python scripts/sync_toc.py
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/validate_book.py
python scripts/sync_toc.py --check
```

Git hook local e GitHub Actions executam o validador. A CI também executa testes do novo gate editorial. A sincronização é explícita: o hook não altera nem prepara arquivos automaticamente. Publicar outros formatos é uma ação separada e depende da solicitação.
