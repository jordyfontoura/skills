<p align="center">
  <img src="docs/assets/banner.svg" alt="skills, por Jordy Fontoura: para engenharia com agentes de código, em português" width="100%">
</p>

# Mais controle sobre o trabalho dos seus agentes

Skills em português para alinhar decisões, mostrar antes de construir e avaliar o que foi
feito. Para Claude Code e Codex, com 22 skills que você pode usar ou adaptar.

As skills dizem o que você espera e onde ficam os limites; não ensinam ao modelo o que ele
já sabe fazer. Um produto novo passa por definição, referências e protótipo aprovados por
você, em vez de uma especificação. Veja o
[fluxo, sua base e seus limites](docs/HARNESS.md#fluxo-de-trabalho).

**[Instalar](#instalar) · [Experimentar uma skill](#primeiro-uso) · [Ver exemplos](docs/EXAMPLES.md)**

## Quando usar

- **Quer ver a abordagem antes de alterar?** `propor` orienta o agente a apresentar uma proposta e esperar seu aceite.
- **Vai criar um produto do zero?** `conceber` mostra definição, referências e protótipo antes de construir, com sua aprovação a cada etapa.
- **Precisa avaliar uma entrega?** `criticar` dá nota com evidências; com `subir-regua`, uma banca de modelos de famílias diferentes precisa aprovar.
- **Vai se ausentar?** `representante` resolve as escolhas que caberiam a você e registra cada uma; `andamento` resume o estado quando você voltar.

É tudo Markdown, sem serviço em segundo plano. As skills não instalam hooks, não trocam o
modelo da conversa nem autorizam delegação por conta própria. Seus testes continuam necessários.

A [biblioteca de referências](knowledge/README.md) reúne conhecimento de UI e acessibilidade
para consulta conforme a tarefa. As fontes ficam fora das skills; as cópias avulsas incluem
automaticamente os guias necessários, sem depender do caminho deste repositório.
Consulte as [fontes e inspirações do harness](knowledge/references.md) para conferir sua origem.

## Instalar

Escolha uma rota por agente: instalar o plugin e copiar as skills ao mesmo tempo faz cada
skill aparecer duas vezes.

### Claude Code

```bash
claude plugin marketplace add jordyfontoura/skills
claude plugin install jordyfontoura-skills@jordyfontoura
```

Para conferir, digite `/jordyfontoura-skills:` numa sessão ou rode `claude plugin list`.

### Codex

```bash
codex plugin marketplace add jordyfontoura/skills
codex plugin add jordyfontoura-skills@jordyfontoura
```

Abra uma sessão nova e digite `$` para ver as skills.

Instalação local testada em 01/11/2026 com Claude Code 2.1.314 e Codex 0.166.0.
Prefere adaptar os arquivos? Use a [cópia editável](docs/ADOPTING.md#cópia-manual).

### CLI por projeto

O [CLI `@jordyfontoura/skills`](cli/README.md) recomenda e instala cópias editáveis por
projeto, incluindo configuração de modelos e biblioteca compartilhada.
Requer Node.js 22 ou superior e npm:

```bash
npx @jordyfontoura/skills init
```

O guia também explica como experimentar o código local.

## Primeiro uso

Num repositório seu, descreva uma mudança e peça a abordagem antes de qualquer alteração.
`propor` orienta o agente a investigar por leitura, apresentar a proposta e aguardar.

**Claude Code**
```text
/jordyfontoura-skills:propor Quero exportar os resultados filtrados em CSV, com as mesmas colunas da tabela. Mostre a abordagem antes de alterar arquivos.
```

**Codex**
```text
$jordyfontoura-skills:propor Quero exportar os resultados filtrados em CSV, com as mesmas colunas da tabela. Mostre a abordagem antes de alterar arquivos.
```

Com seu "pode fazer", o agente executa a proposta e relata as verificações. Para tirar um
produto do zero, comece por `conceber`. Para outras situações, veja
[quando usar cada skill e um pedido pronto para copiar](docs/EXAMPLES.md).

## Como chamar as skills

| Agente | Forma |
| --- | --- |
| Claude Code | `/jordyfontoura-skills:<skill>`. O nome curto, como `/propor`, funciona quando não há outro comando com o mesmo nome. |
| Codex | `$jordyfontoura-skills:<skill>` ou selecione a skill na lista de `$`. |
| Qualquer um | Peça em linguagem natural. O agente pode escolher pela descrição, mas isso não é garantido. |

Os comandos, as instruções e as respostas ficam em português. Até a versão 0.1.0 os comandos
ficavam em inglês; a correspondência entre os nomes está no [CHANGELOG](CHANGELOG.md).

## Explorar as skills

Escolha pela situação no [guia de exemplos](docs/EXAMPLES.md) ou consulte o catálogo abaixo.

<details>
<summary>Ver as 22 skills</summary>

### Entender e decidir

| Skill | Use para |
| --- | --- |
| `propor` | Avaliar uma abordagem antes de autorizar alterações. |
| `entrevistar` | Resolver escolhas abertas pela conversa. |
| `esclarecer` | Retomar uma explicação que ficou confusa. |
| `pesquisar` | Buscar fontes na internet para fundamentar uma conclusão. |
| `consultar` | Localizar e aplicar os guias pertinentes da biblioteca de conhecimento. |

### Criar um produto

| Skill | Use para |
| --- | --- |
| `conceber` | Criar um produto por definição, referências, protótipo e objetivo, aprovando cada etapa. |
| `prototipar` | Experimentar uma interação antes da implementação completa. |
| `demonstrar` | Gravar um vídeo que ensina uma tarefa ou mostra o que mudou numa entrega, para um cliente ou um PR. |
| `usar-persona` | Abrir PRs em nome dos seus agentes, para você revisar e aprovar no GitHub. |
| `escrever-objetivo` | Preparar uma instrução de execução com limites, provas e avaliação proporcional ao risco. |

### Avaliar e melhorar

| Skill | Use para |
| --- | --- |
| `criticar` | Receber uma crítica especializada de um artefato ou experiência, com nota. |
| `subir-regua` | Melhorar em degraus, com uma banca de famílias diferentes aprovando cada um. |

### Acompanhar e dividir o trabalho

| Skill | Use para |
| --- | --- |
| `andamento` | Consultar andamento, pendências e bloqueios. |
| `delegar` | Dividir trabalho autorizado e conferir o retorno. |
| `revezar` | Distribuir o trabalho entre modelos conforme o uso restante de cada plano. |
| `aproveitar` | Gastar sozinho o uso disponível dos planos melhorando o projeto, sem consultar você. |
| `representante` | Deixar alguém decidir por você enquanto está ausente, com registro. |
| `gerente` | Fazer em rodadas o que você faria no T3 Code: CI, merges, aprovações e tarefas já definidas, deixando com você as decisões de produto. |

### Escrever e cuidar das ferramentas

| Skill | Use para |
| --- | --- |
| `escrever-claro` | Explicar um assunto pelo padrão de explicação clara, em qualquer meio. |
| `redigir` | Redigir e revisar textos, preservando fatos e voz. |
| `retrospectiva` | Montar um relatório HTML visual do trabalho com agentes: tempo, tokens, modelos, custo e erros. |
| `atualizar-harness` | Atualizar skills copiadas preservando adaptações locais. |

O nome interno da coleção é harness; daí os nomes das skills de manutenção.

</details>

## Como o autor usa

As avaliações finais combinam provas executáveis e crítica focada quando há julgamento.
A escada de `subir-regua` só entra quando solicitada. Notas não compensam bloqueadores,
e sugestões opcionais não reiniciam automaticamente a entrega.

O [protocolo de avaliações](evals/README.md) compara a versão anterior, a candidata e a
execução sem skills. A matriz real de agentes permanece pendente: a revisão técnica e os
testes do ferramental não demonstram ganho comportamental.

### Catálogo e avaliações

![Distribuição dos cenários de avaliação](docs/assets/eval-coverage.svg)

O retrato estrutural é gerado por `python scripts/render_project_metrics.py`, a partir das
fontes em `skills/` e `evals/cases.json`. Os [dados](docs/data/project-metrics.json) registram
a revisão consultada. Contagens de cenários representam cobertura planejada, não execuções
aprovadas. Desenvolvimento e reserva são conjuntos separados; a reserva pública é procedural.

### Histórico de uso

Frequência relativa atualizada até 17/12/2026, às 09h14 (São Paulo), com 1.571 ocorrências
identificadas: 608 pedidos do usuário e 963 declarações dos agentes. A atualização acrescenta
57 ocorrências à auditoria de 12/12, após examinar mais 2.743 mensagens.
Pedidos e declarações podem se sobrepor e não comprovam execução. Esses totais históricos
incluem skills removidas; os gráficos mostram somente as skills do catálogo atual.
Veja os [critérios e limites da contagem](docs/assets/README.md).

<picture>
  <source media="(max-width: 600px)" srcset="docs/assets/skill-usage-mobile.svg">
  <img src="docs/assets/skill-usage.svg" alt="Dois rankings de frequência relativa, sem contagens: pedidos diretos do usuário e uso declarado pelo agente." width="100%">
</picture>

## Para ir além

- **Exemplos:** [quando e como usar cada skill](docs/EXAMPLES.md).
- **Modelos:** o [guia de modelos](knowledge/agents/model-selection.md) diz para que serve cada um, quanto custa por ponto de inteligência e qual usar por tipo de trabalho.
- **Uso pelas instruções do projeto:** acrescente o [bloco para AGENTS.md ou CLAUDE.md](docs/ADOPTING.md#bloco-para-agentsmd-ou-claudemd).
- **Referência e manutenção:** [HARNESS.md](docs/HARNESS.md) e [guia de adoção](docs/ADOPTING.md), incluindo custo de contexto e cópia editável.

## Atualizar

Leia o [CHANGELOG](CHANGELOG.md) antes de atualizar.

- **Claude Code:** a atualização automática de marketplaces de terceiros vem desligada. Ligue em `/plugin` ou rode `claude plugin marketplace update jordyfontoura` e depois `claude plugin update jordyfontoura-skills@jordyfontoura`.
- **Codex:** rode `codex plugin marketplace upgrade`. Se a versão instalada não mudar, rode de novo `codex plugin add jordyfontoura-skills@jordyfontoura`.
- **Cópia editável:** peça ao agente `atualizar-harness`.

`main` é o canal estável; `nightly` reúne novidades em avaliação. Para experimentar com uma
cópia editável, peça `atualizar-harness` indicando a branch `nightly`. O canal escolhido fica
registrado para as próximas atualizações. Uma tag fixa uma versão específica. Veja o
[guia de adoção](docs/ADOPTING.md#cópia-manual) e o [fluxo de contribuição](CONTRIBUTING.md#branches-e-canais).

## Contribuir, créditos e licença

Criado por [Jordy Fontoura](https://github.com/jordyfontoura). PRs são bem-vindos:
leia o [CONTRIBUTING](CONTRIBUTING.md) e o [SECURITY](SECURITY.md).

Inspirado em [mattpocock/skills](https://github.com/mattpocock/skills),
[pstack](https://github.com/cursor/plugins/tree/main/pstack),
[Superpowers](https://github.com/obra/superpowers) e
[anthropics/skills](https://github.com/anthropics/skills).
Créditos e avisos de licença em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

[Apache-2.0](LICENSE). O retrato do banner não faz parte dessa licença;
veja os [direitos do retrato](THIRD_PARTY_NOTICES.md#retrato-do-autor).
