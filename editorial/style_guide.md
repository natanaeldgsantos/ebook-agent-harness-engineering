# Guia de estilo

## Voz e linguagem

- Português brasileiro, tom técnico e didático, sem jargão desnecessário.
- Introduzir o termo inglês e seu significado na primeira ocorrência; depois manter a forma escolhida.
- Preferir frases diretas e parágrafos com uma ideia principal.
- Usar exemplos apenas quando relevantes para o conceito; não confundir ilustração com evidência.
- Definir siglas na primeira ocorrência e manter o glossário.

## Estrutura e formatação

- Um arquivo Markdown por capítulo, com um único título H1.
- Usar H2 para seções, H3 para subseções e listas apenas quando ajudam a leitura.
- Números dos capítulos ficam no nome de arquivo e no sumário, não no título H1 (o Quarto pode numerá-los).
- Manter o sumário centralizado em book/table_of_contents.md.
- Após o título H1 e no fim de cada página do livro, repetir a mesma linha de navegação: nome do livro, início, sumário, anterior e próximo (quando aplicável). Usar caminhos relativos, destacar a página corrente e separar a navegação do conteúdo com uma linha horizontal.
- Usar GitHub Flavored Markdown (GFM) como formato canônico. Não inserir atributos de título específicos de Quarto/Pandoc no Markdown do livro.
- Diagramas Mermaid devem usar blocos com identificador `mermaid`, sem chaves, e ter rótulos claros e explicação textual adjacente.
- Adaptações para publicação Quarto são aplicadas em uma cópia temporária pelo script `scripts/publish_book.py`.
- Caminhos e comandos em código inline; blocos de código com linguagem apropriada.

## Referências

Links Markdown legíveis apontam a fontes primárias. Registre fontes utilizadas em book/appendices/references.md e, quando pertinente, no BibTeX auxiliar. Não cite bibliografia que não foi consultada. Distinga documentação, relatos de experiência e evidência experimental.

## Status no sumário

- Acrescentar o marcador literal `[pending]` ao lado do título de cada capítulo planejado ou em escrita.
- Remover o marcador ao passar para em revisão ou aprovado, após desenvolver o texto.
- Manter o status editorial no capítulo e no roadmap coerentes e executar `python scripts/sync_toc.py`; a validação rejeita divergências.
