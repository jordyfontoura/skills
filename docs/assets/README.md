# Imagens

`eval-coverage.svg` mostra a distribuição dos casos de avaliação, gerada por
`python scripts/render_project_metrics.py` junto de `docs/data/project-metrics.json`.
Os números vêm do catálogo e dos casos atuais, sem executar agentes. As duas divisões
(desenvolvimento/reserva e artefatos/questionários) usam os mesmos casos e não devem ser
somadas. A matriz comportamental permanece pendente.

`banner.svg` contém o retrato de Jordy Fontoura. O retrato não é licenciado sob a Apache-2.0;
veja a seção "Retrato do autor" em [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

A rede neural do banner é animada só com CSS, sem script: pulsos entram pelas linhas da
esquerda e percorrem seis rotas, em ciclos de 7,2 segundos, acendendo os nós por onde passam.
Com a preferência por movimento reduzido, ou onde a animação não é suportada, aparece o
desenho estático com uma rota destacada. A animação é contínua e a imagem não oferece
controle de pausa.

`skill-usage.svg` e `skill-usage-mobile.svg` apresentam o mesmo retrato de uso, em duas
disposições. São gerados por `python scripts/render_skill_usage.py`, a partir de
[skill-usage.json](../data/skill-usage.json). Exibem frequência relativa, sem contagens visíveis.
O gerador filtra os nomes pelo catálogo em `skills/`, exibindo somente skills atuais com
ocorrências registradas, e calcula a escala comum a partir desse recorte.
Os gráficos usam a paleta neutra do banner e não carregam recursos externos.

O retrato de 17/12/2026 foi atualizado às 09h14 (São Paulo), de forma incremental. Preserva
a auditoria de 12/12 (32.577 mensagens em 398 conversas) e examina mais 2.743 mensagens
posteriores ao corte, totalizando 35.320 mensagens consideradas nas duas etapas. Foram
acrescentadas 57 ocorrências: o total é 1.571, sendo 608 pedidos do usuário e 963 declarações
dos agentes. O corte exato em UTC fica no JSON.

No corte atual, havia 419 conversas de autoria do usuário disponíveis no T3 Code. Esse número
descreve o universo disponível; não representa um novo censo das mensagens anteriores.
A conversa desta atualização e conversas criadas por agentes ou pelo sistema ficam de fora
do incremento. Cada skill conta
uma vez por mensagem; repetições em mensagens diferentes contam novamente. Pedidos diretos
do usuário e declarações de uso do agente são contados separadamente e podem se sobrepor.

A busca identifica chamadas com `$` ou `/` e declarações explícitas de uso do agente, com
conferência das menções ambíguas. Pedidos sem marcador entram somente quando o uso da skill
é inequívoco. Menções sem uma declaração identificável podem não ser contadas.

São excluídos catálogos, citações, blocos de código, recomendações, pedidos para editar a
própria skill, notificações de tarefas delegadas e instruções embutidas em goals ou automações. Mensagens herdadas não são
contadas novamente, e atividades internas de subagentes ficam de fora. Uso silencioso não
aparece; zero significa ausência de registro segundo esses critérios.

Nomes históricos são reunidos conforme as renomeações do
[CHANGELOG](../../CHANGELOG.md), inclusive as duas antigas skills de crítica de interface.
Skills removidas permanecem no JSON e nos totais históricos, mas não aparecem nos gráficos.
A mudança de função de
`escrever-claro` na versão 0.3.0 não reatribui suas ocorrências antigas a `redigir`.
A auditoria de 12/12 refez a contagem anterior; a atualização de 17/12 preserva essa base e
acrescenta o intervalo posterior. As renomeações atuais também se aplicam à base histórica,
sem transformar renomeação em nova ocorrência. Os registros individuais permanecem locais;
o repositório publica somente agregados, sem textos ou identificadores das conversas.
O retrato depende das mensagens disponíveis e da identificação das declarações; não é
telemetria de execução nem uma medida da qualidade das skills.
