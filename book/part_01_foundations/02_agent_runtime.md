# Agent Runtime

**Agent Harness Engineering** · [Início](../index.md) · [Sumário](../table_of_contents.md) · [← Anterior](01_agent_harness.md) · [Próximo →](../part_02_architecture/03_project_structure.md)

---

> **Status editorial:** em revisão — primeira versão do texto.

## Objetivos de aprendizagem

Ao final deste capítulo, o leitor deverá ser capaz de:

- explicar a responsabilidade do runtime e suas relações com modelo, agente e harness;
- descrever o ciclo de execução de um agente, incluindo chamadas de ferramentas, observação e condições de parada;
- distinguir contexto de execução, estado operacional e estado persistente;
- reconhecer os limites de permissões, recuperação e verificação;
- escolher entre uma estratégia nativa, híbrida e própria de acordo com requisitos concretos.

## Introdução

No capítulo anterior, definimos o Agent Harness como o conjunto de mecanismos que permite ao agente trabalhar com contexto, ferramentas e controles. Neste capítulo, aprofundaremos seu mecanismo operacional: o Agent Runtime.

Uma resposta textual produzida por um modelo não é, por si só, uma alteração de software. Entre a intenção expressa na resposta e a execução efetiva de uma ação, existe uma infraestrutura responsável por interpretar a solicitação, verificar se ela é permitida, executar a operação e devolver resultados ao modelo.

Compreender essa infraestrutura é essencial antes de escolher ferramentas ou definir uma estratégia de construção. Há uma diferença entre configurar um produto existente, complementar seu runtime com práticas próprias e implementar o ciclo de execução. O livro adotará a segunda opção como ponto de partida, mas a escolha depende do problema.

## O que é um Agent Runtime?

O Agent Runtime é o mecanismo de software que coordena a execução de um agente. Ele organiza a interação com o modelo, disponibiliza capacidades, processa as solicitações de ferramentas e controla a continuidade ou interrupção da execução.

A divisão entre runtime, agente e harness não é universal. Alguns produtos denominam harness toda a infraestrutura que envolve o modelo; outros expõem apenas o executor ou utilizam a palavra runtime para um serviço mais abrangente. Para preservar a clareza, empregaremos a seguinte convenção:

| Componente | Responsabilidade |
|---|---|
| Modelo de linguagem (LLM) | Interpretar entradas e gerar saídas, incluindo solicitações estruturadas de ferramentas. |
| Agente | Combinar um objetivo, um modelo, instruções e capacidades para conduzir uma tarefa. |
| Runtime | Coordenar a execução, as interações com o modelo, as ferramentas e os pontos de continuidade ou parada. |
| Harness de projeto | Complementar a execução com conhecimento, procedimentos, regras, ambiente, verificações e mecanismos de avaliação próprios do projeto. |
| Ambiente de execução | Fornecer os recursos onde as operações acontecem: sistema de arquivos, processos, serviços e repositórios. |

O runtime pode incluir ou delegar serviços de estado, segurança e observabilidade. Na prática, suas fronteiras dependem da implementação. Portanto, não presumiremos que todos os runtimes exponham todas essas capacidades ou que o controle esteja sempre sob responsabilidade de um único componente.

No artigo [Unrolling the Codex agent loop](https://openai.com/index/unrolling-the-codex-agent-loop/), Michael Bolin descreve como o Codex CLI coordena interações entre o usuário, o modelo e as ferramentas. A documentação [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works) apresenta o trabalho de Claude Code em torno da obtenção de contexto, ação e verificação. São exemplos de implementação, não uma especificação universal de runtimes.

```mermaid
flowchart TD
    U["Usuário e objetivo"] --> R["Agent Runtime"]
    P["Harness de projeto: instruções e critérios"] --> R
    R -->|"Contexto e ferramentas disponíveis"| M["Modelo"]
    M -->|"Resposta ou solicitação de ação"| R
    R -->|"Operação autorizada"| E["Ferramentas e ambiente"]
    E -->|"Resultado observado"| R
    R -->|"Resultado ou pedido de apoio"| U
```

O modelo pode propor uma alteração; o runtime interpreta a saída e viabiliza a execução por uma ferramenta autorizada. A resposta do modelo não equivale a uma operação executada. Da mesma forma, a operação executada não equivale a uma tarefa concluída corretamente.

## Agent Loop: o ciclo de execução

O Agent Loop é o mecanismo recorrente que permite ao agente avançar em uma tarefa com base nas observações produzidas durante sua execução.

A documentação [Running agents](https://developers.openai.com/api/docs/guides/agents/running-agents) descreve um ciclo de execução no OpenAI Agents SDK: o executor prepara a entrada, consulta o modelo e interpreta a saída. Se houver chamadas de ferramentas, elas são processadas e o ciclo continua; se houver uma saída final, a execução retorna seu resultado. Também existem extensões do ciclo, como transferência de responsabilidade para outro agente e pausas por aprovação.

Em um agente de desenvolvimento de software, podemos representar um ciclo conceitual mais completo:

```mermaid
flowchart TD
    S["Receber tarefa"] --> B{"Limites e cancelamento permitem continuar?"}
    B -->|"Sim"| C["Preparar contexto e estado"]
    B -->|"Não"| Z["Interromper e informar estado"]
    C --> M["Consultar modelo"]
    M --> O{"Tipo de saída"}
    O -->|"Solicitação de ferramenta"| P{"Contrato, limites e permissão?"}
    P -->|"Permitida"| T["Executar ferramenta"]
    P -->|"Negada ou inválida"| D["Registrar negativa ou falha"]
    P -->|"Limite atingido"| Z
    P -->|"Aprovação necessária"| H["Pausar e pedir decisão"]
    H -->|"Aprovada e revalidada"| T
    H -->|"Recusada"| D
    T --> F["Registrar resultado ou erro"]
    D --> K{"Bloqueio essencial?"}
    K -->|"Sim"| Z
    K -->|"Não"| F
    F --> B
    O -->|"Saída inválida ou falha"| F
    O -->|"Solicitação de conclusão"| V{"Critérios demonstrados?"}
    V -->|"Sim"| X["Entregar resultado e evidências"]
    V -->|"Não"| B
```

O diagrama é uma arquitetura de referência proposta pelo livro. Antes de cada chamada ao modelo e de operações com efeitos externos, devem ser avaliados os limites disponíveis e a possibilidade de cancelamento. Uma aprovação pendente mantém a execução pausada; quando obtida, o escopo da ação e as condições de execução devem ser confirmados. Uma falha de ferramenta pode justificar correção ou interrupção, conforme seu impacto e a política aplicável. Um runtime existente pode aplicar controles diferentes e devolver uma resposta final sem verificar automaticamente todos os requisitos do projeto. Nesse caso, o harness de projeto precisa complementar seu comportamento com validadores e critérios de aceite.

### Iteração, execução e sessão

Para evitar ambiguidades, distinguiremos três níveis conceituais:

- **Iteração:** uma interação com o modelo e o tratamento da saída correspondente. Pode incluir chamadas de ferramentas.
- **Execução (run):** processamento de uma solicitação ou tarefa até uma condição de término ou interrupção prevista.
- **Sessão:** conjunto de interações ou execuções associadas a um objetivo ou histórico mantido pela aplicação.

A terminologia pode variar entre bibliotecas. Uma única execução pode conter muitas iterações, e uma pausa por aprovação não significa necessariamente que a sessão acabou. O tratamento de retomadas depende do mecanismo de persistência e da política da aplicação.

### Autonomia não é uma sequência fixa

A Anthropic, em [Building effective AI agents](https://www.anthropic.com/research/building-effective-agents), distingue workflows, cujos passos são coordenados por caminhos predefinidos, de agentes que escolhem dinamicamente como executar tarefas utilizando ferramentas e feedback.

Na prática, as duas abordagens podem coexistir. O modelo pode selecionar quais arquivos investigar, enquanto regras determinísticas exigem que os testes do projeto sejam executados antes da conclusão. Essa combinação é importante: a capacidade de decidir não exige que todas as etapas sejam decididas por IA.

Em tarefas de software, um ciclo de execução sem mecanismo de verificação pode produzir respostas convincentes sem comprovar o comportamento da aplicação. Por essa razão, o livro prioriza decisões adaptativas onde elas são úteis e controles determinísticos onde as condições são verificáveis.

## Interação com o modelo

O runtime monta a entrada necessária para uma interação com o modelo. Essa entrada pode incluir a solicitação, instruções do projeto, partes relevantes do código, descrições de ferramentas e resultados de ações anteriores.

Em uma interação baseada em chamadas de ferramentas, o modelo devolve uma solicitação estruturada. A aplicação ou o serviço responsável interpreta essa solicitação, encaminha a ação e devolve a observação resultante. O formato concreto depende do provedor, do SDK e do tipo de ferramenta: não existe a garantia de que dois runtimes aceitem exatamente as mesmas estruturas.

| Elemento | Função |
|---|---|
| Instruções | Orientam comportamento, objetivo e restrições declarativas. |
| Contexto | Oferece informações necessárias à decisão atual. |
| Descrição e contrato de ferramenta | Apresentam operações e parâmetros aceitos. |
| Solicitação de ferramenta | Expressa a ação que o modelo propõe executar. |
| Resultado da ferramenta | Informa o que ocorreu: dados, saída, falha ou negativa. |
| Saída final | Comunica a conclusão, o resultado parcial ou os limites encontrados. |

A documentação [Function calling](https://developers.openai.com/api/docs/guides/function-calling) descreve o caso em que a aplicação recebe a solicitação de uma função, executa a ação e devolve o resultado associado à chamada. Uma resposta pode solicitar mais de uma ferramenta; o runtime deve decidir quais chamadas podem ser processadas em conjunto e quais possuem dependências ou efeitos que exigem ordenação. Ferramentas também podem ser operadas pelo serviço do provedor, portanto nem todas executam localmente.

O runtime pode fazer parte de um sistema local, de um serviço remoto ou de uma combinação entre ambos. A execução do modelo e a execução das ferramentas também podem ocorrer em ambientes distintos. Uma CLI local pode consultar um modelo remoto, enquanto uma ferramenta de teste executa processos no computador ou em um ambiente isolado.

## Ferramentas, permissões e feedback

Uma ferramenta é uma capacidade operacional disponibilizada ao agente. Em desenvolvimento de software, ferramentas podem permitir leitura de arquivos, pesquisa de código, alterações, testes, consulta a serviços ou operações Git.

O processo de seleção da ferramenta é diferente do processo de autorização. A descrição de uma operação informa ao modelo o que ela faz; as permissões devem controlar se ela pode ser executada, com quais parâmetros e quais recursos pode acessar.

```mermaid
sequenceDiagram
    participant M as Modelo
    participant R as Runtime
    participant P as Controle de acesso
    participant T as Ferramenta
    M->>R: Solicita operação e parâmetros
    R->>P: Valida contrato e permissão
    alt Operação autorizada
        P-->>R: Autoriza
        R->>T: Executa operação
        T-->>R: Retorna resultado ou erro
    else Operação negada
        P-->>R: Nega operação
    end
    R-->>M: Entrega observação ou negativa
```

O resultado de uma ferramenta é uma observação do ambiente, não uma instrução automaticamente confiável. Conteúdo de arquivos, páginas web e respostas de serviços pode incluir texto que tente induzir o agente a executar ações não autorizadas. Os controles devem permanecer independentes do conteúdo recuperado. A documentação [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals) orienta a tratar documentos e resultados de ferramentas externos como dados não confiáveis, validar entradas e resultados e definir aprovações antes de efeitos sensíveis.

### Princípios de execução

- Validar argumentos e escopo antes de produzir efeitos.
- Restringir permissões ao mínimo necessário.
- Diferenciar resultados bem-sucedidos, falhas e negativas.
- Definir limites de tempo e critérios para novas tentativas.
- Evitar repetir operações não idempotentes sem verificar o estado resultante.
- Exigir aprovação para ações sensíveis que a política do projeto não autoriza automaticamente.

Idempotência significa que a repetição de uma operação idêntica tem o mesmo efeito pretendido que uma única execução, dentro das condições previstas. Isso não implica a mesma resposta, custo ou ausência de efeitos incidentais. A [RFC 9110, seção 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#name-idempotent-methods), define essa propriedade para métodos HTTP; a idempotência de outras ferramentas precisa ser avaliada de acordo com seus contratos reais. Uma leitura costuma ser mais simples de repetir do que uma criação de registro ou publicação. Mesmo quando uma ferramenta retorna falha ou timeout, o efeito externo pode ter ocorrido. O runtime não deve presumir que toda falha representa ausência de efeitos.

Esses controles serão aprofundados nos capítulos sobre ferramentas e MCP, regras e políticas, segurança e execução.

## Contexto, estado e recuperação

O contexto consumido pelo modelo e o estado de uma aplicação são conceitos relacionados, mas diferentes. O contexto é a informação fornecida ao modelo para a decisão atual; o estado guarda fatos relevantes sobre a tarefa e seu progresso, ainda que parte deles não esteja presente em determinada interação.

| Camada de informação | O que contém |
|---|---|
| Contexto da interação | Instruções, mensagens e informações selecionadas para a chamada ao modelo. |
| Estado operacional | Plano, etapa corrente, resultados de ferramentas, tentativas e aprovações. |
| Estado persistente da execução | Registro durável, quando disponível, de progresso, resultados, decisões e aprovações de uma tarefa, usado para recuperação. |
| Conhecimento persistente | Documentação, decisões arquiteturais, especificações e instruções reutilizáveis entre tarefas. |
| Estado externo | Arquivos, commits, bancos e serviços que podem ter sido modificados. |

A janela de contexto de um modelo é finita. Quando a execução se prolonga, um runtime pode resumir, selecionar ou recuperar informações sob demanda. O artigo sobre o loop do Codex explica sua abordagem de compactação; a documentação do Claude Code descreve compactação automática e observa que detalhes anteriores podem deixar de estar disponíveis. Isso reforça a necessidade de preservar decisões e evidências importantes fora do histórico exclusivamente textual. O estado operacional pode existir apenas em memória ou ser persistido; a persistência é uma decisão da aplicação, não uma propriedade garantida pelo modelo.

A documentação do OpenAI Agents SDK apresenta diferentes estratégias para dar continuidade a conversas, incluindo histórico gerenciado pela aplicação, sessões e identificadores associados ao estado mantido no serviço. A escolha depende da arquitetura: misturar mecanismos de continuação sem necessidade pode duplicar informações ou comprometer a consistência.

### Checkpoints e retomada

Um checkpoint registra informação suficiente para a retomada definida pela aplicação. A extensão de sua cobertura depende da implementação. Um registro de alterações no sistema de arquivos não representa automaticamente uma transação envolvendo todos os serviços externos.

A documentação [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works) permite compreender a diferença entre mecanismos relacionados à recuperação de alterações locais e os efeitos de ações executadas em serviços externos. Ao projetar um harness, precisamos definir quais recursos podem ser restaurados, quais exigem compensação explícita e quais operações devem depender de aprovação.

O relato técnico [Scaling Managed Agents: Decoupling the brain from the hands](https://www.anthropic.com/research/managed-agents), publicado pela Anthropic, descreve um serviço em que sessão, loop e ambiente de execução são separados por interfaces. Isso ilustra uma arquitetura de runtime gerenciado na qual o histórico persistido permite recuperar o progresso sem confundir a sessão com um ambiente de execução específico. É uma escolha daquela implementação, não uma propriedade de todos os runtimes.

O estado persistente deve ajudar o agente a reconhecer o que já foi realizado, não ser usado como autorização para repetir ações. Antes de retomar uma mudança sensível, confira o estado realmente observado no ambiente.

## Condições de parada e evidências

O runtime precisa saber quando retornar o controle ao usuário. Um agente sem limites pode repetir ações sem progresso, acumular custos ou produzir efeitos indesejados.

| Situação | Comportamento esperado do harness |
|---|---|
| Critérios de aceite demonstrados | Registrar evidências e concluir. |
| Necessidade de decisão humana | Pausar e apresentar a decisão pendente. |
| Permissão indispensável negada | Informar o bloqueio e preservar o progresso. |
| Limite de iterações, tempo ou orçamento atingido | Interromper de forma controlada e registrar o estado. |
| Erros repetidos sem progresso | Alterar a estratégia ou interromper com diagnóstico. |
| Tarefa cancelada | Encerrar de forma segura, sem prometer reversão de efeitos já produzidos. |

Uma saída final do modelo pode finalizar uma execução do runtime. Entretanto, isso não comprova que o trabalho atende aos critérios do projeto. Uma tarefa de software precisa de evidências compatíveis com o risco de mudança, como resultados de testes, análise de diferenças e validação dos critérios de aceite.

A Anthropic recomenda a consideração de condições de parada, como limites de iterações, e pontos de retorno ao usuário em tarefas autônomas. Nossa abordagem estende esse princípio com limites de execução e qualidade definidos de acordo com a tarefa.

## Estratégias de implementação

O próximo passo é decidir o quanto do agente e do runtime deve ser construído ou mantido pelo nosso projeto. Esta classificação é uma proposta do livro para orientar decisões; não é um padrão oficial de mercado nem um ranking baseado em testes comparativos.

### Estratégia nativa — Provider-Native

Utilizar um agente existente e seus mecanismos de configuração, ferramentas, execução e segurança. É possível adicionar instruções e algumas skills específicas do projeto, sem estabelecer uma camada independente de engenharia reutilizável entre diferentes runtimes.

É uma escolha adequada para trabalho individual, prototipação, equipes padronizadas em um único produto e tarefas cujos requisitos já são atendidos pelo runtime disponível. O principal benefício é reduzir o esforço de implantação e manutenção. A dependência das opções oferecidas pelo produto é seu limite mais importante.

A estratégia nativa pode utilizar um agente de programação instalado localmente ou um serviço integralmente gerenciado, em que o fornecedor opera o ciclo, a infraestrutura e os mecanismos de execução disponibilizados. Mesmo nessa segunda situação, a organização continua responsável pelas permissões autorizadas, pela adequação do tratamento de dados e pelo uso dos resultados.

### Estratégia híbrida — Hybrid Harness

Utilizar runtimes existentes, mas manter no projeto um núcleo de conhecimento, regras, skills, especificações, critérios de aceite e ferramentas determinísticas compartilháveis.

A camada de projeto é responsável por orientar o trabalho e verificar seus resultados. Adaptações específicas de cada runtime conectam esse núcleo aos formatos de configuração, localização de skills, permissões, descoberta de ferramentas e eventos que o produto oferece.

É adequada quando a equipe trabalha com mais de um agente, precisa preservar uma metodologia reutilizável ou possui requisitos próprios de qualidade e governança que os mecanismos nativos não cobrem integralmente. Também pode ser adequada para um único runtime quando o objetivo é estruturar controles próprios independentes das funcionalidades do produto.

Uma possibilidade concreta é aproveitar a capacidade de integração de um runtime existente em aplicações e automações próprias. O artigo [Codex as a platform: build on the open agent harness](https://developers.openai.com/blog/codex-as-a-platform) descreve alternativas de integração por CLI, SDK e app-server, com diferentes níveis de controle da interação. Não é necessário desenvolver um runtime completo para construir uma experiência própria sobre esses componentes.

O benefício esperado é reutilizar capacidades maduras de execução sem renunciar à engenharia específica do projeto. O custo é manter a compatibilidade real entre os adaptadores e testar se as políticas que pretendemos impor são efetivamente aplicadas.

### Estratégia própria — Custom Agent Runtime

Construir a aplicação agente e implementar ou compor seu ciclo operacional, seus contratos de ferramentas, gerenciamento de estado, mecanismos de autorização, condições de parada e observabilidade. Bibliotecas existentes podem ser aproveitadas; um runtime próprio não exige reimplementar cada componente de baixo nível.

Essa opção se justifica quando o agente é parte central de um produto, quando a aplicação requer integração ou experiência de usuário específica, quando os runtimes disponíveis não oferecem os controles necessários ou quando precisamos controlar como modelos e ferramentas são selecionados e executados.

A equipe assume a responsabilidade pelo comportamento e manutenção do sistema, incluindo testes, recuperação de falhas, segurança, compatibilidade com provedores e observabilidade. O maior controle é potencial, não uma garantia: depende do que foi implementado e validado.

Implementar nosso próprio agente não significa treinar nosso próprio modelo. Podemos controlar integralmente o código do agente enquanto utilizamos um LLM externo por API ou um modelo de pesos abertos em infraestrutura própria. Se o requisito for eliminar dependências externas, será necessário avaliar separadamente os modelos, bibliotecas, licenças, hardware e serviços utilizados. Um modelo executado localmente não se torna automaticamente uma propriedade intelectual da equipe.

```mermaid
flowchart TB
    subgraph N["Nativa"]
        direction TB
        N1["Configuração do produto"] --> N2["Runtime existente"]
        N2 --> N3["Modelo suportado"]
    end
    subgraph H["Híbrida"]
        direction TB
        H1["Harness compartilhado do projeto"] --> H2["Adaptadores"]
        H2 --> H3["Runtimes existentes"]
        H3 --> H4["Modelos suportados"]
    end
    subgraph P["Própria"]
        direction TB
        P1["Aplicação e harness próprios"] --> P2["Runtime controlado pela equipe"]
        P2 --> P3["Modelo local ou externo"]
    end
```

O diagrama destaca onde a responsabilidade de integração se concentra. Todas as estratégias continuam sujeitas a limitações dos componentes e serviços utilizados.

### Comparação qualitativa

| Característica | Nativa | Híbrida | Própria |
|---|---|---|---|
| Esforço inicial | Geralmente menor | Intermediário | Geralmente maior |
| Customização | Limitada às capacidades do produto | Núcleo próprio e extensões específicas | Conforme a implementação |
| Controle do ciclo | Principalmente do runtime existente | Dividido entre runtime e camada de projeto | Implementado ou composto pela equipe |
| Interoperabilidade | Dependente do produto | Potencialmente elevada para capacidades comuns | Depende dos contratos e integrações construídos |
| Manutenção | Configuração e dependência do produto | Núcleo, adaptadores e compatibilidade | Aplicação, runtime, integrações e operação |
| Governança | Controles disponibilizados pelo produto | Controles do produto e verificadores do projeto | Controles definidos e mantidos pela equipe |

Essas são tendências de implementação, não resultados de benchmark. Uma aplicação própria com escopo estreito pode exigir menos esforço do que uma integração híbrida complexa. Por outro lado, integrar muitos runtimes pode custar mais do que o benefício da portabilidade pretendida.

### Como escolher

| Situação | Estratégia inicial a considerar |
|---|---|
| Desenvolvimento individual e tarefas atendidas pelo agente atual | Nativa |
| Metodologia de desenvolvimento reutilizável em múltiplos projetos | Híbrida |
| Necessidade de regras de engenharia e validações independentes do modelo | Híbrida |
| Produto cujo comportamento agente deve ser integrado à experiência de negócio | Própria, se runtimes existentes não atenderem |
| Requisitos específicos de tool routing, estado ou controles não oferecidos por runtimes adotados | Própria, após avaliar alternativas |
| Execução em ambiente com restrições de dados | Qualquer uma que atenda à política; avaliar implantação e acesso real, não apenas o rótulo arquitetural |

Não há uma progressão obrigatória entre as três estratégias. A escolha deve minimizar complexidade sem sacrificar requisitos. Um produto nativo pode ser suficiente por muito tempo. Uma organização pode utilizar runtimes próprios para aplicações especializadas, mantendo um harness híbrido para o desenvolvimento de software.

## Nossa estratégia: Harness híbrido

O livro adota a abordagem híbrida como hipótese inicial. O núcleo comum será composto por arquivos Markdown de instrução, skills reutilizáveis quando compatíveis, especificações de trabalho e comandos determinísticos de verificação.

### Exemplos de ferramentas por nível de abstração

A seleção abaixo ilustra diferenças de responsabilidade, sem indicar superioridade entre produtos ou prometer compatibilidade com nosso harness.

| Produto ou framework | Foco | Aplicação no contexto deste livro |
|---|---|---|
| [Codex](https://openai.com/index/unrolling-the-codex-agent-loop/) | Agente de desenvolvimento e infraestrutura de execução | Runtime existente para um harness nativo ou híbrido. |
| [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) | Agente de desenvolvimento com ferramentas próprias | Runtime existente para um harness nativo ou híbrido. |
| [OpenCode](https://opencode.ai/docs/providers/) | Agente de desenvolvimento com opções de provedores de modelos | Alternativa de runtime; múltiplos modelos não implicam portabilidade integral de configurações. |
| [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents/running-agents) | Biblioteca para compor e executar agentes | Componente de uma aplicação própria, sem desenvolver todo o loop do zero. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Orquestração e execução de workflows com estado | Componente para implementar controle de fluxo explícito em aplicações agentes. |
| [AgentScope](https://doc.agentscope.io/tutorial/quickstart_agent.html) | Framework de construção de agentes com ferramentas e memória | Componente para compor agentes especializados e suas capacidades. |

Esses produtos e frameworks não ocupam todos o mesmo nível de abstração. Por isso, comparar um agente de programação pronto com uma biblioteca de orquestração como se fossem substitutos diretos pode levar a decisões equivocadas.

### Definição da fronteira compartilhada

Para preservar a portabilidade, o harness deve distinguir:

- **Contratos compartilhados:** objetivos, critérios de aceite, regras de engenharia e comandos reproduzíveis.
- **Capacidades específicas:** formatos, configurações, ferramentas, mecanismos de aprovação e recursos disponibilizados por cada runtime.
- **Adaptadores:** elementos que conectam a camada comum ao runtime escolhido, com limitações documentadas.
- **Evidências de compatibilidade:** resultados de tarefas comparáveis, verificações de regras e registros sobre recursos não suportados.

Não assumiremos que uma skill, um formato de permissão ou um mecanismo de hook seja universalmente compatível. Mesmo quando dois runtimes conseguem ler instruções semelhantes, podem interpretar, priorizar, executar ou registrar ações de modo diferente.

A primeira implementação deve evitar criar adaptadores para todos os provedores possíveis. Começaremos pelos runtimes que efetivamente utilizarmos e adicionaremos compatibilidade quando houver necessidade.

## Aplicação prática — diagnóstico do runtime

Antes de adotar um novo agente ou construir um executor próprio, escolha uma tarefa de desenvolvimento de baixo risco e identifique:

1. Como o agente recebe as instruções relevantes?
2. Quais ferramentas consegue solicitar e quais parâmetros são permitidos?
3. Quem controla as permissões, a execução e os efeitos externos?
4. Como os resultados de ferramentas entram novamente no ciclo?
5. Que condições interrompem a execução e como recuperar o progresso?
6. O que demonstra de forma independente que a tarefa foi concluída?
7. Quais elementos poderiam ser reutilizados em outro runtime?

A partir das respostas, identifique os requisitos não atendidos. Se o produto atual já resolve a necessidade, mantenha a estratégia nativa. Se faltam padrões e verificadores independentes, avalie a abordagem híbrida. Só considere implementar o runtime quando a lacuna estiver de fato no ciclo operacional.

O exercício é uma proposta metodológica; não representa um experimento executado nem uma avaliação de desempenho dos produtos citados.

## Antipadrões

| Antipadrão | Alternativa recomendada |
|---|---|
| Confundir a capacidade do modelo com a do sistema agente | Identificar separadamente modelo, runtime, ferramentas e ambiente. |
| Implementar um runtime porque parece mais flexível | Documentar primeiro os requisitos que os runtimes existentes não atendem. |
| Considerar toda resposta final uma entrega correta | Verificar os critérios de aceite com evidências independentes. |
| Repetir toda operação que retorna erro | Identificar efeitos possíveis e definir critérios seguros de repetição. |
| Confiar apenas em mensagens anteriores para retomar uma tarefa | Persistir decisões e conferir o estado real do ambiente. |
| Assumir compatibilidade automática entre runtimes | Testar adaptadores e explicitar as restrições de cada implementação. |

## Checklist de consolidação

- [ ] Diferencio modelo, agente, runtime, ambiente e harness de projeto.
- [ ] Sei explicar as etapas do Agent Loop e as responsabilidades de execução.
- [ ] Entendo a diferença entre solicitação de ferramenta, autorização, resultado e verificação.
- [ ] Sei distinguir contexto, estado operacional, conhecimento persistente e estado externo.
- [ ] Reconheço as condições de parada, retomada e limites de recuperação.
- [ ] Consigo justificar a escolha entre uma estratégia nativa, híbrida ou própria.
- [ ] Entendo por que possuir um runtime não significa possuir um LLM.

## Síntese e próximo passo

O runtime coordena a execução e transforma solicitações de ferramentas em ações observáveis. O harness de projeto complementa essa operação com conhecimento, políticas, procedimentos e verificações. O resultado confiável nasce da interação entre essas responsabilidades, não da capacidade do modelo isoladamente.

Neste livro, manteremos o foco no Harness híbrido: aproveitaremos runtimes existentes e organizaremos uma camada comum de engenharia de software. O capítulo seguinte tratará da estrutura de repositório necessária para separar essas responsabilidades, evitando duplicações e mantendo a portabilidade.

## Referências

- Bolin, Michael. [Unrolling the Codex agent loop](https://openai.com/index/unrolling-the-codex-agent-loop/). OpenAI, 23 de janeiro de 2026. Relato técnico de implementação.
- Anthropic. [Building effective AI agents](https://www.anthropic.com/research/building-effective-agents). 19 de dezembro de 2024. Orientação de engenharia sobre agentes e workflows; detalhes de ferramentas podem mudar.
- Anthropic. [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works). Documentação do produto.
- OpenAI. [Running agents](https://developers.openai.com/api/docs/guides/agents/running-agents). Documentação do OpenAI Agents SDK.
- OpenAI. [Function calling](https://developers.openai.com/api/docs/guides/function-calling). Documentação de chamadas de ferramentas.
- Bonamy, Nicolas; Choi, Derrick. [Codex as a platform: build on the open agent harness](https://developers.openai.com/blog/codex-as-a-platform). OpenAI Developers, 19 de agosto de 2026. Integração do harness a aplicações e workflows.
- Anthropic. [Scaling Managed Agents: Decoupling the brain from the hands](https://www.anthropic.com/research/managed-agents). 8 de abril de 2026. Arquitetura de sessões, harness e ambientes de execução gerenciados.
- OpenCode. [Providers](https://opencode.ai/docs/providers/). Documentação de seleção de provedores.
- LangChain. [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview). Documentação de orquestração e runtime.
- AgentScope. [Create ReAct Agent](https://doc.agentscope.io/tutorial/quickstart_agent.html). Documentação do framework.
- OpenAI. [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals). Documentação de controles e aprovações.
- IETF. [RFC 9110: HTTP Semantics, seção 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#name-idempotent-methods). Junho de 2022. Definição de idempotência de métodos HTTP.

---

**Agent Harness Engineering** · [Início](../index.md) · [Sumário](../table_of_contents.md) · [← Anterior](01_agent_harness.md) · [Próximo →](../part_02_architecture/03_project_structure.md)
