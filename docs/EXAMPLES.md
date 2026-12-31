# Uma skill para cada situação

Escolha pelo que você precisa resolver agora. Cada exemplo pode ser adaptado ao seu projeto;
não é preciso seguir uma sequência nem usar todas as skills.

Os exemplos usam `$nome`. Adapte o prefixo ao seu agente conforme o
[guia de chamadas](../README.md#como-chamar-as-skills). Os links nos títulos levam às instruções
completas de cada skill.

## Entender e decidir

### [`propor`](../skills/productivity/propor/SKILL.md)

Quando você quer avaliar o caminho antes de autorizar alterações. Ajuda a enxergar o escopo
e as consequências da proposta; o agente espera seu aceite antes de executar.

> $propor Quero exportar os relatórios em CSV. Mostre a abordagem antes de alterar arquivos.

### [`entrevistar`](../skills/productivity/entrevistar/SKILL.md)

Quando a ideia ainda tem escolhas abertas. As perguntas ajudam a definir o comportamento
esperado antes que o agente preencha as lacunas por conta própria.

> $entrevistar Quero lembretes de consulta. Me ajude a decidir canais, horários e regras de reenvio.

### [`esclarecer`](../skills/productivity/esclarecer/SKILL.md)

Quando a explicação ficou confusa. Reexplica o ponto de outra forma, sem avançar a tarefa
nem interpretar sua dúvida como aprovação.

> $esclarecer Não entendi por que precisamos de uma fila para enviar os lembretes. Explique usando esse exemplo.

### [`pesquisar`](../skills/productivity/pesquisar/SKILL.md)

Quando a decisão depende de informação externa. A pesquisa consulta fontes na internet
e distingue o que está documentado do que é hipótese ou recomendação.

> $pesquisar Pesquise opções de envio de e-mail transacional. Compare limites, custos e integração com fontes oficiais.

### [`consultar`](../skills/productivity/consultar/SKILL.md)

Quando você precisa localizar referências pertinentes na biblioteca e relacioná-las à tarefa,
considerando fontes, aplicabilidade e limites. A consulta não exige ler todos os guias.

> $consultar Quais referências da biblioteca ajudam a avaliar as mensagens de erro deste formulário?

## Criar um produto

### [`conceber`](../skills/development/conceber/SKILL.md)

Quando você quer tirar do zero um produto ou uma funcionalidade substancial. O agente
mostra antes de construir: definição, referências, protótipo e referências finais, parando
para sua aprovação ao fim de cada etapa. Depois que você aprova o objetivo, ele implementa
e executa a avaliação aprovada no objetivo sem novas paradas: provas executáveis e crítica
focada quando houver julgamento. A escada só entra quando solicitada.

> $conceber Quero um app para a clínica lembrar pacientes das consultas. Comece pela definição.

### [`prototipar`](../skills/development/prototipar/SKILL.md)

Quando experimentar uma interação esclarece mais que descrevê-la. Uma prévia permite testar
a ideia e descobrir ajustes antes de construir a funcionalidade completa.

> $prototipar Crie uma prévia da tela de agendamento com dados simulados para avaliarmos o fluxo no celular.

### [`usar-persona`](../skills/development/usar-persona/SKILL.md)

Quando você quer aprovar no GitHub os PRs que seus agentes abrem. O GitHub não deixa aprovar
um PR da própria conta; com a persona, ele sai em nome dos agentes.

> $usar-persona Crie uma persona para os meus agentes e instale só neste repositório.

> $usar-persona Envie esta branch e abra o PR pela persona.

### [`demonstrar`](../skills/development/demonstrar/SKILL.md)

Quando mostrar na tela explica mais que descrever. O agente escreve um roteiro de passos,
grava e entrega um MP4: um guia que ensina uma tarefa ou uma demonstração do que mudou
numa entrega, com antes e depois. Ele usa o gravador do projeto, como o de um jogo, ou o da
skill, para aplicações no navegador. O vídeo só é publicado quando você pede.

> $demonstrar Grave um passo a passo de como cadastrar um cliente, com narração, para eu enviar ao cliente.

> $demonstrar Grave um vídeo das mudanças deste PR, com antes e depois da correção, e anexe nele.

### [`escrever-objetivo`](../skills/productivity/escrever-objetivo/SKILL.md)

Quando você quer preparar uma execução autônoma com limites claros. Entrega uma instrução
pronta para colar, com referências e condição de conclusão; escrever o texto não inicia a execução.

> $escrever-objetivo Prepare um objetivo para construir o app de lembretes conforme a definição e as referências finais aprovadas, com crítica no fim até 8.00 e sem publicar nada.

## Avaliar e melhorar

### [`criticar`](../skills/development/criticar/SKILL.md)

Quando você quer um crítico especializado no artefato e no foco do pedido. Os critérios vêm
da intenção, das referências e dos padrões pertinentes. A crítica não altera o produto.
Em UI e UX, usa a rubrica de interface, com severidade e base declaradas. Sempre entrega
nota geral e, quando pertinente, notas por categoria. As notas de qualidade têm duas casas
decimais, como `9.73` ou `7.00`, na escala padrão de 0 a 10, cujo máximo é `10.00`.
Sem limiar combinado, a nota mínima de aprovação é `7.00`. Nota suficiente não compensa
bloqueador nem prova obrigatória ausente. Melhorias opcionais ficam registradas para outro
trabalho, sem reiniciar automaticamente a avaliação.

> $criticar Critique a tela de agendamento no celular para pacientes que marcam a primeira consulta. Use nosso design system.

Para um jogo, peça que o crítico jogue e indique os aspectos que precisa observar. Uma captura
não comprova cooperação ou resposta dos controles. Referências e âncoras orientam as notas.

> $criticar Use outro contexto para jogar esta build e avaliar cooperação, legibilidade e fidelidade a `definicoes/` e suas referências. Dê a nota geral e notas de game design e estética, com duas casas decimais e justificativas. Registre os passos, as evidências e os limites. Não edite o jogo.

Para várias perspectivas independentes, peça um painel. Todos recebem a mesma versão e os
mesmos critérios; a consolidação preserva divergências e achados de um só avaliador.

> $criticar Monte um painel para avaliar o cadastro antes do lançamento pelas perspectivas de usabilidade, acessibilidade e conteúdo.

O ciclo de correção exige autorização de implementação e uma condição de encerramento.
O crítico não escreve código; quem implementa confere os achados e repete as provas afetadas.

> Conclua o escopo aprovado. Ao terminar, chame um crítico independente com $criticar, corrija os problemas confirmados no escopo e peça nova crítica, até três rodadas. Encerre com todos os critérios comprovados e sem problemas impeditivos confirmados pelo crítico, ou com as pendências ao atingir o limite. Não mude os requisitos para obter aprovação.

### [`subir-regua`](../skills/productivity/subir-regua/SKILL.md)

Quando você quer melhorar algo em degraus, passando a bancas mais exigentes a cada aprovação.
Cada banca reúne avaliadores de pelo menos duas famílias de modelo, e a régua só sobe quando
todos aprovam a mesma versão. A skill combinada define como avaliar; sem sequência no
pedido, o modo usa a escada do guia de modelos, e sem limiar, `7.00`.

> Melhore o UX/UI com $criticar no modo $subir-regua até 9.00 em todas as telas, desktop e mobile. Repense textos, componentes e posições quando necessário.

## Acompanhar e dividir o trabalho

### [`andamento`](../skills/productivity/andamento/SKILL.md)

Quando você quer uma consulta rápida do pedido inteiro. Resume entregas, pendências até a
conclusão combinada, bloqueios e próxima entrega utilizável. Mostra mudanças desde o resumo
anterior quando houver e preserva o objetivo e as autorizações do trabalho em curso.

> $andamento O que já foi feito, o que falta e tem algo dependendo de mim?

> $andamento Quanto falta para concluir o goal inteiro, incluindo testes e crítica? Separe a etapa atual e eventuais esperas externas, com a base da previsão.

A previsão é uma faixa ou ordem de grandeza fundamentada, não uma promessa. Sem base útil,
a resposta explica o motivo e o marco que permitirá estimar. Uma etapa estimável não vira
prazo do pedido inteiro se houver esperas sem duração conhecida. A skill usa o contexto
disponível, sem medir, delegar ou acompanhar a execução repetidamente só para estimar.

Exemplo fictício de resposta, sem representar uma previsão desta sessão:

> A implementação está pronta para testar; desde o último resumo, foi corrigido o fluxo de download. Até concluir, faltam dois casos de erro, a suíte completa, a revisão e o aceite exigido. Estimo cerca de 40–80 minutos para esse conjunto, com base nas rodadas comparáveis já observadas; outra reprovação no aceite pode alongar a previsão. Nada depende de você agora. Vou retomar os casos de erro.

Exemplo fictício quando só uma parte pode ser estimada:

> Estimo dezenas de minutos até ficar pronto para sua aprovação. O término do pedido inteiro depende dessa decisão, sem prazo conhecido. A próxima entrega é a versão para testar. Depois da aprovação, posso estimar a publicação autorizada.

Sem base para um número:

> Ainda não há previsão útil: falta descobrir a causa da falha de integração. A primeira reprodução que isole a causa permitirá estimar a correção. Os testes e o aceite continuam pendentes depois dela.

### [`delegar`](../skills/productivity/delegar/SKILL.md)

Quando uma parte delimitada pode ficar com outro agente. Define responsabilidade, contexto
e resultado esperado, e exige conferir o retorno antes de incorporá-lo.

> $delegar Delegue a documentação da exportação a outro agente enquanto você implementa o código. Delimite os arquivos e confira a entrega.

### [`revezar`](../skills/productivity/revezar/SKILL.md)

Quando você quer que um trabalho longo não esgote um plano enquanto os outros sobram. Mede
o uso de cada provedor, compara com o ritmo uniforme da janela e manda cada parte para o
modelo de inteligência equivalente que tem mais folga.

> Vamos implementar a importação de CSV, e vamos usar $revezar.

> $revezar Claude em 62% da semana, renova na quinta. Siga com a revisão dos três módulos.

### [`aproveitar`](../skills/productivity/aproveitar/SKILL.md)

Quando sobra uso nos planos e você quer que ele vire melhoria no projeto sem acompanhar. O
agente escolhe o que fazer, trabalha numa branch própria com commits locais e não pergunta
nada. Para na linha do ritmo uniforme, quando o plano acaba ou no horário que você der.

> $aproveitar

> $aproveitar gaste os tokens de sessão do antigravity

> $aproveitar até 7am, com foco nos testes

### [`representante`](../skills/productivity/representante/SKILL.md)

Quando você vai se ausentar e não quer que o trabalho pare para perguntar. O agente leva
as escolhas a um contexto separado, que decide dentro do que você já disse, e anota cada
decisão para sua revisão. Publicar, apagar, gastar e esperas de `propor` continuam
aguardando você.

> Vou sair por algumas horas. Se precisar de uma decisão, consulta o $representante e registra o que ele escolher.

### [`gerente`](../skills/productivity/gerente/SKILL.md)

Quando você passa o dia respondendo threads: "o CI terminou?", "pode mergear os aprovados?",
"pode corrigir os achados?". Numa tarefa agendada do T3 Code, o agente lê as threads dos
projetos combinados, destrava o que está parado, abre threads para as tarefas já definidas
nos projetos e faz tudo o que você faria, menos as decisões de produto. Essas chegam num
resumo, já investigadas. Sem o arquivo de autonomia, ou na fase de observação, só diz o que
faria.

> $gerente faça uma rodada nos projetos limiar-do-abismo e garimpo.

## Escrever e cuidar das ferramentas

### [`escrever-claro`](../skills/productivity/escrever-claro/SKILL.md)

Quando você quer que um conteúdo explique bem o assunto, em qualquer meio. Aplica o
[padrão de explicação clara](../knowledge/writing/clear-explanation.md) à resposta, ao
documento ou à página pedida.

> $escrever-claro Monte uma página HTML explicando como a fila de lembretes funciona, para quem nunca viu o sistema.

### [`redigir`](../skills/productivity/redigir/SKILL.md)

Quando um texto está genérico, repetitivo ou distante da sua voz. Revisa a linguagem para
deixar a informação clara, preservando fatos, comandos e o tom pretendido.

> $redigir Revise este README para ficar mais direto e natural, preservando os fatos técnicos e os comandos.

### [`retrospectiva`](../skills/harness/retrospectiva/SKILL.md)

Quando você quer ver como foi o trabalho com os agentes neste projeto. Mede o histórico de
conversas do Claude Code e do Codex e entrega um relatório HTML visual: em que o tempo foi
gasto, tokens por tipo e por modelo, custo, ferramentas, erros e skills, com uma leitura do
que os números mostram. O relatório descreve; melhorias, só quando você pedir.

> $retrospectiva Monte a retrospectiva dos últimos 30 dias neste projeto.

> $retrospectiva Quero ver onde foi o tempo desta semana e quanto cada modelo processou.

### [`atualizar-harness`](../skills/harness/atualizar-harness/SKILL.md)

Quando um projeto que copiou esta coleção precisa receber atualizações da origem. Compara
versões e preserva adaptações locais, identificando conflitos em vez de sobrescrevê-los.

> $atualizar-harness Atualize as skills copiadas neste projeto a partir de jordyfontoura/skills, preservando nossas adaptações.

Para os procedimentos de manutenção e as regras completas do fluxo, consulte o
[HARNESS.md](HARNESS.md).
