# Glossário

Este arquivo define os termos usados neste harness. Nas explicações, use português brasileiro
e mantenha os nomes de skills, comandos e arquivos como aparecem no projeto. Os termos em
inglês abaixo ajudam a reconhecer esses mesmos conceitos no código e nas ferramentas.

- **Harness**: conjunto de instruções, skills e orientações de verificação que guia
  o trabalho do agente.
- **Skill**: procedimento reutilizável para uma situação definida, com um resultado esperado.
- **Faixa de inteligência**: grupo de modelos e esforços com índice parecido no guia de
  modelos, trocáveis entre si sem grande perda.
- **Ritmo uniforme**: gasto de um plano proporcional ao tempo já decorrido da janela.
- **Definição (definition)**: página que diz para quem é o produto, qual problema resolve, o
  que faz, o que fica de fora e qual é a maior dúvida. Abre o fluxo de `conceber`.
- **Objetivo (goal)**: instrução de execução autônoma com resultado, referências, limites e
  condição verificável de conclusão.
- **Fonte oficial**: registro que o projeto adota para consultar requisitos, decisões ou estado
  efetivo. Uma cópia histórica não se torna vigente só por ter sido editada mais recentemente.
- **Tarefa (task)**: parte delimitada do trabalho, com um resultado observável e um responsável
  quando necessário.
- **Critério de aceite (criterion)**: condição que precisa ser demonstrada para considerar uma
  entrega concluída. A prova pode ser um teste, execução, inspeção visual, medição ou avaliação humana.
- **Dependência (dependency)**: trabalho que precisa terminar antes de outro poder avançar.
- **Ordem de execução (order)**: prioridade entre tarefas que já podem começar; não elimina dependências.
- **Evidência (evidence)**: resultado observado de um comando, interação, medição ou avaliação humana.
  Um teste preparado, mas não executado, ainda não é evidência de funcionamento.
- **Revisão (review)**: análise de alterações específicas em relação aos requisitos e padrões.
  Ler o código não demonstra, por si só, que o programa funciona.
- **Crítica (critique)**: exame da qualidade de um artefato ou experiência em relação à intenção,
  ao público, às referências e aos critérios do domínio. Produz achados e recomendações;
  não corrige o produto nem substitui a comprovação dos critérios de aceite.
- **Escada (ladder)**: sequência de degraus de `subir-regua`. Cada degrau tem uma banca e um
  critério; o seguinte só começa depois que o anterior cumpre o seu.
- **Degrau ou etapa (stage)**: ponto da escada em que se repete avaliar e corrigir até a
  banca inteira aprovar a mesma versão ou o limite de ciclos se esgotar.
- **Banca (panel)**: avaliadores de um degrau, de pelo menos duas famílias de modelo, que
  examinam a mesma versão sem ver o parecer uns dos outros.
- **Família (family)**: quem treinou o modelo, como Claude, GPT ou Gemini. O provedor que
  serve o modelo não muda a família.
- **Avaliação (evaluation)**: verificação independente dos critérios de aceite pelos métodos combinados.
- **Registro de decisões (decision log)**: arquivo do projeto com as decisões e seus motivos,
  as falhas, as tentativas que não deram certo e as pendências. É dele que outra sessão
  retoma o trabalho; substitui a especificação e a passagem de contexto.
- **Referência (reference)**: imagem, exemplo real, esboço ou exemplo de uso que mostra como
  o produto deve ser. As referências finais aprovadas são o alvo da implementação e da crítica.
- **Roteiro (storyboard)**: arquivo com os passos que `demonstrar` executa e grava, com as
  legendas e a narração de cada um, no formato do gravador em uso. Fica no projeto para
  regravar o vídeo quando o produto mudar.
- **Persona (persona)**: identidade própria dos agentes no GitHub, criada como um GitHub App.
  Commits e PRs saem em nome dela, e uma pessoa revisa pela própria conta.
- **Representante (representative)**: contexto separado que decide no lugar do usuário
  ausente, dentro do que ele já disse, e cuja decisão fica registrada com essa autoria.
- **Decisão (decision)**: escolha já estabelecida, com seu motivo e suas consequências.
- **Alinhamento assíncrono**: conversa em que o agente prepara perguntas em arquivo, as pessoas
  respondem quando puderem e o agente processa as respostas em outra rodada.
- **Rodada**: conjunto de perguntas que já podem ser respondidas com as decisões e os fatos
  disponíveis. Respostas novas podem liberar perguntas para a rodada seguinte.
- **Bloqueador do alinhamento**: escolha ou evidência importante que falta para alcançar o
  objetivo da conversa. Não é qualquer detalhe que ainda poderia ser discutido.
- **Alinhamento suficiente**: estado em que os pontos importantes para o objetivo foram
  resolvidos e as pendências têm encaminhamento explícito. Não equivale a aprovar implementação.
- **Reconciliação (reconcile)**: comparação entre requisitos, documentos, implementação e evidências
  para distinguir o que está pronto, parcial, ausente, desatualizado ou ainda desconhecido.
- **Conselho (council)**: consulta a especialistas independentes para reunir recomendações,
  divergências e lacunas. Seu poder de aprovação depende das regras explícitas do projeto.
- **Protótipo (prototype)**: experimento para esclarecer uma ideia ou comportamento. Pode usar
  dados fictícios e não comprova que a versão de produção já funciona.
- **Base de referência (baseline)**: versão identificada usada para comparar resultados, como
  um protótipo aprovado ou uma medição anterior.
- **Ambiente (environment)**: contexto em que o programa roda, como a máquina local ou produção.
  Um resultado local não comprova automaticamente o mesmo comportamento em produção.
- **Diff**: conjunto de diferenças entre versões de arquivos.
- **Commit**: registro de uma versão no Git. Não significa que ela foi publicada ou colocada em produção.
- **Branch**: linha de trabalho no Git em que alterações podem ser preparadas antes da integração.
- **Worktree**: diretório de trabalho adicional do mesmo repositório Git, usado para manter
  alterações separadas em outra branch.
- **Objetivo de execução (goal)**: instrução com resultado esperado, escopo e condição de
  conclusão, preparada por `escrever-objetivo` para orientar uma execução autônoma.
- **Provedor (provider)**: ferramenta ou serviço que disponibiliza o modelo e os recursos
  de execução do agente.
- **Veredito**: resultado de uma avaliação. `PASS` significa aprovado; `FAIL`, reprovado;
  `UNPROVED`, sem prova suficiente. O token é preservado e a justificativa fica em português.
- **Heurística de usabilidade (usability heuristic)**: princípio geral usado para inspecionar
  uma interface, como as 10 heurísticas de Nielsen. Uma violação aparente indica um problema
  provável, não um problema confirmado com usuários.
- **Percurso cognitivo (cognitive walkthrough)**: inspeção que percorre uma tarefa passo a passo
  e pergunta se a pessoa entenderá o que fazer, encontrará a ação e perceberá o progresso.
- **Severidade (severity)**: nota de 0 a 4 dada a um problema de uso, combinando frequência,
  impacto e persistência. Não mede o esforço da correção.
- **Efeito do avaliador (evaluator effect)**: tendência de avaliadores diferentes encontrarem
  problemas diferentes na mesma interface. Por isso um achado relatado por uma só pessoa
  não é descartado por falta de concordância.

Se uma área do projeto usar um termo com significado próprio, registre esse contexto na
definição. Não misture sentidos diferentes nem substitua uma escolha aprovada por uma preferência
de tradução. Acrescente termos conforme forem úteis às conversas, sem tentar catalogar todo o setor.

