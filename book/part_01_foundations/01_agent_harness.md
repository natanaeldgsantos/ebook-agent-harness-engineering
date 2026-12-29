# Fundamentos do Agent Harness

**Agent Harness Engineering** · [Início](../index.md) · [Sumário](../table_of_contents.md) · [← Anterior](../table_of_contents.md) · [Próximo →](02_agent_runtime.md)

---

> **Status editorial:** em revisão — primeira versão do texto.

## Objetivos de aprendizagem

Ao final deste capítulo, o leitor deverá ser capaz de:

- diferenciar um modelo de linguagem, um agente e um harness;
- identificar as responsabilidades das camadas de um harness de desenvolvimento;
- entender por que controle, contexto e verificação importam tanto quanto capacidade do modelo;
- comparar uma extensão nativa, uma abordagem híbrida e um runtime próprio;
- formular uma estratégia incremental para criar seu primeiro harness.

## O problema que estamos tentando resolver

Um agente de IA pode interpretar uma solicitação, propor uma alteração e produzir código. Isso não garante que o código atenda ao problema, respeite a arquitetura existente ou funcione no ambiente real. A diferença é significativa: produzir uma resposta plausível é uma atividade distinta de entregar software correto, seguro e manutenível.

Em uma tarefa de engenharia, o agente precisa conhecer o estado do repositório, os requisitos, as convenções, os contratos e os limites de suas permissões. Precisa também de meios para pesquisar, editar, executar e testar. Por fim, é necessário observar o resultado para decidir se a tarefa está realmente concluída.

O Agent Harness reúne os mecanismos que tornam esse ciclo possível. O objetivo não é eliminar toda incerteza do modelo, mas reduzir a dependência de decisões improvisadas, tornar resultados verificáveis e limitar o impacto dos erros.

Em fevereiro de 2026, Ryan Lopopolo descreveu uma experiência de desenvolvimento centrado em agentes na OpenAI. O relato destaca o investimento no ambiente, na acessibilidade do conhecimento do repositório e nos ciclos de feedback. É um estudo de caso, não uma promessa de produtividade para todos os projetos ([Lopopolo, 2026](https://openai.com/pt-BR/index/harness-engineering/)).

## Modelo, agente e harness

Um modelo de linguagem, ou LLM (*Large Language Model*), é o componente que interpreta informações e gera respostas. Um agente combina o modelo com um objetivo e mecanismos de interação, podendo executar ferramentas e adaptar seus próximos passos ao resultado observado. O harness é a infraestrutura de software e engenharia que fornece suporte, contexto, limites e meios de verificação ao agente.

| Componente | Responsabilidade central |
|---|---|
| Modelo | Interpretar informações, produzir texto ou decisões e propor ações. |
| Agente | Conduzir uma tarefa em direção ao objetivo, interagindo com ferramentas e resultados. |
| Runtime | Executar o ciclo de interação com o modelo, gerenciar chamadas de ferramentas, estado e término da execução. |
| Harness | Organizar o runtime, o contexto, as capacidades, o ambiente e os controles necessários ao trabalho. |

Essas fronteiras são conceituais. Na prática, um produto pode agrupar vários desses componentes. Um runtime de programação pode já oferecer mecanismos de sandbox, ferramentas e recuperação de contexto. Não precisamos reimplementá-los para ter um harness próprio: podemos configurá-los e complementá-los.

Chamaremos de **harness de projeto** a camada reutilizável de práticas, configurações, documentação e controles adicionada ao runtime. Essa definição é uma convenção do livro.

```mermaid
flowchart TD
    H["Pessoa ou equipe: objetivo e decisões"]
    A["Agente + runtime"]
    M["Modelo de linguagem"]
    C["Contexto, regras, skills"]
    T["Ferramentas e ambiente de execução"]
    V["Verificação e feedback"]
    H --> A
    A <--> M
    C --> A
    A <--> T
    T --> V
    V --> A
    V --> H
```

O agente utiliza o contexto para decidir, o runtime viabiliza a execução, e as ferramentas retornam observações que alimentam o próximo passo. A pessoa continua responsável pelos objetivos e pelas decisões que exigem aprovação.

## O ciclo básico de execução

O ciclo de um agente de software pode ser descrito em seis momentos:

1. **Receber a tarefa:** identificar objetivo, escopo e informação disponível.
2. **Preparar o contexto:** acessar instruções, arquivos relevantes e critérios de aceite.
3. **Decidir a ação:** escolher uma operação ou uma sequência de operações.
4. **Executar:** chamar uma ferramenta dentro das permissões configuradas.
5. **Observar:** interpretar o resultado da execução e atualizar o estado.
6. **Verificar ou interromper:** concluir com evidências, corrigir problemas ou solicitar apoio.

Esse modelo não implica que todo agente deva planejar longamente antes de agir. Uma edição simples pode exigir pouco contexto e uma validação curta; uma migração de banco ou mudança de contrato pode exigir especificação, isolamento, revisão e aprovação. O harness deve adaptar a profundidade do processo ao risco e à complexidade.

Também é preciso estabelecer condições de parada. Uma falha de teste pode justificar uma nova tentativa, mas tentativas repetidas sem progresso devem levar a uma nova hipótese, um limite de execução ou um pedido de esclarecimento. Autonomia sem limites não é confiabilidade.

## As sete camadas fundamentais

Adotaremos uma arquitetura de referência com sete camadas. É uma divisão proposta para organizar o estudo; não é uma especificação oficial nem exige sete serviços separados.

```mermaid
flowchart TD
    R["Runtime: modelo, agente e execução"]
    C["Contexto: instruções, conhecimento, memória"]
    P["Capacidades: skills, tools, MCP"]
    W["Workflow: requisitos, especificação, planejamento"]
    E["Execução: terminal, sandbox, Git"]
    Q["Controle: regras, permissões, validações"]
    O["Avaliação: métricas e feedback"]
    C --> R
    P --> R
    W --> R
    R <--> E
    Q --> R
    Q --> E
    E --> O
    O -. melhoria .-> W
```

### Runtime Layer — execução do agente

A camada de runtime coordena o ciclo de interação com o modelo e a execução de ferramentas. Também pode fornecer funcionalidades de gerenciamento de contexto, recuperação de estado e aprovação.

A escolha inicial é aproveitar runtimes existentes, como Codex e Claude Code. A compatibilidade de configurações, hooks e permissões deve ser analisada por provedor: não se presume que um recurso de um produto exista com o mesmo comportamento em outro.

### Context Layer — conhecimento acessível

O agente precisa encontrar a informação certa no momento em que ela se torna necessária. Essa camada inclui instruções do projeto, arquitetura, decisões, políticas e documentação.

É importante separar conhecimento durável do estado de uma tarefa. Uma decisão arquitetural deve permanecer acessível depois do encerramento de uma sessão, enquanto um plano de execução pode ser específico de uma mudança.

O objetivo não é carregar todo o repositório em cada interação. É construir caminhos eficientes para localizar o conhecimento relevante.

### Capability Layer — capacidades do agente

As capacidades incluem skills, ferramentas nativas, utilitários de terminal e integrações externas.

Uma skill reúne conhecimento procedural reutilizável. O padrão aberto [Agent Skills](https://agentskills.io/home) descreve uma estrutura centrada em SKILL.md, com recursos auxiliares opcionais. MCP, por sua vez, é um protocolo para conectar aplicações de IA a ferramentas e fontes de contexto externas; sua documentação define o papel dessas integrações ([Model Context Protocol](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)).

Uma skill orienta como executar uma tarefa; uma ferramenta oferece uma operação. Por exemplo, instruções de revisão são diferentes de um comando que executa os testes. Se o runtime já tem uma capacidade adequada, não há necessidade automática de acrescentar outra integração.

### Workflow Layer — organização do trabalho

Esta camada estabelece como o agente passa da solicitação à entrega. Pode utilizar entrevistas de descoberta, especificações, planejamento, implementação e verificação.

No restante do livro estudaremos Grill Me como técnica de refinamento de decisões, Spec-Driven Development (SDD) como abordagem de especificação e Test-Driven Development (TDD) como disciplina de implementação. Essas práticas têm responsabilidades diferentes e não devem se transformar em etapas burocráticas obrigatórias para qualquer alteração.

### Execution Layer — ambiente real

A camada de execução fornece os meios para ler e alterar código, construir a aplicação e executar testes. Inclui terminal, sistema de arquivos, Git, ambientes de dependências e mecanismos de isolamento.

Um ambiente reproduzível reduz a possibilidade de resultados dependerem de configurações ocultas. Sandboxes e worktrees ajudam a controlar escopo e interferência, embora não substituam restrições de acesso a dados e serviços.

### Control Layer — políticas e evidências

O controle reúne regras, permissões, mecanismos de aprovação, validadores e quality gates. Algumas regras orientam o comportamento; outras podem ser impostas por código.

A proibição de alterar segredos, por exemplo, ganha força quando o agente não tem acesso a eles. A exigência de formatação ganha força quando uma ferramenta rejeita código incompatível.

Sempre que possível, condições objetivas devem ser verificadas por ferramentas determinísticas. Isso não significa que um teste aprovado demonstre ausência de todos os defeitos. Significa que ele fornece evidência de que os casos exercitados satisfizeram as condições verificadas.

### Evaluation Layer — aprender com a execução

A camada de avaliação observa o desempenho do conjunto: resultados, tempo, consumo de tokens, intervenções humanas, falhas de ferramentas e violações de políticas.

A medição só tem valor quando associada a objetivos. Um harness que consome menos tokens, mas introduz mais regressões, pode ser pior para o projeto. Devemos comparar estratégias em tarefas equivalentes e considerar o custo total por entrega correta.

## Princípios de projeto

| Princípio | O que significa para o harness |
|---|---|
| Minimalismo | Introduzir componentes quando resolvem problemas identificados. |
| Modularidade | Manter responsabilidades separadas para permitir substituições. |
| Portabilidade | Usar formatos e contratos compartilháveis, reconhecendo limites de cada provedor. |
| Progressive disclosure | Carregar detalhes conforme a necessidade da tarefa. |
| Persistência | Preservar decisões importantes fora do histórico da conversa. |
| Determinismo | Usar verificadores objetivos quando a condição é testável. |
| Segurança | Aplicar permissões mínimas e proteger operações sensíveis. |
| Verificabilidade | Exigir evidências compatíveis com os critérios de aceite. |
| Reprodutibilidade | Registrar dependências e procedimentos de execução. |
| Melhoria contínua | Avaliar o harness em tarefas comparáveis e ajustar com base nos resultados. |

Esses princípios podem entrar em tensão. Mais isolamento pode dificultar a integração com serviços. Mais verificações podem aumentar a duração de tarefas triviais. O projeto precisa reconhecer esses custos e adotar mecanismos proporcionais.

O minimalismo não é ausência de controle: é a escolha consciente do menor conjunto de mecanismos que sustenta as propriedades necessárias.

## A primeira decisão arquitetural

Há três formas de iniciar a construção. A comparação é qualitativa, não um benchmark.

| Critério | Extensão nativa | Harness híbrido | Runtime próprio |
|---|---|---|---|
| Integração | Configuração de um produto | Runtime existente + camada compartilhada | Implementação do ciclo de execução |
| Esforço inicial | Geralmente menor | Intermediário | Geralmente maior |
| Portabilidade | Depende das extensões utilizadas | Alta para o que for padronizado | Depende dos adaptadores implementados |
| Controle | Limitado ao que o runtime expõe | Compartilhado entre projeto e runtime | Maior controle sobre a implementação |
| Manutenção | Concentrada em um fornecedor | Adaptadores e camada de projeto | Responsabilidade pelo runtime e integrações |

A extensão nativa é adequada quando uma equipe usa um único runtime e precisa experimentar rapidamente. O harness híbrido é útil quando se quer reutilizar práticas em diferentes ambientes de execução, sem implementar toda a infraestrutura. Um runtime próprio pode ser justificável para necessidades específicas que os runtimes existentes não atendam, mas exige investir também em segurança, observabilidade, integração e manutenção.

Neste livro seguiremos o harness híbrido como hipótese inicial. O núcleo comum será composto por instruções, procedimentos, especificações e validadores. Integrações específicas de cada provedor funcionarão como adaptadores. A portabilidade será verificada na prática, e não presumida.

## Aplicação prática — diagnóstico inicial

Antes de instalar qualquer skill ou MCP, escolha uma tarefa real de baixo risco no seu projeto e responda estas perguntas:

1. O agente tem acesso aos requisitos e às convenções necessárias?
2. Existe um comando reproduzível para verificar o resultado?
3. É possível identificar quais arquivos e serviços o agente pode acessar?
4. Como recuperar o progresso caso a sessão seja interrompida?
5. O que caracteriza uma entrega satisfatória?

Registre as respostas e identifique a maior lacuna. Comece corrigindo essa lacuna com a solução mais simples. Esse diagnóstico não requer que se escreva código de infraestrutura para agentes.

O exercício é uma proposta metodológica; não foi executado em um repositório real nesta edição.

## Antipadrões

| Antipadrão | Consequência provável | Direção de melhoria |
|---|---|---|
| Colecionar skills e MCPs sem objetivo | Mais ferramentas para escolher, sobreposição e custo de manutenção | Adotar capacidades conforme lacunas concretas. |
| Utilizar um prompt gigante como único mecanismo de controle | Instruções difíceis de manter e pouca verificabilidade | Separar conhecimento, regras, procedimentos e verificadores. |
| Considerar o agente confiável porque ele afirma ter concluído | Conclusões sem evidências | Executar verificações e registrar resultados. |
| Usar múltiplos agentes para toda tarefa | Maior coordenação e risco de conflitos | Delegar apenas responsabilidades que justifiquem a separação. |
| Tratar autorização para ler como autorização para alterar | Efeitos colaterais e acesso excessivo | Aplicar permissões mínimas e aprovações proporcionais. |
| Medir apenas velocidade ou tokens | Incentivo a atalhos e qualidade insuficiente | Avaliar custo por tarefa correta, regressões e intervenção humana. |

## Checklist de consolidação

- [ ] Sei distinguir modelo, agente, runtime e harness.
- [ ] Sei explicar as sete camadas e suas responsabilidades.
- [ ] Entendo a diferença entre regras declarativas e controles executáveis.
- [ ] Reconheço por que a verificação deve produzir evidências.
- [ ] Sei comparar extensão nativa, abordagem híbrida e runtime próprio.
- [ ] Consigo identificar uma lacuna concreta antes de adicionar ferramentas.

## Síntese e próximo passo

O harness não é apenas uma coleção de prompts. É um sistema de engenharia que envolve o agente com meios de compreender, atuar e verificar, dentro de limites conhecidos.

A melhor configuração depende das necessidades do projeto e deve evoluir de forma incremental. Nossa escolha inicial será uma arquitetura híbrida, com runtimes existentes, núcleo compartilhado e controles proporcionais.

O próximo capítulo aprofundará o Agent Runtime: como o agente executa uma tarefa, como o modelo interage com ferramentas, como o contexto e o estado são gerenciados e onde terminam as responsabilidades do runtime.

## Referências

- Lopopolo, Ryan. [Alavancando o Codex em um mundo centrado no agente](https://openai.com/pt-BR/index/harness-engineering/). OpenAI, 11 de fevereiro de 2026. Relato de experiência.
- Agent Skills. [Agent Skills Overview](https://agentskills.io/home). Documentação do formato.
- Model Context Protocol. [What is the Model Context Protocol (MCP)?](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro). Documentação introdutória.

---

**Agent Harness Engineering** · [Início](../index.md) · [Sumário](../table_of_contents.md) · [← Anterior](../table_of_contents.md) · [Próximo →](02_agent_runtime.md)
