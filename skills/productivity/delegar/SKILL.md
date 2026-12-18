---
name: delegar
description: Delega trabalho autorizado e delimitado a outro contexto, com o modelo adequado ao trabalho, um brief suficiente e conferência do resultado. Use para trabalho em paralelo, avaliação independente ou consultas de outras skills.
license: Apache-2.0
---

# Delegar trabalho delimitado

Delegar exige autorização. Ter um guia de modelos não é motivo nem permissão para
delegar, e uma edição pequena custa menos feita do que explicada.
Delegue quando houver um ganho claro: trabalho em paralelo, investigação com saída
volumosa, avaliação que precisa de independência ou um contexto de coordenação já grande.

A delegação herda os limites de quem delega. Uma consulta de leitura não autoriza
execução, edição nem novas delegações.

## Escolher o modelo

A escolha explícita do pedido prevalece; depois, as instruções do projeto. Sem nenhuma,
consulte o [guia de seleção de modelos](../../../knowledge/agents/model-selection.md): ele
diz para que serve cada modelo, quanto custa e qual usar por tipo de trabalho. Prefira o
mais barato que dá conta; suba de faixa quando o erro for caro.

Confira modelo e esforço na ferramenta real. Troque só por indisponibilidade, dentro da
mesma faixa e avisando; resultado ruim não autoriza trocar. Sem opção que possa executar,
relate a falta: não invente um substituto nem apresente um modelo herdado como o pedido.

Leia [workloads.md](workloads.md) para trabalho recorrente, registros e comparações de modelos.

## Preparar a tarefa

O brief é tudo o que o outro contexto vai saber. Diga o resultado esperado e as provas
exigidas, os arquivos para ler e a revisão das entradas, o que pode e o que não pode ser
feito, e o retorno pedido. Inclua o que já existe, para evitar retrabalho: evidências
coletadas, com origem, e o resultado de base das verificações.

Envie só o contexto pertinente ao escopo, com caminhos para consultar detalhes; não
replique o histórico inteiro por padrão. Subagentes também consomem contexto e ferramentas:
evite atribuir a mesma investigação a vários agentes, salvo comparação independente exigida.
Peça retorno curto com achados, arquivos ou commit, provas e pendências, mantendo as
evidências acessíveis. Um resumo curto não dispensa informações necessárias à conferência.

Delimite a pergunta, mas deixe o agente conferir fontes e questionar premissas. Numa
avaliação independente, não entregue a conclusão esperada nem a defesa de quem produziu.

Para edições, avise que há outros trabalhando e distribua arquivos distintos ou ambientes
isolados. Enquanto o agente trabalha, não repita o trabalho dele: avance o que for
independente.

## Conferir o retorno

"Concluído" não é evidência. Confira os achados contra a fonte e, numa entrega, o diff e o
resultado registrado de cada prova. Rode de novo só o que faltar, estiver inconsistente ou
tiver sido invalidado depois. Integre sem reverter trabalho alheio e devolva trabalho
incompleto como uma tarefa menor.

Ao relatar, separe modelo e esforço pedidos dos observados; o que a ferramenta não informa
continua desconhecido.
