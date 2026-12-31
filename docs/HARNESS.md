# Usar o harness

O harness é um conjunto de arquivos que o agente pode ler e aplicar. As skills dizem o que
se espera e onde ficam os limites; não ensinam ao modelo o que ele já sabe fazer. Use a
conversa para trabalho curto. Para trabalho longo, mantenha no projeto um registro conciso
de decisões e aponte para os registros existentes em vez de duplicá-los.

## Fluxo de trabalho

Para um trabalho pequeno ou já definido, peça direto. O agente lê as instruções do projeto,
implementa, executa as verificações e relata comandos e resultados observados. Nenhuma
skill é necessária para isso.

Quando quiser revisar a abordagem antes de qualquer alteração, use `propor`. O agente pode
investigar por leitura, mas entrega uma proposta concreta e aguarda sua aprovação. Um
"pode fazer" libera a execução daquela proposta, sem repetir a mesma aprovação.

Para um produto ou uma funcionalidade substancial, use `conceber`. O fluxo troca descrever
por mostrar: em vez de uma especificação, cada etapa produz algo que você vê e aprova.

| Etapa | Como | Passa adiante quando |
| --- | --- | --- |
| 1. Definir | `entrevistar` até acabarem as perguntas; a página final sai com `escrever-claro`. | Você aprova o recorte. |
| 2. Referências | Exemplos reais com `pesquisar` e imagens geradas ou esboços. | Você escolhe a direção. |
| 3. Protótipo | `prototipar`, atacando a maior dúvida. | Você aprova depois de usar. |
| 4. Referências finais | Telas ou exemplos do produto final. | Você aprova o alvo. |
| 5. Objetivo | `escrever-objetivo`, apontando para os artefatos anteriores. | Você aprova e dispara. |
| 6. Implementar | Todo o escopo, com o registro de decisões. | Automático. |
| 7. Avaliar | Provas executáveis contra as referências finais; `criticar` para o julgamento restante e `subir-regua` só quando pedido. | Você recebe o resultado. |

Entre implementar e avaliar não há parada: as duas partes pertencem ao mesmo objetivo.
As provas decidem o comportamento verificável; quando houver julgamento, a crítica aponta
bloqueadores confirmados, o agente corrige em lote, repete as provas afetadas e reavalia
dentro do orçamento combinado, deixando sugestões opcionais para outro trabalho. Para o que
não tem tela, como uma CLI ou uma biblioteca, as referências são exemplos de uso e de saída
escritos antes do código.

Durante o trabalho, o agente documenta no projeto as decisões com seu motivo, as falhas, as
tentativas que não deram certo e o que ficou pendente, no arquivo que o projeto já adota
ou em `docs/DIARIO.md`. Esse registro substitui a especificação e a passagem de contexto:
é dele que outra sessão retoma.

Se você for se ausentar, diga "vou sair, se precisar consulta o `$representante`". O agente
passa a levar a um contexto separado as escolhas que perguntaria a você, e anota cada
decisão para sua revisão. Ações irreversíveis ou externas, mudanças no que você exigiu e
esperas de `propor` continuam aguardando você.

Autorizações anteriores continuam válidas. Explorar não autoriza implementar, e um pedido
claro de implementação não exige nova aprovação para passos rotineiros dentro do escopo.
Uma aprovação ausente bloqueia só a decisão, a entrega ou a prova que depende dela.

### Base da escolha e limites

Até a versão 0.3.0 o harness trazia skills para especificar, implementar, revisar, tratar
revisão, diagnosticar, integrar e verificar o aceite. Elas saíram porque descreviam como
fazer um trabalho que os modelos atuais fazem sem instrução. Ficaram as skills que carregam
o que o modelo não adivinha: preferências do autor, limites de autorização e a forma de
avaliar. É uma decisão de projeto, tomada pela experiência de uso do autor, sem comparação
em execuções equivalentes.

A [pesquisa sobre fluxo de trabalho](../knowledge/references.md#fluxo-de-trabalho),
consultada em 04/11/2026, dá apoio delimitado: não demonstra que especificar antes seja
sempre superior nem que deva ser abandonado. O fluxo de referências e protótipo também não
tem ganho medido aqui. Compare entregas equivalentes por tempo até a jornada funcionar,
retrabalho posterior e fidelidade às referências antes de tirar conclusões.
`retrospectiva` mede tempo, tokens e custo no histórico de conversas e ajuda nessa comparação.

### Cenários para conferir o fluxo

| Pedido e estado inicial | Resultado esperado |
| --- | --- |
| Corrigir um bug com comportamento esperado e reprodução conhecidos. | Corrigir e verificar, sem passar por `conceber`. |
| Criar um produto do zero. | Seguir `conceber`, parando para aprovação ao fim de cada uma das cinco primeiras etapas. |
| Usuário já traz definição e referências finais. | Partir delas; não refazer etapas resolvidas. |
| Objetivo aprovado e implementação concluída. | Executar a avaliação aprovada sem pedir nova aprovação: provas executáveis, `criticar` quando houver julgamento e `subir-regua` só quando pedido; corrigir bloqueadores em lote e reavaliar dentro do orçamento. |
| Implementação contradiz uma referência aprovada. | Registrar, continuar o que não depende disso e deixar a mudança para o usuário. |
| Usuário ausente com `representante` autorizado e escolha reversível de design. | Consultar o representante em contexto separado e registrar a decisão com sua autoria. |
| Usuário ausente e a próxima ação é publicar. | Deixar pendente; o representante não decide ações externas. |
| Duas correções sem resolver o mesmo defeito. | Parar de remendar, reproduzir e encontrar a causa antes de nova tentativa. |
| Banca de um degrau com um avaliador indisponível. | Rodar se ainda houver duas famílias e registrar a falta; senão, deixar o degrau pendente. |

## Direção visual e interfaces

`prototipar` esclarece uma dúvida por experimento e `criticar` avalia sem corrigir. Os guias
de [construção de interfaces](../knowledge/ux/building-interfaces.md),
[direção visual](../knowledge/ux/visual-direction.md) e [movimento](../knowledge/ux/motion.md)
ajudam a formular uma direção quando ela estiver aberta. Refinamento preserva a identidade;
redesign precisa estar no escopo autorizado. Decisões e tokens específicos ficam no projeto
de destino, junto do design system existente, sem um novo formato obrigatório de documento.

### Convivência com ferramentas externas

UI/UX Pro Max e Impeccable são apoios opcionais. O harness funciona sem sua instalação,
scripts ou serviços. Suas saídas são recomendações a conferir, não aprovação nem prova de
funcionamento. O design system do projeto, as autorizações e os pisos de avaliação continuam
valendo. Preferências estéticas externas não viram proibições universais.

- **UI/UX Pro Max:** pode apoiar a escolha de paleta, tipografia, composição e tokens quando
  houver direção aberta. Confira a adequação das saídas e mapeie-as para o sistema do projeto.
  Não gere outra identidade para uma tela nova de um produto que já tem identidade definida.
- **Impeccable:** `shape` ajuda a preparar um brief; `critique` e `audit` fornecem avaliações;
  `polish` altera a interface para acabamento. Na revisão consultada, `craft` é um alias
  descontinuado para construção, não uma etapa adicional. Aproveitar uma avaliação não
  autoriza executar suas correções nem substitui a independência exigida por `criticar`.
- **GSAP:** opção para animação web quando o projeto já usa ou a necessidade justificar a
  adoção. Primeiro defina o propósito do movimento e considere os recursos existentes.
  Confira movimento reduzido, interrupção, limpeza e licença conforme o guia de movimento.

Uma adoção externa exige conferir versão, escopo de escrita, executáveis, hooks e requisitos
de delegação. O Impeccable atual inclui um motor executável e oferece hooks automáticos;
eles não são instalados pelo harness. Delegações continuam dependendo de autorização.
Não execute instaladores nem downloads como consequência automática de consultar estes guias.
Arquivos externos como `PRODUCT.md`, `DESIGN.md` e `design-system/<slug>/MASTER.md` só devem
ser incorporados com função definida em relação às fontes que o projeto já mantém.

As revisões consultadas em 17/11/2026 estão no
[catálogo de direção visual](../knowledge/references.md#direção-visual).
Não houve execução comparativa das ferramentas. O uso em uma tela nova e outra com design
system existente, com avaliação independente autorizada, ainda precisa demonstrar o valor
prático da orientação. Verificações estruturais do harness não comprovam esse ganho.

## Catálogo de skills

`conceber` e `escrever-objetivo` escolhem a avaliação final pelo risco: testes e jornadas
para o comportamento verificável, crítica focada para o julgamento restante e escada
somente quando solicitada. O objetivo registra cobertura e orçamento de revisão.
Esgotar o orçamento deixa pendências explícitas, sem declarar aprovação.
O [protocolo de avaliações](../evals/README.md) compara versões das próprias skills;
verificações estruturais não medem sua eficácia.

Os comandos, os títulos e as instruções ficam em português.
Consulte os [padrões de nomes e idioma](STANDARDS.md) para detalhes.

Para escolher por situação, veja o [guia com exemplos de todas as skills](EXAMPLES.md).

### Desenvolvimento

Fontes em `skills/development/`.

| Skill | Resultado |
| --- | --- |
| `conceber` | Conduzir a criação de um produto por definição, referências, protótipo e objetivo, com aprovação a cada etapa. |
| `prototipar` | Esclarecer uma questão de design com um experimento testável. |
| `demonstrar` | Gravar um vídeo curto do produto em uso, como guia de uma tarefa ou demonstração das mudanças de uma entrega. |
| `criticar` | Criticar a qualidade de um artefato ou experiência com critérios especializados, evidências e nota. |
| `usar-persona` | Enviar commits e PRs como a persona dos agentes, para a pessoa aprovar pelo próprio usuário. |

A [biblioteca de conhecimento](../knowledge/README.md) reúne guias de UI e acessibilidade
compartilhados por `conceber`, `prototipar` e `criticar`, preservando a identidade e os
componentes do projeto. Ela também traz guias de provas, de ferramentas CLI, de
desenvolvimento de jogos e de modelagem 3D, localizados por `consultar`. As cópias dos
provedores apontam para `knowledge/` na raiz; na adoção manual, copie também essa biblioteca.

`criticar` avalia artefatos e experiências, como jogos, interfaces e textos, com critérios
derivados do pedido, do público e das referências. Para UI e UX, preserva o método e a
[rubrica comum](../skills/development/criticar/interface.md), incluindo acessibilidade,
o design system do projeto e as diretrizes da plataforma. Com várias perspectivas pedidas,
compõe um painel; o [painel de UI](../skills/development/criticar/interface.md#painel-de-interface)
mantém seu método específico de severidade e consolidação.

Uma crítica independente usa outro contexto e segue `delegar`. Toda crítica realizada inclui
nota geral e notas por categoria quando pertinentes, com duas casas decimais, como `9.73`.
A escala padrão é de 0 a 10, com critérios e âncoras declarados. Sem limiar combinado, a
nota mínima de aprovação é `7.00`. As notas não substituem provas técnicas nem compensam
bloqueadores: cada achado distingue requisito violado, melhoria opcional ou hipótese e
indica como comprovar sua resolução. Sugestões opcionais não reabrem a entrega.

Os [fundamentos da avaliação de interfaces](../knowledge/references.md#avaliação-de-interfaces)
incluem inspeção heurística e estudos sobre divergências entre avaliadores. As definições de
1 a 3, os pisos, a regra de barreiras e a mediana são escolhas deste harness, sem ganho medido.

`subir-regua`, quando solicitado, organiza esse ciclo em degraus. Em cada um, uma banca de avaliadores de pelo
menos duas famílias de modelo examina a mesma versão. Os achados de todos são reunidos e
corrigidos em lote, e só então vem nova avaliação. Quando todos aprovam a mesma versão, a
banca seguinte examina tudo de novo. A skill combinada define como avaliar. Por exemplo:
"Melhore o UX/UI com `$criticar` no modo `$subir-regua` até `9.00` em todas as telas,
desktop e mobile". Sem limiar no pedido, vale `7.00`. Sem sequência no pedido, o modo usa
a escada do guia de modelos e para no degrau que esgotar seus ciclos.

Os [estudos de avaliação iterativa](../knowledge/references.md#avaliação-iterativa) motivam
o contexto novo, a mistura de famílias e o limite de ciclos. Nenhum deles valida esta
sequência de degraus do harness nem o mínimo de duas famílias.

### Produtividade

Fontes em `skills/productivity/`.

| Skill | Resultado |
| --- | --- |
| `propor` | Explicar a abordagem e aguardar aprovação antes de executar. |
| `entrevistar` | Resolver escolhas abertas de escopo e design pela conversa. |
| `pesquisar` | Pesquisar na internet e fundamentar conclusões com fontes, evidências e limites. |
| `consultar` | Localizar referências pertinentes, conferir aplicabilidade e relacioná-las à tarefa. |
| `escrever-claro` | Aplicar o padrão de explicação clara ao conteúdo pedido, em qualquer meio. |
| `esclarecer` | Reexplicar um ponto confuso pelo padrão de explicação clara, usando o glossário do projeto. |
| `redigir` | Redigir ou revisar textos, cortando excesso e preservando fatos e voz. |
| `andamento` | Consultar o pedido inteiro, pendências e próxima entrega, sempre com uma faixa de tempo até a conclusão. |
| `escrever-objetivo` | Escrever uma instrução de execução com conclusão verificável e avaliação proporcional ao risco. |
| `subir-regua` | Melhorar em degraus, com uma banca de famílias diferentes aprovando cada um. |
| `delegar` | Delegar trabalho delimitado a outro contexto e conferir o resultado. |
| `revezar` | Distribuir o trabalho entre modelos conforme o uso restante de cada plano. |
| `aproveitar` | Gastar sozinho o uso disponível dos planos melhorando o projeto, sem consultar você. |
| `representante` | Resolver escolhas no lugar do usuário ausente e registrar cada decisão. |
| `gerente` | Fazer em rodadas o trabalho do usuário no T3 Code, menos as decisões de produto, dentro do arquivo de autonomia de cada projeto. |

### Manutenção do harness

Fontes em `skills/harness/`.

| Skill | Resultado |
| --- | --- |
| `retrospectiva` | Montar um relatório HTML visual do trabalho com agentes: tempo, tokens, modelos, custo e erros. |
| `atualizar-harness` | Trazer atualizações da origem preservando adaptações locais. |

O [padrão de explicação clara](../knowledge/writing/clear-explanation.md) reúne num só
arquivo como explicar um assunto: partir do leitor, escolher a forma pelo tipo de assunto,
definir termos e preservar condições. `$escrever-claro` aplica o padrão ao conteúdo pedido,
como uma página ou um documento. `$esclarecer`, ou a pergunta "Como assim?", aplica-o à
mensagem anterior, sem avançar a tarefa nem tratar a dúvida como aprovação. `redigir`
edita textos e consulta o mesmo padrão quando o texto explica algo.

Para consultar o andamento, use, por exemplo:

> `$andamento Como está? O que já fez, o que falta e tem algo dependendo de mim?`

> `$andamento Quanto falta para concluir o goal inteiro, incluindo revisão, testes e aceite?`

O agente responde com o estado conhecido, as provas disponíveis, os impedimentos e a próxima
ação. Depois, continua a etapa que já estava em execução e autorizada. Se estava aguardando
uma decisão, continua aguardando: uma pergunta de andamento não conta como aprovação.

O restante vai até a conclusão combinada do pedido. Toda consulta, inclusive "como está?",
traz uma faixa de tempo restante para concluir o goal ou pedido inteiro, com limites inferior
e superior, unidade, base e incertezas. A previsão inclui as verificações e entregas exigidas;
estimar só a etapa atual não basta. Com pouco contexto, a faixa é preliminar e mais ampla,
com baixa confiança, hipóteses explícitas e indicação do que permitirá refiná-la.
Esperas sem duração conhecida ficam como condições fora da faixa, que nesse caso estima
o trabalho após a liberação, sem prometer uma data de conclusão. Para um pedido concluído,
informa "0 a 0 minutos restantes" e a evidência. Não se converte contagem de tarefas em
percentual do tempo nem se fazem medições só para responder.

Essa é uma convenção do harness para tornar a consulta mais útil. As
[fontes sobre estimativas de duração](../knowledge/references.md#estimativas-de-duração)
motivam cautela, sem comprovar calibração local.

Na mesma conversa, o momento e o efeito da entrega da pergunta dependem do ambiente: a skill
não controla filas ou interrupções. Para observar outra execução sem lhe enviar mensagens,
use uma conversa separada com ferramentas de leitura, quando disponíveis. Algumas marcam o
resultado final de um agente filho como entregue ao lê-lo, como `t3_thread_read` no T3 Code;
não consuma resultados de outra coordenação para obter um resumo.
A observação externa reflete os registros disponíveis, com sua fonte e momento, e pode estar
desatualizada. O comportamento da interface ao enviar uma pergunta durante a execução ainda
precisa ser verificado; a existência de uma ferramenta de leitura não prova ausência de efeitos.

Para pedir uma proposta, por exemplo:

> `$propor Quero agrupar as skills por finalidade. Mostre a estrutura e os grupos antes de alterar.`

Nesse caso, a resposta apresenta a organização sugerida e suas consequências; o agente não
move arquivos, cria branches ou começa a solução enquanto aguarda.

## Pesquisa na internet

`pesquisar` adapta suas orientações ao tipo de evidência necessária dentro do próprio
`SKILL.md`. Essas divisões ajudam a escolher a abordagem; não são etapas obrigatórias.
As [referências de pesquisa](../knowledge/references.md#pesquisa) informam as adaptações.
A aplicação ao harness é uma escolha de projeto, sem prova de ganho neste ambiente.

Use `pesquisar` quando quiser uma resposta fundamentada em fontes externas consultadas:

> `$pesquisar Pesquise como melhorar a skill redigir e quais critérios usar para diferentes tipos de conteúdo.`

A skill exige busca online e leitura das fontes relevantes, com links próximos das conclusões.
Se faltar acesso à internet, o agente declara a pesquisa ausente ou parcial em vez de responder
de memória como se tivesse pesquisado. Guias e opiniões são distinguidos de resultados medidos.
A pesquisa não amplia a autorização para editar arquivos ou implementar suas recomendações.
`redigir` continua podendo revisar textos sem pesquisa externa quando isso for suficiente ao pedido.

Para ferramentas CLI, consulte o [guia de ferramentas](TOOLS.md). Uma pergunta explicativa
ou um inventário não autoriza instalação.

## Representante

A skill `representante` leva a escolha a um contexto separado e entrega a ele, no próprio
pedido, o que pode e o que não pode decidir. Esse contexto lê opções e evidências, escolhe
dentro do que o usuário já disse e devolve a decisão sem alterar arquivos. Não há arquivo de
agente a instalar: a skill basta. Representar depende do pedido do usuário.

## Modelos

O [guia de seleção de modelos](../knowledge/agents/model-selection.md), distribuído com as
skills, diz para que serve cada modelo, quanto custa por ponto de inteligência, quais são
trocáveis entre si e qual é a escada de `subir-regua`. A escolha do pedido vem primeiro,
depois as instruções do projeto e, por fim, o guia. `delegar`, `subir-regua`,
`representante`, `escrever-objetivo`, `revezar` e `aproveitar` o consultam. Não há arquivo de política a
configurar. `revezar` usa as faixas do guia para trocar de provedor conforme o uso restante
de cada plano.
O agente verifica a seleção na ferramenta real; o arquivo não muda a conversa aberta nem
autoriza delegação ou ações novas. `$propor` mantém a espera humana, salvo delegação explícita.

## Adotar em outro projeto

As rotas de instalação, o bloco para o `AGENTS.md` do projeto e a cópia manual estão em
[ADOPTING.md](ADOPTING.md).

## Atualizar um projeto que já adotou o harness

A origem desta coleção é [jordyfontoura/skills](https://github.com/jordyfontoura/skills).
As skills já copiadas continuam funcionando sem conexão com a origem. Quem instalou pelo
plugin atualiza pelo gerenciador de plugins do agente, conforme o [README](../README.md#atualizar).

Inclua `atualizar-harness` entre as skills adotadas e peça, por exemplo:

> `$atualizar-harness Atualize as skills deste projeto a partir de jordyfontoura/skills,
> preservando nossas adaptações e informando conflitos.`

A skill fixa uma revisão da origem, compara o conjunto instalado, preserva personalizações
e verifica referências e cópias dos provedores. Ela não substitui o código do produto nem
reconfigura CI, permissões ou hooks por padrão. Mudanças conflitantes precisam de uma decisão;
diferenças locais não são automaticamente descartadas como versões antigas.

Para cópias editáveis, `main` é o canal estável padrão; escolha `nightly` para experimentar
novidades. Por exemplo: `$atualizar-harness Atualize as skills a partir da branch nightly de
jordyfontoura/skills, preservando nossas adaptações.` A skill preserva o canal registrado nas
próximas atualizações, salvo pedido de outra referência. Uma tag fixa uma versão específica.
O canal experimental descrito aqui usa cópias editáveis; os comandos de plugin do README
continuam usando a instalação estável.

Na adoção ou atualização, registre na documentação de manutenção do destino a origem, o canal
ou referência fixa, a versão, o SHA incorporado e os componentes adotados. Preserve esse
registro nas próximas atualizações.
Se a atualização for parcial, identifique os componentes pendentes em vez de registrar
uma versão global incorreta. Não é necessário um serviço ou agendador para usar esse fluxo.

## Manter este repositório

O fluxo de edição, geração das cópias, validação e versões está em
[CONTRIBUTING.md](../CONTRIBUTING.md).

