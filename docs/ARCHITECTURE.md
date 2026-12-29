# Arquitetura

Este repositório contém procedimentos em Markdown e configurações opcionais de provedores.

- `AGENTS.md` é o ponto de entrada compartilhado. `.claude/CLAUDE.md` o importa para Claude Code;
  fora da raiz, ele não é confundido com instruções do plugin.
- `skills/<grupo>/<nome>/SKILL.md` contém cada skill canônica e suas referências de apoio.
  Os grupos são `development`, `productivity` e `harness`; os nomes das skills são únicos.
- `knowledge/` contém referências de domínio compartilhadas, catalogadas em `knowledge/README.md`.
  As skills mantêm procedimentos e políticas e declaram seus guias com links diretos.
- `.agents/skills/<nome>/` e `.claude/skills/<nome>/` são cópias sem categorias para uso dos agentes.
- `knowledge/agents/model-selection.md` descreve os modelos, o custo por inteligência e a
  escada de `subir-regua`, e acompanha as skills que o usam.
- O Codex lê as cópias em `.agents/skills/`; o Claude Code, as de `.claude/skills/`.
- `.claude-plugin/plugin.json` descreve o plugin `jordyfontoura-skills`, com os grupos de
  `skills/` e a versão. `.claude-plugin/marketplace.json` publica o repositório como o
  marketplace `jordyfontoura`; Claude Code e Codex leem os mesmos arquivos.
- `scripts/catalog.py` lê o catálogo e o índice de conhecimento, resolve dependências
  transitivas e adapta links relativos ao layout de instalação. `copy_files` gera referências
  em uma biblioteca compartilhada quando o destino difere da origem; por padrão, as cópias
  apontam para `knowledge/` na raiz sem copiar seus arquivos.
- `scripts/sync.py` gera as cópias das skills e de `agents/`, sem editar as fontes ou remover
  arquivos extras.
- `scripts/check.py` valida metadados, links, configuração, manifestos do plugin e consistência
  das cópias. Links que saem de uma skill só podem apontar para referências catalogadas em
  `knowledge/`. O validador recusa links arbitrários, arquivos fora do índice, escapes da
  biblioteca, componentes executáveis no plugin e caracteres invisíveis.
- `scripts/samples.py` executa os cenários de `samples/` nos CLIs do Claude Code e do Codex,
  com e sem as skills, e registra as respostas e o consumo. Só `run` chama modelos; `check`
  compara hashes e é o que a CI executa nos PRs para `main`. As amostras versionam respostas
  reais para mostrar no diff de um PR o efeito de uma mudança nas skills, sem julgamento
  estruturado nem comparação pareada contra uma revisão anterior.
- `evals/` e `scripts/evals.py` mantêm o protocolo de avaliação comportamental pareada
  (`baseline`, `candidate` e `without-skills`), com casos de desenvolvimento e reservados em
  `evals/cases.json`. `prepare` congela a revisão anterior, o catálogo atual e os casos por
  hash; `materialize` monta o ambiente isolado de cada caso com apenas suas skills e
  referências transitivas; `assess` confere a integridade e a completude de julgamentos com
  evidências. Diferente de `samples.py`, `evals.py` não chama modelos nem executa agentes: a
  execução da matriz e a revisão dos julgamentos ficam externas ao script.
- `.github/workflows/ci.yml` executa essa verificação e os testes do validador.
- `cli/` contém o pacote TypeScript `@jordyfontoura/skills`. `scripts/package_cli.py` usa
  `catalog.py` para empacotar skills com links para `knowledge/harness/`, os guias uma única
  vez e o exemplo neutro de modelos. O payload v2 declara as dependências de guias
  por skill e o catálogo de conhecimento. Ele não contém `references/knowledge/` por skill.
  O pacote publicado usa apenas Node.js; Python permanece na manutenção da origem.

As cópias preservam as instruções das fontes. A geração ajusta somente links Markdown relativos
para os arquivos correspondentes no layout de uso; blocos de código e links externos são preservados.
O plugin completo e as cópias dos provedores usam a biblioteca `knowledge/` na raiz do
repositório. Os links das cópias são ajustados sem gerar guias dentro das skills.
Pelo CLI, as skills de Codex e Claude Code apontam para a mesma biblioteca na raiz do projeto,
`knowledge/harness/`. A skill `consultar` é incluída quando uma seleção precisa
de guias e pode ser selecionada sozinha. Ela aponta para o índice, cujo fechamento de
dependências disponibiliza todos os guias catalogados, com consulta seletiva durante a tarefa.
Cada guia é editado apenas em `knowledge/` na origem e compartilhado pelos dois provedores.
O empacotamento inclui apenas o fechamento das dependências declaradas por links Markdown,
inclusive links de referência; não depende de symlinks, variáveis de provedor ou rede.
`sync.py` migra o layout antigo retirando somente guias de `references/knowledge/` cujo
conteúdo completo corresponde ao gerado pela origem atual. Guias adaptados, desatualizados
ou desconhecidos interrompem a operação antes de qualquer escrita. Outros arquivos extras
continuam sendo recusados. A biblioteca canônica nunca é reescrita pela sincronização.
A coleção não distribui definições de agente. Quem inicia uma consulta lê a política
local e verifica as capacidades reais das ferramentas. Campos nativos dos provedores não são
alterados por essa política. Os scripts de manutenção usam apenas a biblioteca padrão do Python.

O CLI acrescenta um build Node.js opcional, com dependências fixadas em `cli/package-lock.json`.
O pacote npm leva JavaScript compilado e conteúdo pronto, sem fontes Python ou TypeScript.
Como o marketplace aponta para a raiz, o cache do plugin pode conter a pasta `cli/`; ela
não registra executáveis no manifesto e não é executada pelo plugin. A validação continua
recusando `bin/`, hooks e comandos executáveis na raiz.

Três skills têm código. Em `demonstrar`, `record.mjs` é o gravador para aplicações no
navegador; em outros meios a skill usa o gravador do projeto. Ele executa o roteiro indicado
e escreve o vídeo, o relatório e os quadros de conferência. Ele usa o Playwright do projeto
em que roda e, se presentes, `ffmpeg` e `ffprobe`; a skill não os instala. Acessa só as
páginas do roteiro e, se configurado, executa o comando de narração do próprio roteiro.
`scripts/test_demonstrar.py` prova a conferência de roteiros, sem navegador.

Em `retrospectiva`, `history.py` mede o histórico de conversas do
projeto e gera o relatório HTML, uma página sem dependências externas. Ele só roda quando o agente o chama, lê os registros locais do Claude Code e do Codex,
grava apenas os arquivos de saída indicados e não acessa a rede. O pacote do CLI o leva como
conteúdo da skill, sem executá-lo. `scripts/test_history.py` prova a coleta com conversas sintéticas.

Em `usar-persona`, `agentes.mjs` roda `git` e `gh` com a identidade de um GitHub App. Só roda
quando chamado, sem dependências além de Node.js, `git` e `gh`. Acessa a API do GitHub, lê e
grava a chave em `~/.agentes` e instala o comando `agentes` só na pasta indicada.
`scripts/test_usar_persona.py` prova a troca de identidade com o `git` real, sem acessar o GitHub.

No destino, o CLI confere os arquivos antes de gravar, recusa conflitos e links simbólicos,
mantém os arquivos idênticos e preserva políticas locais de modelos. Recibos imutáveis em
`.harness/receipts/` registram seleção, origem, SHA de base e hashes de conteúdo. `status`
identifica alterações e ausências sem rede; a mesclagem continua na skill `atualizar-harness`.
Isso inclui os guias compartilhados. O CLI preserva os outros caminhos de `knowledge/` e
não converte nem remove automaticamente cópias de instalações anteriores.

O CLI não descobre modelos nem consulta provedores.

O contexto de trabalho fica na conversa e nos documentos existentes. Um registro de
decisões em Markdown preserva tarefas longas entre sessões; não há formato obrigatório,
serviço ou banco de tarefas obrigatório. O harness não instala hooks, gerencia sessões
nem mantém processos em segundo plano.

Nomes de skills ficam em português; grupos, arquivos e demais identificadores, em inglês.
Textos de leitura ficam em português brasileiro,
conforme os [padrões](STANDARDS.md). A mesma regra vale para fontes e cópias dos provedores.
