---
name: retrospectiva
description: Monta um relatório HTML visual sobre o trabalho com agentes no projeto, medido no histórico de conversas, com onde o tempo foi, tokens, modelos, custo, ferramentas, erros e skills, e uma leitura clara do que os dados mostram. Use quando pedirem uma retrospectiva, dados de observabilidade ou um balanço de tempo, custo ou uso de modelos. Não propõe nem aplica mudanças por si.
license: Apache-2.0
---

# Retrospectiva do trabalho com agentes

Mostre, com dados medidos, como foi o trabalho com os agentes neste projeto: em que o tempo
foi gasto, quantos tokens cada modelo processou, quanto custou e onde houve erro ou
repetição. O resultado é um relatório HTML que o usuário lê sem precisar da conversa.

## Medir

Invocar esta skill autoriza ler os registros locais de conversas deste projeto, no período
pedido; sem pedido, 30 dias. Não leia conversas de outros projetos, segredos nem arquivos
`.env`. O coletor [history.py](history.py) acompanha esta skill e usa só a biblioteca padrão
do Python 3.11+:

```text
python <pasta desta skill>/history.py collect --project . --days 30 --data <dados.json>
```

Ele lê as conversas do Claude Code e do Codex cujo diretório de trabalho é o projeto ou um
worktree dele; `--worktree` inclui worktrees já removidos. Grave os dados e o relatório fora
do versionamento.

Todo número do relatório vem dos dados coletados ou de um comando citado. Sem Python ou sem
registros de um agente suportado, diga o que faltou; não estime.

## Ler os dados

O relatório já traz os gráficos e as tabelas. Sua parte é a leitura: o que chama atenção
nos números e o que eles não permitem afirmar. Escreva-a pelo padrão de `escrever-claro`,
para quem não viu os dados.

Cada destaque cita o número medido e de onde ele vem. Quando o número não se explica
sozinho, abra o trecho necessário da conversa, pelo caminho em `path`. Diferencie o que o
registro mostra do que é hipótese: uma skill presente numa conversa cara não demonstra que
ela causou o gasto. Não copie trechos privados das conversas além do necessário para
identificar o caso.

```json
{
  "summary": "O principal, em uma ou duas frases.",
  "highlights": [{"title": "Destaque", "text": "O que o número mostra", "source": "Seção, conversa ou comando"}],
  "unknowns": ["O que os dados não mostram."]
}
```

## Entregar

```text
python <pasta desta skill>/history.py render --data <dados.json> --notes <leitura.json> --out <relatorio.html>
```

Abra o relatório e confira os gráficos e os números da leitura contra os dados antes de
entregar. Na conversa, informe o caminho, o período, as fontes lidas e os destaques em
poucas linhas.

O relatório descreve; não recomenda. Se o usuário pedir melhorias, proponha na conversa só
o que um destaque sustenta e aguarde a escolha dele antes de alterar instruções ou skills.
