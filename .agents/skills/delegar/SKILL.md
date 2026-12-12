---
name: delegar
description: Delega trabalho autorizado e delimitado a outro contexto, com o modelo da política, um brief suficiente e conferência do resultado. Use para trabalho em paralelo, avaliação independente ou consultas de outras skills.
license: Apache-2.0
---

# Delegar trabalho delimitado

Delegar exige autorização. Um papel configurado ou uma política de modelos não é motivo
nem permissão para delegar, e uma edição pequena custa menos feita do que explicada.
Delegue quando houver um ganho claro: trabalho em paralelo, investigação com saída
volumosa, avaliação que precisa de independência ou um contexto de coordenação já grande.

A delegação herda os limites de quem delega. Uma consulta de leitura não autoriza
execução, edição nem novas delegações.

## Escolher o modelo

Consulte o [guia de seleção de modelos](../../../knowledge/agents/model-selection.md), distribuído com esta skill.
A escolha explícita do pedido prevalece; depois vêm as substituições locais e o padrão do
guia. Identifique a responsabilidade (`orchestrator`, `planner`, `implementer`, `reviewer`,
`evaluator`, `representative` ou `council`, ou outra do projeto) e siga as regras do guia
para perfil, complexidade e fontes ausentes ou conflitantes.

Confira o primeiro candidato na ferramenta real e passe ao seguinte só quando ele estiver
indisponível. Resultado ruim não autoriza trocar de modelo. Sem opção que possa executar,
relate a indisponibilidade; não invente um substituto, não troque de provedor sem informar
e não apresente um modelo herdado como o modelo pedido.

Leia [workloads.md](workloads.md) para trabalho recorrente, registros e comparações de modelos.

## Preparar a tarefa

O brief é tudo o que o outro contexto vai saber. Diga o resultado esperado e as provas
exigidas, os arquivos para ler e a revisão das entradas, o que pode e o que não pode ser
feito, e o retorno pedido. Inclua o que já existe, para evitar retrabalho: evidências
coletadas, com origem, e o resultado de base das verificações.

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
