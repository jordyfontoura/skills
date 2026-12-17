---
name: conceber
description: Conduz a criação de um produto ou funcionalidade substancial mostrando antes de construir. Passa por definição, referências, protótipo, referências finais e um objetivo que implementa e critica até o fim; cada etapa só começa com a aprovação da anterior. Use quando o usuário pedir `conceber` ou quiser tirar uma ideia do zero. Trabalho pequeno ou já definido dispensa este fluxo.
license: Apache-2.0
---

# Conceber um produto

Este fluxo troca descrever por mostrar. Cada etapa produz algo que o usuário vê, usa e
aprova, e esse artefato é a entrada da etapa seguinte. Não escreva uma especificação: a
definição, as referências e o protótipo aprovados são o combinado.

O usuário decide nas cinco primeiras etapas. Ao terminar cada uma, mostre o resultado, peça
a aprovação e pare. A aprovação de uma etapa não aprova a seguinte. Depois que ele aprova o
objetivo, a execução vai até o fim sem novas paradas.

Uma correção, um ajuste ou uma funcionalidade já definida não passam por aqui: implemente
direto. Se o usuário já trouxer o resultado de alguma etapa, parta dele.

## 1. Definir

Use `entrevistar` até não restar pergunta que mude o produto. Investigue antes o que as
ferramentas respondem. Quando as perguntas acabarem, escreva com `escrever-claro` uma página:
para quem é, qual problema resolve, o que o produto faz, o que fica de fora e qual é a maior
dúvida. Só então peça a aprovação.

## 2. Reunir referências

Mostre como o produto poderia ser: exemplos reais encontrados com `pesquisar` e imagens
geradas, quando a sessão tiver ferramenta para isso; sem ela, esboços em página. Para o que
não tem tela, como uma CLI, uma biblioteca ou uma API, a referência é um exemplo de uso e de
saída escrito antes do código. Diga em cada referência o que aproveitar e o que evitar. O
usuário escolhe a direção.

## 3. Prototipar

Use `prototipar` para responder à maior dúvida da definição com algo que o usuário possa
testar. O protótipo ataca essa dúvida; não é uma miniatura do produto. Declare o que é
simulado. O usuário usa e reage.

## 4. Mostrar o produto final

Com o que o protótipo ensinou, produza as referências do produto final: as telas e os
estados principais, ou os exemplos finais de uso. Elas são o alvo da implementação e da
crítica. Guarde-as, com o protótipo aprovado, num local versionado do projeto.

## 5. Escrever o objetivo

Use `escrever-objetivo` para reunir tudo num texto de execução: o resultado, onde estão a
definição, as referências finais e o protótipo, a condição de pronto, os limites e a
avaliação final proporcional ao risco, com provas, julgamento necessário e orçamento de
revisão. Uma escada só entra quando pedida. O usuário aprova e dispara.

## 6. Implementar e criticar

Estas duas partes pertencem ao mesmo objetivo e não têm parada entre elas.

Implemente todo o escopo, começando por uma jornada que funcione de ponta a ponta. Consulte
os guias de [provas](../../../knowledge/engineering/proofs.md) e de
[construção de interfaces](../../../knowledge/ux/building-interfaces.md) quando ajudarem.
Código lido e script não executado não provam funcionamento: relate comandos e resultados
observados.

Com tudo implementado, execute a avaliação aprovada no objetivo, comparando o resultado
com as referências finais e as jornadas do protótipo. Use provas executáveis para o que
elas decidem; use `criticar` para o julgamento restante. Só use `subir-regua` quando pedido.
Corrija em lote os defeitos confirmados e repita as provas afetadas. Reavalie dentro do
orçamento combinado; ao esgotá-lo, relate o que impede concluir. Sugestões opcionais ficam
para outro trabalho e não reiniciam a avaliação da entrega.

Se a implementação contradisser algo que o usuário aprovou, registre o achado e continue o
que não depende dele. Mudar o que foi aprovado é decisão do usuário, ou do `representante`
quando ele tiver sido autorizado e a escolha couber nos limites dele.

Entregue o produto, o que foi comprovado, as notas da crítica quando ela ocorrer e o que ficou pendente.

## Manter o registro

Durante todo o fluxo, documente no projeto as decisões com seu motivo, as falhas, as
tentativas que não deram certo e o que ficou pendente. Use o arquivo que o projeto já adota
para isso; sem nenhum, `docs/DIARIO.md`. Escreva enquanto trabalha, não no fim: é esse
registro que permite a outra sessão retomar sem repetir a investigação.
