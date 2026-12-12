---
name: escrever-objetivo
description: Escreve uma instrução de execução autônoma com resultado, referências, limites e condição verificável de conclusão, incluindo a crítica do fim. Não inicia a execução.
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
- **Crítica do fim:** depois de tudo implementado, `criticar` no modo `subir-regua` contra
  as referências, com o limiar e a escada combinados. Sem limiar combinado, `7.00`; sem
  escada, a `padrao` do guia de modelos. A execução corrige em lote o que a crítica mostrar
  e só então critica de novo, sem parar para pedir aprovação entre implementar e criticar.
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
segue `delegar`. Escrever o objetivo não concede delegação nem altera a política de modelos.
