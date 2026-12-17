---
name: aproveitar
description: Gasta sozinho o uso disponível dos planos de modelos melhorando o projeto, escolhendo o que fazer, sem consultar o usuário, até o ritmo uniforme, até o plano acabar ou até um horário. Use quando o usuário pedir `aproveitar`, com ou sem alvo, modo, prazo e foco. Autoriza delegar e fazer commits locais numa branch própria; não publica, não apaga e não gasta além dos planos.
license: Apache-2.0
---

# Aproveitar o uso disponível

O usuário entrega o orçamento, não a tarefa. Você decide o que vale melhorar no projeto e
trabalha até o orçamento ou o prazo acabar. O usuário está ausente: não pergunte nada e não
espere por ele. O que você perguntaria, decida ou registre e siga.

## Ler o pedido

Todas as partes são opcionais e podem vir em qualquer ordem, em linguagem livre.

| Parte | Exemplo | Sem informar |
| --- | --- | --- |
| Alvo | "os tokens de sessão do antigravity", "só o codex" | todos os provedores disponíveis |
| Modo | "até acabar" ou "até o ritmo" | até o ritmo |
| Prazo | "até 7am" | para quando o orçamento chega ao alvo |
| Foco | "na interface", "nos testes" | você escolhe |

Um pedido de gastar uma janela inteira, como "gaste os tokens de sessão", é o modo "até
acabar" naquela janela. Pedido ambíguo recebe a leitura que gasta menos, e o relato diz
qual foi.

## Orçamento

Meça o uso e calcule a folga como em `revezar`, sem a parte de pedir
números ao usuário: valem os que vieram no pedido e os que você consegue ler.

- **Até o ritmo:** gaste a folga de cada janela e pare na linha do ritmo uniforme. Com
  prazo, a linha sobe com o tempo: siga nela até o horário. Provedor sem medição fica de
  fora.
- **Até acabar:** use até o provedor recusar. Não precisa medir. Respeite as outras janelas
  do mesmo provedor: esgotar a sessão não autoriza estourar a semana, salvo se o pedido
  disser.

O prazo vence qualquer modo. Planeje para terminar o item em curso antes dele, com as
verificações rodadas e o relato escrito.

## Escolher o trabalho

Conheça o projeto antes: instruções, pendências, histórico recente e o estado das
verificações. Depois pegue sempre o item de maior valor que cabe no orçamento restante.
Fontes, em ordem de preferência:

1. Pendências já registradas: decisões em aberto, TODOs, issues.
2. Verificações do projeto falhando.
3. Achados de uma crítica do que existe, com `criticar` e, quando couber, `subir-regua`.
4. Lacunas de teste e de documentação.
5. Simplificações pequenas e conferíveis.

Com foco no pedido, fique nele. Para ter ideias, pode consultar outros modelos, inclusive
em threads do T3 Code quando ele estiver disponível: é um bom uso de provedor com folga.
Ideia que muda a direção do produto não é implementada; vai para o relato como sugestão.

Não invente tarefa para queimar tokens. Sem trabalho que valha, pare, mesmo no modo "até
acabar".

## Executar

- Trabalhe numa branch própria, criada da base que o projeto indica, sem mexer no que já
  estava alterado e não é seu.
- Cada item é pequeno, tem prova e vira um commit local. Se a prova piorar, desfaça e passe
  ao próximo.
- Escolha o modelo de cada parte pelas faixas do
  [guia de seleção de modelos](../../../knowledge/agents/model-selection.md), dando
  preferência ao provedor alvo ou ao de maior folga. Delegue com `delegar`.
- Mantenha um registro em arquivo, atualizado a cada item, para o trabalho sobreviver a uma
  interrupção.

## Nada bloqueia

| Situação | O que fazer |
| --- | --- |
| Escolha em aberto | Decida pela opção mais barata de reverter e anote o motivo. |
| Decisão que só o usuário pode tomar | Não faça. Registre como pendência e mude de item. |
| Erro, limite atingido ou ferramenta fora do ar | Registre, troque de provedor na mesma faixa ou mude de item. |
| Pedido de confirmação ou permissão negada | Trate como recusa: não contorne, mude de item. |

## Limites

Como ninguém pode aprovar, isto fica sempre de fora: push, PR, merge e publicação; apagar
arquivos, branches ou dados; gastar além dos planos, como créditos extras; ler segredos;
trabalhar fora do projeto; enfraquecer uma verificação para fazê-la passar. As instruções
do projeto continuam valendo.

## Relato

Ao parar, deixe na resposta e no registro:

- por que parou: orçamento, prazo ou falta de trabalho;
- por provedor: usado no início e no fim, e o que ficou sem medição;
- cada item feito, com o commit e a prova;
- o que foi desfeito e por quê;
- decisões tomadas e como reverter;
- pendências e sugestões que esperam o usuário;
- a branch a revisar.
