---
name: prototipar
description: Cria um experimento testável para responder a uma dúvida de interação ou design, quando o usuário pede uma prévia ou o comportamento ainda não está definido. Não é a implementação de produção.
license: Apache-2.0
---

# Prototipar uma questão

Um protótipo responde a uma pergunta. Diga qual é antes de construir: deduza-a do pedido e
só pergunte se a ambiguidade mudar o experimento. Ataque a maior dúvida, não uma miniatura
do produto, pelo meio mais simples que a demonstre: uma página, um script ou uma simulação.

Reutilize a identidade e os componentes do projeto. Para interfaces, consulte conforme a
pergunta os guias de [usabilidade](../../../knowledge/ux/usability.md),
[hierarquia, estados e conteúdo](../../../knowledge/ux/states-and-content.md),
[acessibilidade](../../../knowledge/accessibility/interface-criteria.md),
[plataforma](../../../knowledge/ux/platform-conventions.md),
[direção visual](../../../knowledge/ux/visual-direction.md), quando a identidade estiver
aberta, e [movimento](../../../knowledge/ux/motion.md), mostrando também a versão com
movimento reduzido. Os guias não autorizam trocar a identidade do projeto.

Mantenha o protótipo fora do código de produção, num local permitido para experimentos, com
uma forma clara de abrir ou executar. Declare o que é inventado ou simulado: dados,
persistência, integrações.

Mostre o comportamento e itere pela reação do usuário. Diga o que você realmente abriu,
acionou ou inspecionou e o que continua hipotético. Uma aprovação continua valendo entre
revisões; pergunte de novo só se a direção mudar.

Antes de experimentar mais, preserve a versão aprovada num commit ou artefato versionado,
com arquivo, revisão e escopo da aprovação, para que uma iteração não substitua a referência.

Ao fechar, registre o que precisa sobreviver à implementação: navegação, estados,
interações, responsividade e movimento, cada um como ação e resultado esperado. Uma
interação de arrastar aprovada inclui como posicionar e como cancelar, não só a tela final.
O protótipo não prova o produto: a implementação é comparada com essa referência.
