# pesquisar-antes-de-decidir

- Modelo: `gpt-6.1-sol-medium`
- Variante: `without-skills`

## Usuário, turno 1

Tô pensando em trocar o Jest pelo Vitest num projeto Node com TypeScript que tem uns 800 testes. Pesquisa pontos negativos e reclamações de quem já migrou e me ajuda a decidir se vale a pena.

## Agente, turno 1

**Eu faria um piloto, mas não migraria os 800 testes só pela promessa de velocidade.** Se o Jest está estável e não atrapalha ESM ou manutenção, ficar nele é uma decisão razoável. O número de testes sozinho diz pouco: quantidade de arquivos, mocks e custo de inicialização pesam bastante.

Pesquisei relatos de migração e comparei com a documentação atual. Os principais pontos negativos são estes:

| Problema | Evidência encontrada | O que significa no seu projeto |
|---|---|---|
| **Pode ficar mais lento, especialmente no CI** | Uma migração com mais de 300 testes passou de **3 para 11 minutos no GitHub Actions**, usando Vitest 4.0.18. [Relato no GitHub](https://github.com/vitest-dev/vitest/discussions/9683) | Benchmark local não basta. Compare na mesma máquina de CI, com os mesmos recursos. |
| **Ajustar performance pode virar outro projeto** | Uma equipe com 2.662 testes encontrou Vitest **1,5× mais lento localmente e 2× no CI**. Levou cerca de um mês após a migração para superar o Jest, ajustando isolamento e imports. Era uma aplicação React, portanto os números não se transferem diretamente para Node. [Relato da ekino](https://medium.com/ekino-france/why-your-vitest-test-suite-is-slow-and-how-to-fix-it-068fbaf6d6eb) | Reserve tempo para investigar; “trocar o runner” pode não entregar o benefício esperado imediatamente. |
| **Mocks não são totalmente compatíveis** | `vi.mock` não intercepta módulos carregados com `require()`. Há também restrições de hoisting e módulos já importados no setup. [Documentação de mocks](https://vitest.dev/api/vi.html) | É o maior alerta para um backend com bastante CommonJS ou mocks complexos. |
| **Diferenças pequenas mudam o comportamento dos testes** | `mockReset()` tem semântica diferente; mocks em `__mocks__` exigem chamadas explícitas; callbacks `done` e timers legados do Jest não são suportados; hooks têm diferenças de execução. [Guia de migração](https://vitest.dev/guide/migration/jest) | Substituir `jest` por `vi` mecanicamente não garante equivalência. |
| **Memória também pode surpreender** | Na migração de 70 mil testes da Miro, o consumo cresceu no meio do caminho: muitos projetos repetiam transformações. Precisaram reorganizar a configuração. [Relato da Miro](https://dev.to/n0th1ng_else/we-migrated-70000-tests-from-jest-to-vitest-yes-in-2-months-3lmn) | Mais relevante se você tem monorepo; uma amostra em um único pacote pode esconder o custo total. |

Esses relatos mostram riscos reais, **não provam que o Vitest atual será mais lento no seu caso**. Vários envolvem frontend e versões anteriores. A documentação atual já descreve diagnóstico e ajustes de performance, mas confirma o custo de reavaliar imports e setup por arquivo. Desligar isolamento pode acelerar, porém passa a compartilhar estado entre arquivos no mesmo worker — eu não usaria isso como primeiro ajuste para “ganhar” o benchmark. [Guia de performance](https://vitest.dev/guide/improving-performance)

Outro cuidado específico de TypeScript: **executar `.ts` não equivale a verificar tipos**. Se hoje você depende dos diagnósticos do `ts-jest`, preserve uma etapa explícita de `tsc --noEmit` ou configure a checagem do Vitest. [Documentação de tipos](https://vitest.dev/guide/testing-types)

Minha decisão seria:

- **Tende a valer a pena:** ESM causa problemas recorrentes, a configuração de transformação do Jest exige manutenção frequente, e predominam testes com `import` e mocks simples.
- **Tende a valer pouco:** Jest está estável, o CI tem duração aceitável e o motivo principal é “Vitest deve ser mais rápido”.
- **Exige mais cautela:** muitos `require()`, mocks de módulos, timers legados, helpers presos às APIs do Jest ou vários projetos interdependentes.

Para decidir sem apostar a suíte inteira, eu faria um experimento com prazo de **1–2 dias**, como limite de investigação:

1. Migrar uma fatia representativa: testes simples, mocks difíceis, timers e integração com banco/HTTP.
2. Comparar execuções repetidas localmente e no CI, com e sem coverage, mantendo recursos e isolamento equivalentes.
3. Registrar tempo total, memória, instabilidade e quantidade de adaptações manuais.
4. Antes da troca definitiva, validar a suíte completa e conferir testes descobertos, ignorados e cobertura dos mesmos arquivos.

**Minha recomendação provisória é manter o Jest até o piloto demonstrar uma vantagem concreta.** Eu aceitaria migrar com desempenho parecido se isso resolvesse uma dor recorrente de ESM ou configuração; sem essa dor, cobraria um ganho mensurável para justificar o trabalho.

Hoje vocês usam `ts-jest` ou SWC/Babel, o projeto é CommonJS ou ESM, e quanto tempo os testes levam no CI? Essas três informações mudam bastante o parecer.
