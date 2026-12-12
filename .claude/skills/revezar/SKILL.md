---
name: revezar
description: Distribui o trabalho pedido entre modelos de provedores diferentes conforme o uso restante de cada plano, mantendo cada um perto do ritmo uniforme da sua janela e escolhendo, na mesma faixa de inteligência, o que tem mais folga. Use quando o usuário pedir `revezar` junto de um trabalho. Autoriza delegar esse trabalho; não troca o modelo da conversa aberta.
license: Apache-2.0
---

# Revezar modelos

O usuário ativa este modo com um pedido como "vamos fazer isso, e vamos usar `$revezar`".
O objetivo é não esgotar um plano enquanto os outros sobram, perdendo o mínimo de
inteligência. Invocar a skill autoriza delegar, com `delegar`, as partes do trabalho pedido
aos modelos escolhidos. Não autoriza outras delegações, gastos fora dos planos nem mudanças
fora do pedido.

## Medir o uso

Para cada provedor, obtenha o percentual já usado, quando a janela renova e quanto ela
dura. Um provedor pode ter mais de uma janela, como a de cinco horas e a semanal.

- **Codex:** o registro mais recente de `rate_limits` nas sessões em `~/.codex/sessions`
  traz `used_percent`, `window_minutes` e `resets_at`.
- **Claude Code e Antigravity:** peça ao usuário os valores que a tela de uso mostra
  (`/usage` no Claude Code), uma vez, no início.

Não leia credenciais nem consulte a conta do usuário por conta própria. Um provedor sem
número fica como desconhecido: diga isso e não o trate como folgado nem como esgotado.

## Calcular a folga

O ritmo uniforme é gastar a janela por igual: passada uma fração do tempo, a mesma fração
do plano deveria ter sido usada.

```text
esperado = tempo decorrido da janela / duração da janela
folga    = esperado - usado
```

Com 3 dos 7 dias decorridos, o esperado é 43%. Um plano em 30% tem 13 pontos de folga; um
em 60% está 17 pontos adiantado. Havendo mais de uma janela, vale a de menor folga.

## Escolher

Use as faixas do [guia de seleção de modelos](../../../knowledge/agents/model-selection.md).

1. Para cada parte do trabalho, defina a faixa de inteligência de que ela precisa.
2. Entre as opções dessa faixa, escolha a do provedor com mais folga. No empate, a de menor
   custo por ponto.
3. Se todos os provedores da faixa estiverem adiantados, desça uma faixa só nas partes em
   que o erro é barato e conferível. Decisão, arquitetura e avaliação não descem: mantenha
   a faixa, use o menos adiantado e avise.
4. Um provedor perto do limite fica reservado para o que só ele faz.

A escolha explícita do usuário prevalece sobre o rodízio. A banca de `subir-regua` não muda:
ela depende de famílias diferentes, não de folga. Quem avalia continua sendo de família
diferente de quem produziu.

O modelo da conversa aberta não troca. Se o provedor dela for o mais adiantado, delegue
mais e mantenha a conversa na coordenação; diga ao usuário quando valer a pena ele mesmo
trocar.

## Acompanhar

Meça de novo antes de cada novo lote de delegações e quando um limite for atingido. Um
limite atingido no meio do trabalho vira troca dentro da mesma faixa, com aviso, e a parte
interrompida continua de onde parou.

No começo e no fim, mostre por provedor: usado, esperado, folga e o que foi para cada
modelo. Diga o que ficou desconhecido e onde a faixa desceu.
