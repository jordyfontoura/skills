---
name: subir-regua
description: Conduz uma melhoria em degraus. Em cada degrau, uma banca de avaliadores de famílias diferentes examina a mesma versão; os achados são corrigidos em lote e a régua só sobe quando todos aprovam. Use quando o usuário pedir `subir-regua` ou o modo `$subir-regua` junto de outra skill. Não autoriza alterações por si.
license: Apache-2.0
---

# Subir a régua

Este modo organiza a progressão; a skill combinada define como avaliar. Com `criticar`, cada
avaliação segue a crítica e suas notas; com `redigir`, a revisão de texto; com um benchmark
ou teste, a medida combinada. Sem skill nem medida indicadas, derive o método do pedido e
declare-o antes do primeiro degrau.

A ideia é a da subida de encosta: partir da versão atual, aceitar só mudanças que não pioram
e, quando a banca de um degrau aprova, submeter o resultado a uma banca mais exigente.

## Fixar o combinado antes da primeira rodada

A escada é um modo solicitado, não a avaliação padrão de toda entrega. Quando solicitada,
preserve os degraus e o mínimo de famílias; falta de cota não autoriza diminuir o combinado.

Registre na conversa, sem reabrir decisões já tomadas:

- **Objeto e versão inicial:** o que melhorar, com versão recuperável, como um commit.
- **O que preservar:** comportamento, decisões, identidade e restrições que nenhum degrau muda.
- **Cobertura:** telas, viewports, estados, fluxos, seções ou cenários avaliados em todo degrau.
- **Critério:** o limiar do pedido. Sem ele, com `criticar`, nota `7.00` ou mais de **cada**
  avaliador em **cada** item da cobertura, sem violar pisos obrigatórios. Média alta não
  compensa um item reprovado. Para outra medida sem limiar combinado, pergunte.
- **Escada:** a sequência de degraus, cada um com sua banca.
- **Mínimo de famílias por banca:** o do pedido; senão, 2. Família é quem treinou o modelo,
  não o provedor que o serve.
- **Limite de ciclos por degrau:** o do pedido; senão, o da escada; senão, 3.
- **Autorização:** "melhore" ou "ajuste" autoriza o ciclo de alterações dentro do escopo.
  Pedir apenas avaliação autoriza só as consultas; sem correções, cada degrau termina no
  primeiro relato. Invocar este modo autoriza as consultas às bancas da escada, mas não
  outras delegações, publicações ou mudanças fora do objeto.

### Escolher a escada

Consulte o [guia de seleção de modelos](../../../knowledge/agents/model-selection.md), que acompanha esta skill.
Use a sequência do pedido; sem ela, a do projeto; sem nenhuma, a escada do guia. Sem fonte
aplicável, informe a lacuna e pergunte pela sequência, sem criar uma escada com o modelo
atual.

Os degraus são uma sequência, e os avaliadores de um degrau trabalham juntos: nenhum é
alternativa do outro. Confira a disponibilidade real de modelo e esforço antes de começar.
Se faltar um avaliador e os demais ainda cobrirem o mínimo de famílias, o degrau roda e o
relato registra a falta. Abaixo do mínimo, o degrau fica pendente e a escada para nele,
salvo nova decisão do usuário. Não troque avaliadores por conta própria.

## Executar um ciclo

1. **Avaliar com a banca inteira.** Use `delegar` para consultar cada avaliador em contexto
   novo, em paralelo, com o modelo e o esforço do degrau. Todos recebem o mesmo objeto e
   versão, critérios, cobertura, decisões, descartes e achados anteriores com seu estado:
   resolvido, persistente ou rejeitado com motivo. Ninguém recebe notas anteriores, o
   parecer dos colegas, a expectativa de aprovação nem a defesa de quem implementou.
2. **Reunir e conferir os achados.** Junte os achados de toda a banca antes de mexer em
   qualquer coisa. Cada achado é uma alegação a conferir contra o objeto; um achado sem
   evidência suficiente pode ser rejeitado com o motivo registrado. As sugestões são meios,
   não requisitos.
3. **Corrigir em lote.** Trate os bloqueadores confirmados, por prioridade,
   e repita as provas afetadas, inclusive as de itens já aprovados. Só então peça nova
   avaliação: não reavalie a cada correção.
4. **Decidir a referência.** A nova versão substitui a referência apenas se não houver
   regressão: defeito novo em item aprovado, prova objetiva falhando ou violação do que
   deveria ser preservado. Pequena variação de nota não é melhora nem regressão. Se houver
   regressão, recupere a referência anterior e tente outra correção.
5. **Reavaliar a nova versão**, em contextos novos. Quem reprovou avalia de novo. Quem já
   tinha aprovado uma versão anterior só precisa avaliar a candidata que os demais
   aprovaram. Não repita a avaliação de uma mesma versão para obter nota melhor.

Na reavaliação, confira as correções e as áreas afetadas; amplie o exame se surgirem
defeitos relevantes ou mudanças materiais, ou se os critérios exigirem. Preserve a banca,
a cobertura, os limiares e a aprovação da mesma versão exigidos pelo degrau. Execute todas
as provas obrigatórias na conclusão; repita as demais apenas se mudanças, falhas ou risco
concreto invalidarem a evidência anterior. Atingir o limite de ciclos mantém a meta pendente.

Separe bloqueadores, melhorias opcionais e hipóteses como em `criticar`, com critério e
prova de resolução. Sugestões opcionais ficam no registro para outro trabalho; não geram
um novo ciclo por si. Uma mudança opcional escolhida dentro do escopo invalida as provas
afetadas e precisa de revalidação, sem aumentar o orçamento da escada.

O degrau está cumprido quando todos os avaliadores presentes da banca aprovaram **a mesma
versão**, respeitado o mínimo de famílias, sem bloqueadores confirmados nem provas
obrigatórias ausentes. Nota suficiente com bloqueador aberto não é aprovação do degrau.

Quem implementa não avalia o próprio trabalho. Quando um avaliador for da mesma família de
quem implementou, o relato registra que a independência dele é mais fraca.

## Avançar entre degraus

A versão aprovada vira referência, e a banca seguinte avalia **tudo** desde o início, sem
herdar a aprovação anterior. Achados rejeitados seguem como descartes registrados, e a nova
banca pode contestá-los com evidência nova.

Se um degrau só não passa por causa de um achado rejeitado, ou porque os avaliadores se
contradizem, apresente a divergência ao usuário em vez de continuar o ciclo. Não baixe o
limiar, não troque avaliadores e não pule degraus para obter aprovação.

## Parar

Encerre com um destes estados:

- **Concluída:** a última banca cumpriu o critério.
- **Limite atingido:** o degrau esgotou seus ciclos. A escada para nele, com a meta pendente.
- **Estagnação:** duas correções sem resolver o mesmo defeito, ou sua recorrência. Pare de
  remendar: reproduza o defeito e encontre a causa antes de nova tentativa, dentro do
  limite restante.
- **Degrau pendente:** modelo, esforço, acesso ou decisão indisponível. Continue apenas o
  trabalho independente autorizado.
- **Interrompida:** o usuário mudou ou encerrou o pedido.

A última versão não é automaticamente a melhor; entregue a última referência aprovada.

## Relatar

Mantenha um registro na conversa; em execuções longas, use o registro de decisões do
projeto. Uma linha por ciclo indica degrau, avaliadores com modelo e esforço pedidos e
observados, versão avaliada, notas ou medidas de cada um, achados resolvidos, abertos e
rejeitados, e a decisão sobre a referência.

No fim, informe o estado de parada, a referência entregue, as notas por degrau e por
avaliador, a cobertura, os avaliadores ausentes, os avisos de independência e as provas
ausentes. Notas de modelos diferentes não formam uma série comparável. Uma nota que sobe
não comprova melhora por si: recomende teste com pessoas quando a decisão depender disso.
