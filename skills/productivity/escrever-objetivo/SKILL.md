---
name: escrever-objetivo
description: Escreve uma instrução de execução autônoma com resultado, referências, limites, condição verificável de conclusão e avaliação proporcional ao risco. Não inicia a execução.
license: Apache-2.0
---

# Escrever um objetivo de execução

Entregue um texto pronto para colar, com menos de 4.000 caracteres quando o limite do
destino for desconhecido. Mostre o texto, a contagem de caracteres e o que ficou de fora.
Escrever o objetivo não inicia a execução nem autoriza ações externas: o usuário decide se
vai dispará-lo.

O objetivo diz o que se quer e como saber que acabou. Não prescreve os passos: quem executa
decide como chegar lá. Aponte para os artefatos em vez de copiar seu conteúdo.

Inclua:

- **Resultado:** o que deve existir e funcionar ao fim, e para quem.
- **Referências:** onde estão a definição, as referências finais e o protótipo aprovados, ou
  os requisitos que os substituem, e o repositório e os caminhos relevantes.
- **Condição de pronto:** todo o escopo implementado, as jornadas das referências
  funcionando com evidência observada e as verificações do projeto passando.
- **Avaliação final:** escolha pelo risco e pelas dúvidas restantes. Para comportamento
  verificável, indique testes e jornadas exigidos. Para julgamento, indique uma crítica
  focada, com cobertura e independência quando autorizada. Inclua `subir-regua` somente
  quando o usuário pedir a escada; preserve então seu limiar, bancas e regras.
  Não acrescente delegação por padrão.
- **Orçamento de revisão:** registre o limite de rodadas ou tempo combinado. Sem pedido,
  proponha uma crítica e uma reavaliação das correções, apenas se houver julgamento
  necessário. O limite não dispensa provas nem transforma pendências em aprovação.
  Implementação e avaliação autorizadas seguem sem nova aprovação entre elas.
- **Encerramento:** defeitos que violam critérios, pisos ou jornadas em escopo impedem
  concluir. Melhorias opcionais vão para pendências, com motivo; não reabrem a entrega.
  Nota favorável não compensa defeito bloqueador nem prova ausente.
- **Limites:** arquivos e ambiente sob responsabilidade, exclusões e o que não pode mudar.
  Regras e verificações que o projeto já exige continuam valendo.
- **Registro:** onde documentar decisões com motivo, falhas, tentativas sem sucesso e
  pendências. Use o arquivo que o projeto já adota; sem nenhum, `docs/DIARIO.md`. Uma
  retomada em outra sessão parte desse registro.
- **Escolhas no caminho:** o que a execução decide sozinha e o que espera o usuário. Só
  mencione o `representante` se o usuário o autorizou; ações irreversíveis ou externas e
  esperas de `propor` aguardam o usuário de qualquer forma.

Uma pendência bloqueia só o que depende dela: a execução avança o trabalho independente e
relata as pendências no fim. Depois de duas correções sem resolver o mesmo defeito, ela para
de remendar e reproduz a causa antes de tentar de novo.

Se a execução usar outros agentes, diga quais responsabilidades e aponte para o
[guia de seleção de modelos](../../../knowledge/agents/model-selection.md), sem copiar a tabela. A seleção
segue `delegar`. Escrever o objetivo não concede delegação.
