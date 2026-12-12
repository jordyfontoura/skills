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

Leve a dúvida a um contexto novo, com `delegar`, no papel `representative` e com o perfil
de mesmo nome do guia de modelos. Entregue a pergunta, as opções com custos e
consequências, as evidências e o que o usuário já decidiu ou preferiu, com a origem de cada
coisa. Não entregue a resposta que você prefere.

O representante escolhe a opção mais sustentada pelas prioridades do usuário. Se as
evidências não separarem as opções, escolhe a mais barata de reverter. Ele só lê: não
edita, não executa e não delega.

Sem um contexto separado disponível, não faça o papel você mesmo. Registre a escolha como
pendente e continue o que não depende dela.

## O que espera o usuário

O representante não decide, e você não executa por conta dele:

- ações irreversíveis ou externas, como publicar, apagar, gastar, enviar mensagens ou
  integrar e publicar código sem autorização anterior;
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
