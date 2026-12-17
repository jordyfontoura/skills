# Seleção de modelos

- **Tipo:** guia de escolha; apoia `delegar`, `subir-regua`, `representante`,
  `revezar` e `aproveitar`.
- **Aplicabilidade:** consultas e delegações autorizadas. Não autoriza delegar e não troca o
  modelo da conversa aberta.
- **Origem e revisão:** números lidos no [Artificial Analysis](https://artificialanalysis.ai/)
  em 12/12/2026. As recomendações são a leitura desses números pelo mantenedor, sem
  comparação em execuções equivalentes neste harness.
- **Limites:** o índice mede tarefas do site, não as suas. Preço de API não é a cota de uma
  assinatura. Os IDs são os do T3 Code usado pelo mantenedor; confira na ferramenta real se
  o modelo e o esforço existem antes de pedir.

A escolha explícita do pedido vem primeiro; depois, as instruções do projeto; por fim, este
guia. Sem um modelo que possa executar, relate a falta: não invente um substituto nem
apresente o modelo herdado como o pedido.

## Como ler os números

- **Índice:** Intelligence Index do site, de 0 a 100. Junta nove avaliações de trabalho de
  escritório, código, ciência e conhecimento geral.
- **Custo por tarefa:** dólares que uma tarefa do índice custa pela API, no esforço máximo.
  O site só publica esse valor no esforço máximo.
- **Custo por ponto:** custo por tarefa dividido pelo índice. Quanto menor, mais
  inteligência por dólar.
- **Minutos por tarefa:** tempo de uma tarefa do índice. Serve de pista do consumo nos
  esforços em que não há custo publicado.

## Modelos

Valores no esforço máximo de cada modelo. Terminal é o Terminal-Bench 4.1, de trabalho em
linha de comando.

| Modelo | Provedor | Índice | Custo por tarefa | Custo por ponto | Min por tarefa | Terminal |
| --- | --- | --- | --- | --- | --- | --- |
| claude-fable-5-2 | claudeAgent | 65 | US$ 26,54 | 0,41 | 42,1 | 61,6% |
| gpt-6.2-astra ¹ | codex | 64 | US$ 6,13 | 0,10 | 12,5 | 63,6% |
| gemini-4-neon | antigravity | 62 | US$ 6,44 | 0,10 | 20,7 | 65,2% |
| gemini-4-carbon | antigravity | 60 | US$ 7,76 | 0,13 | 25,6 | 66,2% |
| claude-opus-5-5 | claudeAgent | 59 | US$ 10,04 | 0,17 | 24,8 | 59,1% |
| gpt-6.2-sol | codex | 57 | US$ 1,01 | 0,02 | 12,2 | 60,1% |
| claude-sonnet-5-5 | claudeAgent | 55 | US$ 10,02 | 0,18 | 32,4 | 65,2% |
| gemini-4-hydrogen | antigravity | 54 | US$ 3,16 | 0,06 | 13,6 | 55,1% |
| gpt-6.1-terra | codex | 51 | US$ 0,96 | 0,02 | 16,1 | 56,6% |
| claude-haiku-5-5 | claudeAgent | 37 | US$ 1,87 | 0,05 | 14,6 | 33,3% |
| gpt-6-luna | codex | 28 | US$ 0,20 | 0,01 | 8,4 | 12,6% |

¹ O site mede o GPT-6.3 Astra; o ID disponível aqui é o 6.2. Trate o número como aproximação.

## Índice por esforço

O esforço muda mais o resultado do que a troca entre modelos vizinhos. `-` indica esforço
que o modelo não oferece.

| Modelo | low | medium | high | xhigh | max |
| --- | --- | --- | --- | --- | --- |
| claude-fable-5-2 | 54 | 56 | 62 | 62 | 65 |
| gpt-6.2-astra ¹ | 43 | 57 | 61 | 62 | 64 |
| gemini-4-neon | 44 | 55 | 60 | 62 | - |
| gemini-4-carbon | 54 | 58 | 60 | - | - |
| claude-opus-5-5 | 35 | 48 | 52 | 58 | 59 |
| gpt-6.2-sol | 41 | 52 | 55 | 56 | 57 |
| claude-sonnet-5-5 | 26 | 31 | 41 | 50 | 55 |
| gemini-4-hydrogen | 27 | 41 | 51 | 54 | - |
| gpt-6.1-terra | 29 | 38 | 43 | 45 | 51 |
| claude-haiku-5-5 | 19 | 25 | 30 | 35 | 37 |
| gpt-6-luna | 10 | 18 | 21 | 23 | 28 |

## Para que serve cada um

- **claude-fable-5-2:** o maior índice e o mais caro, quatro vezes o custo do Astra. Reserve
  para a decisão mais difícil, a arquitetura e a última avaliação. Em `medium` já entrega 56.
- **gpt-6.2-astra:** quase o mesmo índice do Fable por um quarto do custo, e o mais rápido da
  faixa alta: 57 em `medium`, com 2,2 minutos por tarefa. Primeira escolha para raciocínio
  difícil quando o custo importa.
- **gemini-4-neon:** terceira família na faixa alta, com custo próximo ao do Astra e o melhor
  resultado em terminal entre os três. Bom avaliador independente e bom executor de código.
- **gemini-4-carbon:** o melhor em terminal, mas lento, com 25,6 minutos por tarefa. Vale
  para execução longa sem pressa.
- **claude-opus-5-5:** rende de `high` para cima; em `low` cai para 35. Use para orquestrar,
  revisar e decidir, nunca em esforço baixo.
- **gpt-6.2-sol:** o melhor custo por ponto acima de 50: índice 57 por US$ 1,01. Padrão para
  implementação delimitada.
- **claude-sonnet-5-5:** forte em terminal no esforço alto, mas custa o mesmo que o Opus no
  máximo e despenca em `low` e `medium`. Use em `high` ou mais, ou prefira o Sol.
- **gemini-4-hydrogen:** rápido e barato em `high` e `xhigh`; em `low` cai para 27.
- **gpt-6.1-terra:** degrau intermediário barato. Abaixo de `high` perde para o Sol em `low`.
- **claude-haiku-5-5:** o mais rápido. Busca, extração, volume e primeira triagem.
- **gpt-6-luna:** o mais barato. Só para edição mecânica conferível contra a fonte.

## Faixas de inteligência

Modelos e esforços da mesma faixa são trocáveis entre si sem grande perda. É a base de
`revezar` e de `aproveitar`.

| Faixa | Índice | Opções |
| --- | --- | --- |
| A | 60 ou mais | fable `high`; astra `high`; neon `high`; carbon `high` |
| B | 50 a 59 | fable `low` ou `medium`; astra `medium`; neon `medium`; opus `high` ou `xhigh`; sol `medium` ou `high`; hydrogen `high` ou `xhigh`; sonnet `xhigh`; carbon `low` |
| C | 35 a 49 | opus `medium`; astra `low`; neon `low`; sol `low`; sonnet `high`; terra `medium` ou `high`; hydrogen `medium`; haiku `xhigh` |
| D | abaixo de 35 | haiku até `high`; luna; terra `low`; sonnet `low` ou `medium`; hydrogen `low` |

## Por tipo de trabalho

Ponto de partida quando o pedido não escolhe. A segunda coluna dá a troca por outra família.

| Trabalho | Primeira escolha | Outra família |
| --- | --- | --- |
| Edição mecânica, extração, busca | gpt-6-luna `high` | claude-haiku-5-5 `medium` |
| Implementação delimitada | gpt-6.2-sol `medium` | gemini-4-hydrogen `high`; claude-sonnet-5-5 `xhigh` |
| Diagnóstico difícil, arquitetura | gpt-6.2-astra `high` | claude-fable-5-2 `high`; gemini-4-neon `high` |
| Orquestrar e integrar | claude-opus-5-5 `high` | gpt-6.2-astra `medium` |
| Avaliar ou criticar | família diferente de quem produziu, na faixa B ou acima | |
| Decidir no lugar do usuário ausente | claude-opus-5-5 `high` | gpt-6.2-sol `high` |

Resultado ruim não autoriza trocar de modelo por conta própria; indisponibilidade, sim,
dentro da mesma faixa e com aviso.

## Escada de `subir-regua`

Sequência escolhida pelo usuário, não uma classificação medida. As linhas da mesma etapa
formam a banca: todos avaliam a mesma versão e a régua só sobe quando todos aprovam. Cada
banca tem avaliadores de pelo menos duas famílias. O limite é de 3 ciclos por etapa, salvo
outro no pedido.

| Etapa | Família | Provedor | Modelo | Esforço |
| --- | --- | --- | --- | --- |
| 1 | gpt | codex | gpt-6-luna | xhigh |
| 1 | claude | claudeAgent | claude-haiku-5-5 | xhigh |
| 2 | gpt | codex | gpt-6.1-terra | low |
| 2 | claude | claudeAgent | claude-sonnet-5-5 | low |
| 3 | gpt | codex | gpt-6.2-sol | medium |
| 3 | claude | claudeAgent | claude-opus-5-5 | medium |
| 3 | gemini | antigravity | gemini-4-hydrogen | low |
| 4 | gpt | codex | gpt-6.2-astra | low |
| 4 | claude | claudeAgent | claude-fable-5-2 | medium |
| 4 | gemini | antigravity | gemini-4-neon | medium |

Sem um avaliador, a etapa roda se os demais ainda cobrirem duas famílias, e o relato
registra a falta; abaixo disso, a etapa fica pendente. Não troque avaliadores, não pule nem
encurte a escada.
