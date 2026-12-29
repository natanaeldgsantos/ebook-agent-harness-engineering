# Estrutura do projeto

**Agent Harness Engineering** · [Início](../index.md) · [Sumário](../table_of_contents.md) · [← Anterior](../part_01_foundations/02_agent_runtime.md) · [Próximo →](04_context_engineering.md)

---

> **Status editorial:** em revisão — primeira versão do texto.

## Objetivos de aprendizagem

Ao final deste capítulo, o leitor deverá ser capaz de:

- separar o código do produto, o harness do projeto e os recursos específicos de cada runtime;
- identificar a estrutura mínima necessária para iniciar um projeto orientado a agentes;
- organizar informações e procedimentos reutilizáveis sem introduzir duplicações;
- distinguir convenções próprias do projeto de padrões de descoberta de ferramentas;
- estabelecer critérios para versionamento, verificações e evolução incremental do harness.

## Introdução

No capítulo anterior, distinguimos a utilização de um agente existente, a criação de um runtime próprio e a estratégia híbrida. Escolhemos esta última como ponto de partida: utilizar runtimes disponíveis e preservar no repositório o conhecimento, os procedimentos e os mecanismos de qualidade que pertencem ao projeto.

Agora surge uma questão prática: onde esses elementos devem existir? Se cada agente precisar receber uma explicação completa sobre o projeto em cada tarefa, a equipe passará boa parte do tempo reconstruindo o mesmo contexto. Se cada integração mantiver suas próprias cópias das regras, a troca de runtime poderá alterar o comportamento esperado do desenvolvimento. E se a arquitetura do harness for excessivamente complexa, o próprio ambiente de automação se tornará mais um sistema que precisa ser mantido.

A estrutura do repositório deve facilitar a localização da informação necessária, tornar as responsabilidades explícitas e permitir que mecanismos independentes verificáveis sejam reaproveitados. Isso é mais importante do que escolher um grande número de arquivos ou adotar nomes de diretórios populares.

Neste capítulo, desenvolveremos uma arquitetura de referência. Os nomes e a distribuição das responsabilidades são uma proposta do livro, não um padrão oficial para todos os agentes de IA. As convenções exigidas por ferramentas serão identificadas separadamente.

## Três fronteiras fundamentais

Um projeto orientado a agentes não precisa colocar tudo dentro de uma aplicação agente. Na abordagem híbrida, podemos distinguir três fronteiras.

| Fronteira | Responsabilidade | Exemplos de elementos |
|---|---|---|
| Produto | Implementar funcionalidades e comportamentos do software | Código-fonte, testes, contratos de interface e configuração da aplicação |
| Núcleo do harness | Orientar, registrar e verificar o trabalho sobre o produto | Instruções, conhecimento, especificações, skills e verificadores reutilizáveis |
| Integração com runtime | Tornar os elementos relevantes acessíveis ao agente escolhido | Arquivos de descoberta, adaptadores, configurações de ferramentas e permissões suportadas |

Essas fronteiras são lógicas, não necessariamente três pacotes executáveis. Um arquivo Markdown pode fazer parte do harness sem ser importado por código. Uma configuração específica de um provedor pode ser somente uma referência a um documento do núcleo. Os testes são parte do produto e, ao serem executados como critérios de aceite, também fornecem evidências ao harness.

```mermaid
flowchart TD
    H["Pessoas: objetivos e decisões"] --> N["Núcleo compartilhado do projeto"]
    N --> A["Integrações: descoberta, adaptadores e comandos"]
    A --> R["Runtime existente"]
    R --> P["Produto: código, testes e ambiente"]
    P --> V["Verificadores determinísticos"]
    V --> R
    V --> H
```

O runtime continua responsável pelo mecanismo operacional que estudamos no capítulo 02; o diagrama mostra as relações de uso e feedback, não uma ordem obrigatória de carregamento. O núcleo não deve depender de uma sessão específica com determinado modelo para guardar as decisões relevantes. Os controles obrigatórios precisam existir no ambiente de execução ou em verificadores, e não somente nas instruções que o modelo recebe.

A fronteira de integração também existe nos outros modelos arquiteturais. Na estratégia nativa, muitas atribuições são assumidas pelo produto agente, e a configuração pode ser suficiente. Na estratégia própria, o núcleo permanece útil, mas o projeto passa a possuir componentes executáveis para o ciclo, estado e autorização do agente. Na estratégia híbrida, buscamos manter esse núcleo independente sem construir antecipadamente um runtime paralelo.

## Princípios de organização

### O repositório deve ser legível para pessoas e agentes

A estrutura deve permitir que uma pessoa recém-chegada compreenda o projeto, e que um agente localize as regras aplicáveis sem precisar ler todos os arquivos existentes. Isso exige nomes claros, responsabilidades previsíveis e pontos de entrada pequenos.

No relato técnico [Alavancando o Codex em um mundo centrado no agente](https://openai.com/pt-BR/index/harness-engineering/), Ryan Lopopolo descreve a decisão de tratar o conhecimento do repositório como referência de trabalho e utilizar um arquivo de instruções como mapa para documentação mais aprofundada. É uma experiência concreta, não uma comprovação de que exista um tamanho ideal de instruções para qualquer projeto.

A consequência, para a nossa proposta, é que a estrutura deve direcionar o agente ao conteúdo relevante em vez de tentar incorporá-lo integralmente em um único prompt. O conhecimento pode estar no código, nos testes, em documentos de arquitetura, em contratos ou em sistemas externos autorizados. Não precisamos converter tudo em Markdown, mas precisamos informar onde está a referência válida.

### Uma fonte canônica por responsabilidade

Fonte canônica é o artefato reconhecido como referência autorizada para determinado assunto. Isso não significa que toda a informação do projeto deva estar em um único arquivo.

Uma regra de negócio pode estar expressa em uma especificação; o comportamento executável pode estar nas implementações e testes; a decisão sobre uma escolha arquitetural pode estar em um ADR (Architecture Decision Record). É necessário decidir o que cada artefato representa e como tratar divergências. Um teste consistente com uma implementação atual não demonstra, sozinho, que ela corresponde ao requisito desejado.

Quando dois runtimes precisam utilizar a mesma orientação, preferimos compartilhar a fonte em vez de manter duas versões independentes. Se um formato específico exigir uma cópia ou transformação, podemos derivá-la de forma reproduzível e verificar sua equivalência. Uma transformação não garante interpretação idêntica pelo agente.

### Complexidade proporcional à necessidade

A quantidade de diretórios não é uma medida de maturidade. Um projeto pequeno pode operar com poucas instruções, documentação essencial e testes confiáveis. Uma equipe com vários serviços, runtimes ou requisitos de governança pode precisar de mecanismos adicionais.

Começar com o menor conjunto que permita compreender, executar e verificar uma tarefa real reduz o custo de manutenção. A estrutura deve crescer em resposta a problemas observáveis: regras que se repetem, tarefas recorrentes, divergências entre integrações ou dificuldades para reproduzir uma entrega.

## Estrutura mínima de um projeto

O seguinte layout ilustrativo representa um repositório que utiliza um runtime existente, sem criar uma aplicação agente própria. Os nomes de arquivos do produto dependem da tecnologia escolhida.

```text
project/
├── README.md
├── AGENTS.md
├── .gitignore
├── src/
├── tests/
├── docs/
│   └── architecture.md
└── scripts/
    └── verify.py
```

| Elemento | Responsabilidade |
|---|---|
| `README.md` | Apresentar o produto e como prepará-lo, executá-lo e contribuir |
| `AGENTS.md` | Mapear instruções essenciais, comandos e referências para agentes compatíveis |
| `src/` | Código e componentes do produto |
| `tests/` | Verificações do comportamento do software |
| `docs/architecture.md` | Descrever decisões estruturais e fronteiras do sistema |
| `scripts/verify.py` | Ponto de entrada determinístico de verificações, quando útil |
| `.gitignore` | Definir arquivos intencionalmente não rastreados pelo Git |

A linguagem Python no nome do verificador é uma escolha ilustrativa. Se os comandos nativos da tecnologia forem suficientes, não é preciso criar um script intermediário nem instalar uma linguagem adicional. O importante é que a instrução indique um comando executável e que o seu resultado possa ser inspecionado.

Não há necessidade de criar diretórios de agentes, prompts, memória, orquestração ou MCP quando não existe uso concreto. Uma única integração inicial é suficiente. A adição de um segundo runtime torna explícita a necessidade de separar o que pode ser compartilhado do que precisa de adaptação.

## Estrutura híbrida evolutiva

Quando o projeto começa a acumular decisões, procedimentos e atividades concorrentes, a estrutura mínima pode evoluir. A árvore a seguir ilustra uma opção coerente com a estratégia do livro.

```text
project/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── .gitignore
├── .env.example
├── src/
├── tests/
├── docs/
│   ├── architecture.md
│   ├── adr/
│   └── domain/
├── specs/
│   └── feature_001.md
├── harness/
│   ├── rules/
│   │   └── engineering.md
│   ├── skills/
│   │   └── verify-change/
│   │       └── SKILL.md
│   ├── playbooks/
│   │   └── develop_feature.md
│   └── adapters/
│       ├── codex/
│       └── claude_code/
├── scripts/
│   ├── verify.py
│   └── sync_adapters.py
├── .agents/
│   └── skills/
├── .claude/
│   └── skills/
├── .github/
│   └── workflows/
│       └── validate.yml
└── .harness_state/
```

As pastas `harness/` e `specs/` são convenções propostas; não são mecanismos de carregamento automático. Os diretórios de integração representam a materialização específica para cada runtime, que somente deve existir quando efetivamente configurada. O arquivo `CLAUDE.md` é opcional e depende da estratégia de descoberta adotada. O script de sincronização é uma opção quando temos cópias geradas para ferramentas; caso não haja duplicação, não é necessário. O diretório `.harness_state/` é um exemplo de área local não versionada, não um caminho reconhecido automaticamente por runtimes.

A árvore reúne artefatos de naturezas distintas. Por exemplo, uma skill descreve um procedimento reutilizável; uma especificação descreve o resultado esperado de uma mudança; um playbook coordena diversas atividades. Não devemos converter toda especificação em skill nem colocar a descrição permanente do domínio dentro do plano de uma tarefa.

| Área | Conteúdo | Quando introduzir |
|---|---|---|
| `docs/` | Conhecimento durável sobre domínio, arquitetura e decisões | Quando as informações não estiverem suficientemente explícitas no código |
| `specs/` | Objetivo, requisitos, limites e critérios de aceite de mudanças | Quando uma tarefa exigir alinhamento antes da implementação |
| `harness/rules/` | Convenções e políticas compartilhadas | Quando orientações repetidas ou abrangentes precisarem de referência própria |
| `harness/skills/` | Procedimentos empacotados e reutilizáveis | Quando um procedimento recorrente puder ser descrito e verificado |
| `harness/playbooks/` | Sequência de atividades, responsabilidades e condições de avanço | Quando uma tarefa exigir coordenação de etapas ou papéis |
| `harness/adapters/` | Transformações e acordos específicos por runtime | Quando houver diferenças reais de descoberta, formato ou integração |
| `scripts/` e CI | Comandos reproduzíveis e verificações | Desde que sejam necessários para aceitar a mudança |
| `.harness_state/` | Estado e artefatos temporários de uma execução | Quando existir necessidade de retomada ou registro local, conforme política |

Se o projeto não utiliza uma dessas capacidades, omitir a pasta é preferível a criar um conjunto de diretórios vazios. Não é necessário escolher toda a arquitetura antes de implementar a primeira funcionalidade.

## Instruções, regras e descoberta

### O papel do AGENTS.md

A convenção [AGENTS.md](https://agents.md/) oferece um ponto de entrada conhecido para instruções direcionadas a agentes de programação. No nosso layout, ele deve indicar:

- objetivo do projeto e fronteiras relevantes;
- como preparar e verificar o ambiente;
- onde consultar arquitetura, requisitos e regras detalhadas;
- convenções essenciais e arquivos que não devem ser alterados sem autorização;
- critérios para evidenciar que uma tarefa está concluída.

O README possui uma função complementar: apresentar o produto e as instruções essenciais para qualquer colaborador. Não é preciso duplicar integralmente seu conteúdo no AGENTS.md.

A descoberta não é uma operação universal do formato. Conforme a documentação [Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md), Codex constrói a cadeia de instruções considerando a configuração global e os diretórios entre a raiz do projeto e o diretório de trabalho. Existem arquivos de override e limites configuráveis de conteúdo. Instruções de um diretório filho não devem ser presumidas carregadas se o agente foi iniciado em outro escopo.

Em um monorepo, regras próximas de cada serviço podem ser úteis quando existem diferenças reais. Entretanto, a composição e a precedência precisam ser confirmadas para o runtime adotado. Não se deve depender de um arquivo local para impor restrições de segurança que precisam ser aplicadas independentemente do comportamento do modelo.

### Integração com outros runtimes

O Claude Code documenta o carregamento de `CLAUDE.md`, regras específicas e, nas versões/configurações que suportam essa função, `AGENTS.md`. A documentação [How Claude remembers your project](https://code.claude.com/docs/en/memory) descreve que a leitura direta de AGENTS.md pode depender da ausência de CLAUDE.md em escopos relevantes e de configuração do runtime. Versões anteriores ou configurações incompatíveis podem não lê-lo diretamente.

Quando necessário, uma abordagem documentada pelo produto é adicionar a importação de AGENTS.md em CLAUDE.md, em vez de copiar o conteúdo. Na raiz, o arquivo pode conter:

```markdown
@AGENTS.md
```

Regras específicas de Claude Code podem ficar no próprio arquivo ou nos recursos suportados pelo runtime. Essa referência não é uma instrução de importação universal para outros provedores. É preciso confirmar se o arquivo é descoberto, se a importação funciona na versão instalada e se não há instruções conflitantes. Quando ambos os runtimes leem a fonte comum diretamente, um adaptador adicional pode não ser necessário.

O uso de importação documentada também evita depender de links simbólicos em projetos que precisam funcionar em diferentes sistemas operacionais. A escolha final depende da compatibilidade verificada no ambiente.

### Skills e convenções de nomes

A especificação aberta [Agent Skills](https://agentskills.io/specification) define uma skill como um diretório com o arquivo SKILL.md, metadados e instruções. Recursos adicionais podem ser incorporados conforme o procedimento exigir. Entretanto, a especificação do pacote não implica que todos os runtimes busquem skills nos mesmos caminhos ou suportem todas as funcionalidades de forma equivalente.

Na documentação consultada, [Build skills](https://developers.openai.com/codex/skills) descreve a descoberta de skills do repositório por Codex em `.agents/skills/`; já [Extend Claude with skills](https://code.claude.com/docs/en/skills) documenta `.claude/skills/` no escopo do projeto. Ambos também possuem outros escopos de descoberta. Esses caminhos são convenções de implementação, não nomes que inventamos para o nosso núcleo compartilhado.

| Artefato | Convenção |
|---|---|
| Arquivos próprios de documentação e scripts | Preferir snake_case, conforme o padrão deste livro |
| `README.md`, `AGENTS.md`, `CLAUDE.md`, `SKILL.md` | Respeitar a grafia esperada pela ferramenta ou formato |
| Nome do diretório de uma Agent Skill | Respeitar a especificação: minúsculas, números e hífens, igual ao campo name; sem sublinhados |
| Diretórios específicos de runtime | Usar o caminho exigido pela implementação e verificar sua descoberta |

Neste exemplo, `verify-change` é o nome de uma skill ilustrativa, não uma ferramenta instalada ou avaliada. O hífen no nome é intencional: a convenção geral snake_case não deve invalidar um formato interoperável. O capítulo sobre Skill Engineering aprofundará como elaborar e validar esse pacote.

## Adaptadores e fonte única de verdade

O problema fundamental dos adaptadores é representar uma capacidade compartilhada no formato que um runtime consegue consumir. Nem toda diferença merece uma implementação própria. Uma importação, configuração suportada ou comando explícito pode ser suficiente.

```mermaid
flowchart TD
    S["Fonte canônica: regra, skill ou procedimento"] --> D{"Runtime descobre a fonte diretamente?"}
    D -->|Sim| A["Usar caminho suportado"]
    D -->|Não| B["Importar ou gerar projeção"]
    A --> V["Verificar descoberta e comportamento"]
    B --> V
    V --> R{"Capacidade necessária foi confirmada?"}
    R -->|Sim| C["Registrar integração válida"]
    R -->|Não| F["Corrigir integração ou documentar limitação"]
```

O fluxo é uma decisão de engenharia, não uma especificação de como os runtimes internamente carregam arquivos. São possíveis três estratégias:

- **Leitura direta:** manter a fonte compartilhada em um local que os runtimes escolhidos consigam descobrir; evitar transformações.
- **Referência ou importação:** manter a informação em um único ponto e usar mecanismos documentados para referenciá-la.
- **Projeção gerada:** transformar ou copiar os artefatos para os caminhos específicos, quando as ferramentas não puderem consumir a mesma fonte diretamente. A geração deve ser reproduzível, preservar os recursos associados e detectar arquivos desatualizados.

Por exemplo, se uma equipe mantém a skill canônica em `harness/skills/verify-change/`, precisa definir como ela ficará disponível no diretório efetivamente descoberto por cada runtime. Não basta adicionar o caminho à documentação e presumir que as ferramentas irão carregá-lo. Uma projeção inclui não apenas SKILL.md, mas os arquivos relativos utilizados pelo procedimento; deve respeitar o formato esperado e não armazenar credenciais.

O teste de equivalência de arquivos não demonstra equivalência de comportamento. Dois agentes podem tomar decisões diferentes mesmo consumindo instruções iguais. É preciso avaliar, em tarefas representativas, se a capacidade foi descoberta e se o comportamento exigido ocorreu. Para regras com efeito sobre segurança, a verificação deve existir independentemente de o agente ter seguido a instrução.

## Artefatos de trabalho, estado e versionamento

A estrutura do projeto também precisa distinguir informações que evoluem com o código das informações que pertencem a uma única execução. Confundir essas categorias compromete a rastreabilidade e pode expor dados.

| Categoria | Exemplos | Tratamento recomendado |
|---|---|---|
| Conhecimento compartilhado | Documentação, ADRs, regras e skills | Versionar e revisar com o código quando apropriado |
| Artefatos de tarefa | Especificação, plano, decisões, critérios e resultado | Versionar o que for necessário à rastreabilidade, conforme política |
| Configuração declarativa | Versões, modelos de configuração sem credenciais | Versionar apenas conteúdo seguro para os leitores do repositório |
| Derivados reproduzíveis | Projeções geradas, builds, caches | Definir se precisam ser distribuídos ou regenerados; não editar manualmente as projeções |
| Estado operacional | Logs, checkpoints, histórico temporário | Manter em área própria, com retenção e acesso definidos; persistir quando houver requisito |
| Segredos e dados sensíveis | Tokens, chaves, variáveis privadas, conteúdo de clientes | Não versionar; usar mecanismo de gestão de segredos e permissões apropriado |

O objetivo de registrar especificações e decisões não é guardar indiscriminadamente todas as mensagens trocadas com o modelo. Um registro útil contém as informações necessárias para explicar e retomar a mudança, sem expor conteúdo sensível ou depender de uma conversa externa.

A documentação [gitignore](https://git-scm.com/docs/gitignore) esclarece que os padrões do arquivo afetam itens não rastreados; não removem itens que o Git já acompanha. Por isso, excluir `.env` ou a pasta de estado do versionamento não é um mecanismo completo de proteção. Se uma credencial for registrada indevidamente, é necessário tratar a exposição de acordo com a política aplicável. Um `.env.example`, quando útil, contém somente nomes de variáveis e valores ilustrativos não sensíveis.

Em trabalho concorrente, especificações, artefatos e áreas de execução devem ser associados às suas tarefas. Branches ou árvores de trabalho separadas podem ajudar a reduzir conflitos, mas não isolam automaticamente credenciais, recursos externos ou permissões de processos. Voltaremos ao assunto no capítulo sobre ambiente de execução.

## Da estrutura aos quality gates

Uma boa estrutura permite estabelecer verificações que não dependem exclusivamente da interpretação do agente. No nosso cenário, a existência do arquivo de instruções é apenas um primeiro requisito. Precisamos comprovar que os pontos de entrada referenciam artefatos válidos, que as projeções estão atualizadas e que os comandos de verificação funcionam.

```mermaid
flowchart TD
    T["Objetivo e critérios da tarefa"] --> S["Especificação e plano proporcionais"]
    S --> I["Implementação com runtime escolhido"]
    I --> L["Verificações locais"]
    L --> Q{"Evidências suficientes?"}
    Q -->|Não| I
    Q -->|Sim| C["Commit ou revisão de mudança"]
    C --> CI["Verificações em CI"]
    CI --> H["Revisão conforme política do projeto"]
```

Esta é uma visão conceitual, não uma exigência de realizar todas as etapas formalmente para uma correção trivial. Os capítulos de SDD, planejamento e quality gates detalharão os controles necessários.

Hooks e CI (Continuous Integration) podem compartilhar verificadores. A documentação [githooks](https://git-scm.com/docs/githooks) descreve os eventos locais do Git e a possibilidade de configurar uma localização própria dos hooks. Um hook local precisa estar instalado ou configurado para ser executado, e não é suficiente como controle único de aceitação de uma mudança. A documentação [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) estabelece o diretório `.github/workflows/` para os arquivos YAML de workflows. A organização do repositório pode expor o mesmo comando de verificação para pessoas, agentes e CI; a política do serviço deve definir quais checks são exigidos para aceitar a mudança.

Observe o próprio projeto editorial deste livro. Os arquivos de capítulos são a fonte canônica, o sumário e o roadmap registram a evolução e os scripts verificam a coerência desses artefatos. O fluxo editorial também possui especificações, papéis e registros de revisão. Isso é um exemplo de harness de projeto que utiliza agentes existentes, sem implementar um ciclo de execução próprio. A verificação estrutural consegue detectar um marcador pendente incorreto, mas não consegue confirmar, por si só, que uma explicação técnica está correta.

## Aplicação prática — introduzir um harness em um repositório existente

Considere um projeto que possui código, testes e documentação básica, e cujo desenvolvimento utiliza um agente de programação. O exercício propõe uma adoção incremental; não representa um experimento de desempenho realizado.

1. Identifique como a aplicação é preparada, executada e testada sem a ajuda do agente. Registre somente os comandos reais.
2. Crie ou revise AGENTS.md como mapa essencial. Verifique se a documentação referenciada existe e se o runtime a encontra.
3. Selecione uma tarefa pequena, registre seu objetivo e critérios de aceite e execute-a com a configuração mínima.
4. Compare o resultado com os critérios utilizando testes e inspeção do diff. Registre o que faltou: regra, instrução, ferramenta ou verificação.
5. Introduza apenas a capacidade que resolverá a lacuna observada. Se a atividade se repetir, avalie uma skill ou playbook; se a verificação puder ser automatizada, prefira um comando determinístico.
6. Quando um segundo runtime for adotado, identifique as fontes compartilhadas e as diferenças de descoberta. Crie adaptadores apenas quando necessário e teste ambos.
7. Formalize gates de validação, retenção de estado e acesso conforme o risco do projeto. Registre decisões e limitações, permitindo que a estrutura evolua.

O critério de sucesso inicial não é ter uma estrutura extensa. É conseguir iniciar uma tarefa, localizar as informações corretas e demonstrar seu resultado sem que o engenheiro precise repetir manualmente todas as orientações. A medida precisa ser associada ao comportamento observado, não à quantidade de arquivos.

## Antipadrões

| Antipadrão | Alternativa recomendada |
|---|---|
| Criar todos os diretórios do blueprint antes de existir demanda | Adotar uma estrutura mínima e introduzir capacidades progressivamente |
| AGENTS.md monolítico com todo o conhecimento do projeto | Instruções essenciais como mapa para fontes especializadas |
| Duplicar as mesmas regras manualmente para cada provedor | Fonte canônica com descoberta, referência ou projeção verificada |
| Assumir que uma pasta própria é descoberta pelo agente | Conferir a convenção documentada e executar teste de descoberta |
| Inverter dependências e fazer o produto depender do runtime de desenvolvimento | Separar a aplicação das integrações do harness, salvo requisito real do produto |
| Tratar instruções como mecanismo suficiente de autorização | Aplicar controles fora do modelo e verificar resultados de forma independente |
| Versionar logs completos ou credenciais | Registrar evidências necessárias, definir retenção e proteger dados sensíveis |
| Utilizar sincronia de arquivos como prova de comportamento equivalente | Executar tarefas representativas e registrar diferenças e limitações |

## Checklist de consolidação

- [ ] Sei distinguir as fronteiras de produto, núcleo compartilhado e integração.
- [ ] Identifico quais arquivos são essenciais e quais só surgem quando há demanda.
- [ ] Consigo apontar a fonte canônica de uma regra, especificação ou skill.
- [ ] Verifico quais arquivos cada runtime descobre, sem presumir compatibilidade.
- [ ] Respeito as convenções específicas de nomes e diretórios.
- [ ] Distingo conhecimento durável, artefatos de tarefa, derivados e estado temporário.
- [ ] Posso executar verificações reproduzíveis sem depender da resposta textual do agente.
- [ ] Sei quando adicionar um adaptador, quando usar uma referência e quando manter a estrutura simples.

## Síntese e próximo passo

Um harness bem organizado torna a engenharia do projeto legível, reconstruível e verificável. A separação entre o código do produto, os elementos compartilhados e as integrações específicas permite trabalhar com runtimes existentes, reduzindo a necessidade de manter cópias divergentes.

A estrutura aqui proposta não determina como todos os arquivos serão consumidos pelo modelo. A presença de um documento no repositório não garante que ele estará na janela de contexto, nem que a informação será interpretada no momento correto. O próximo capítulo, Context Engineering, estudará como selecionar, recuperar e disponibilizar esse conhecimento proporcionalmente à tarefa.

## Referências

- Lopopolo, Ryan. [Alavancando o Codex em um mundo centrado no agente](https://openai.com/pt-BR/index/harness-engineering/). OpenAI, 11 de fevereiro de 2026. Relato de experiência, não benchmark comparativo.
- AGENTS.md. [AGENTS.md](https://agents.md/). Convenção aberta de instruções para agentes.
- OpenAI. [Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md). Documentação da descoberta de instruções.
- Anthropic. [How Claude remembers your project](https://code.claude.com/docs/en/memory). Documentação de memória, instruções e configurações de descoberta.
- Agent Skills. [Specification](https://agentskills.io/specification). Especificação do formato de skills.
- OpenAI. [Build skills](https://developers.openai.com/codex/skills). Documentação de descoberta e composição de skills.
- Anthropic. [Extend Claude with skills](https://code.claude.com/docs/en/skills). Documentação de skills do Claude Code.
- Git. [gitignore](https://git-scm.com/docs/gitignore). Documentação de arquivos ignorados.
- Git. [githooks](https://git-scm.com/docs/githooks). Documentação de eventos e configuração de hooks.
- GitHub. [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax). Documentação de workflows e CI.

---

**Agent Harness Engineering** · [Início](../index.md) · [Sumário](../table_of_contents.md) · [← Anterior](../part_01_foundations/02_agent_runtime.md) · [Próximo →](04_context_engineering.md)
