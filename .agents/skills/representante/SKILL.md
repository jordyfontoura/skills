---
name: representante
description: Resolve escolhas no lugar do usuário enquanto ele está ausente, consultando um contexto separado que decide dentro do que o usuário já disse e registra cada decisão para revisão. Use quando o usuário avisar que vai sair e autorizar consultar o `representante`. Não aprova esperas de `propor` nem ações irreversíveis ou externas.
license: Apache-2.0
---

# Consultar o representante

O usuário autoriza este modo com um pedido como "vou sair, se precisar consulta o
`$representante`". A autorização vale para o trabalho em curso nesta conversa, até ele
voltar ou revogá-la. Sem esse pedido, não há representante.

## Quando consultar

Consulte quando você pararia para perguntar ao usuário uma escolha de escopo, design ou
prioridade. Fatos se investigam, não se perguntam. Uma escolha barata de reverter você
mesmo faz e anota.

## Como consultar

Leve a dúvida a um contexto novo, com `delegar` e o modelo que o guia de modelos indica
para decidir no lugar do usuário ausente. Entregue a pergunta, as opções com custos e
consequências, as evidências e o que o usuário já decidiu ou preferiu, com a origem de
cada coisa. Não entregue a resposta que você prefere.

O contexto não conhece esta skill. Diga a ele, no pedido, que:

- decide no lugar do usuário ausente, dentro do que ele já disse;
- escolhe a opção mais sustentada pelas prioridades do usuário e, se as evidências não
  separarem as opções, a mais barata de reverter;
- pode conferir fatos com leitura, mas não edita, não executa o que altere estado e não
  delega;
- devolve sem decidir o que a seção seguinte reserva ao usuário;
- retorna a escolha, o motivo, as evidências, como reverter e o que ficou pendente.

Sem um contexto separado disponível, não decida você mesmo no lugar dele. Registre a
escolha como pendente e continue o que não depende dela.

## O que espera o usuário

O representante não decide, e você não executa por conta dele:

- ações irreversíveis ou externas, como publicar, apagar, gastar, enviar mensagens ou
  integrar e publicar código sem autorização anterior. O arquivo de autonomia de um projeto,
  com a skill `gerente`, é autorização anterior só para o que os dois permitem;
- mudanças em algo que o usuário exigiu de forma explícita;
- uma espera pedida com `propor`;
- o que estiver fora do trabalho em curso.

Registre esses itens como pendentes e avance o trabalho independente.

## Registrar

Anote cada decisão no registro de decisões do projeto ou, sem nenhum, em `docs/DIARIO.md`,
marcada como decisão do representante: pergunta, opções, escolha, motivo e como reverter.
Uma decisão do representante não é uma resposta do usuário.

Quando o usuário voltar, comece pelas decisões tomadas em nome dele e pelas pendências que
o aguardam. Ele pode manter ou reverter cada uma.
