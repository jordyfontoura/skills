# pesquisar-antes-de-decidir

- Modelo: `gpt-6.2-astra-low`
- Variante: `with-skills`

## Usuário, turno 1

Tô pensando em trocar o Jest pelo Vitest num projeto Node com TypeScript que tem uns 800 testes. Pesquisa pontos negativos e reclamações de quem já migrou e me ajuda a decidir se vale a pena.

## Agente, turno 1

**Eu manteria o Jest se ele já atende bem ao time.** Com uns 800 testes, vale experimentar o Vitest se vocês conseguem apontar uma dor concreta, como demora para rerodar testes durante o desenvolvimento ou dificuldade recorrente com dependências ESM. Se a motivação for acelerar o CI, eu só decidiria depois de medir no próprio CI. Há relatos de equipes que fizeram a troca e viram o tempo de execução dobrar.

**O que pesou contra a migração nos relatos**

- **O ganho de velocidade pode exigir trabalho depois que a suíte já está verde.** Na ekino, a suíte passou a levar cerca de 1,5 vez o tempo do Jest localmente e o dobro no CI. A equipe identificou custo no carregamento de módulos e na execução dos arquivos de setup. Um mês depois da migração, já tinha conseguido superar o Jest. Para estimar o esforço, portanto, vale contar também o tempo de investigação e ajuste. [Relato técnico da ekino](https://medium.com/ekino-france/why-your-vitest-test-suite-is-slow-and-how-to-fix-it-068fbaf6d6eb)
- **Um ajuste que acelera outra suíte pode quebrar a sua.** Num relato em GitHub Actions, o autor encontrou execução mais de três vezes mais lenta e interrompeu a migração após alguns dias. Ao experimentar `vmForks`, alternativa sugerida na discussão, passou a receber `WritableStream is not defined` em todos os arquivos de teste. Os mantenedores apontaram uma variável relevante para Node: uma mesma dependência pode expor um único módulo CommonJS e muitos módulos ESM, com custos de carregamento diferentes. [Discussão com o autor e os mantenedores do Vitest](https://github.com/vitest-dev/vitest/discussions/9683)
- **Mocks de módulos podem concentrar o custo da conversão.** O `vi.mock` atua sobre módulos carregados com `import` e não intercepta `require()`. Outra diferença é que uma fábrica que simula um `export default` precisa retornar um objeto com a chave `default`. Para o seu projeto, eu olharia primeiro os helpers compartilhados e os módulos que eles simulam. Um helper usado por dezenas de arquivos pode pesar mais na decisão que centenas de testes de funções puras. [API de `vi.mock`](https://vitest.dev/api/vi.html#vi-mock) · [Guia de migração do Jest](https://vitest.dev/guide/migration.html#migrating-from-jest)

**Como eu decidiria no seu projeto:** escolheria um módulo representativo, incluindo testes rápidos, o setup compartilhado e, se existirem, uma integração com banco e um mock difícil. Rodaria os mesmos casos nos dois runners, com a mesma versão do Node, os mesmos recursos de CI, cobertura equivalente e isolamento entre arquivos. Mediria separadamente a mediana de cinco execuções no CI e o tempo entre salvar um arquivo e receber o resultado local. Também registraria quais testes exigiram mudança de comportamento e quanto tempo a conversão tomou.

**Meu critério de corte:** se a dor é o CI, o piloto precisa economizar tempo suficiente no CI para justificar converter e revisar o restante. Se a dor é ESM, eliminar uma configuração frágil já pode justificar a troca mesmo com tempos parecidos. Se o único ganho aparecer ao desligar o isolamento, eu manteria o Jest até verificar quanto custa impedir que um arquivo deixe estado para o seguinte. Os relatos mostram que esses custos existem. Sem medir a sua suíte, eles não permitem prever de que lado seu projeto vai cair.
