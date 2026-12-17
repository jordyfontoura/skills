# pesquisar-antes-de-decidir

- Modelo: `gpt-6.2-astra-low`
- Variante: `without-skills`

## Usuário, turno 1

Tô pensando em trocar o Jest pelo Vitest num projeto Node com TypeScript que tem uns 800 testes. Pesquisa pontos negativos e reclamações de quem já migrou e me ajuda a decidir se vale a pena.

## Agente, turno 1

**Eu manteria o Jest se a suíte estiver estável e o tempo de execução for aceitável.** Com 800 testes, vale fazer um piloto do Vitest se houver uma dor concreta, como CI demorado, demora para rodar os testes depois de editar um arquivo ou manutenção frequente da configuração para dependências ESM. O número de testes, sozinho, diz pouco sobre o custo da troca. Um único arquivo de setup com mocks compartilhados pode pesar mais na decisão do que centenas de testes simples.

### O que incomodou quem migrou

- **O CI pode ficar mais lento logo depois da troca.** Na ekino, a suíte passou a levar cerca de 1,5 vez o tempo do Jest localmente e o dobro no CI. Um mês depois da migração, a equipe já tinha ajustado o Vitest e superado o desempenho anterior. Para o seu projeto, isso coloca o tempo de diagnóstico e ajuste na conta da migração. [Relato da ekino](https://medium.com/ekino-france/why-your-vitest-test-suite-is-slow-and-how-to-fix-it-068fbaf6d6eb)
- **Mocks podem mudar de comportamento mesmo quando a conversão parece mecânica.** Harry Talbot relata diferenças ao simular dependências de `node_modules`. Um caso relevante para backend é o código que usa um SDK por meio de outra biblioteca. No Vitest, o mock pode exigir configuração adicional para alcançar essa dependência indireta. Também vale revisar `__mocks__` e `jest.requireActual`, cujo equivalente `vi.importActual` é assíncrono. Eu começaria pelo teste que garante que um cliente externo foi chamado com os argumentos esperados. [Relato de Harry Talbot](https://htalbot.dev/posts/jest-to-vitest) · [Guia de migração do Vitest](https://main.vitest.dev/guide/migration/jest.html)
- **Um bom resultado numa amostra pode desaparecer quando a suíte cresce.** Na migração de 70 mil testes relatada por Sergey Nikitin, o piloto consumiu mais de 10 GB a menos de memória, mas o consumo piorou durante a expansão. A equipe terminou com ganho de desempenho, passando de 13 para 19 testes por segundo. Era uma suíte de frontend com JSDOM e canvas, então eu usaria esse caso para justificar uma medição da suíte completa antes de aposentar o Jest. [Relato da migração de 70 mil testes](https://dev.to/n0th1ng_else/we-migrated-70000-tests-from-jest-to-vitest-yes-in-2-months-3lmn)

### Como eu decidiria no seu projeto

Faria um piloto de **um dia**, mantendo o Jest como referência. Escolheria três grupos de arquivos inteiros: testes unitários rápidos, testes com os mocks mais complexos e os de integração mais lentos. Rodaria os mesmos grupos nos dois runners, no mesmo CI, com a mesma cobertura e o mesmo limite de paralelismo. Compararia a mediana de cinco execuções e, localmente, o tempo entre salvar uma alteração e receber o resultado. Se o projeto usa `ts-jest` para detectar erros de tipos, incluiria a etapa equivalente de checagem TypeScript na comparação.

**Eu migraria** se o piloto resolvesse a dor que motivou a troca e os testes mais difíceis continuassem detectando falhas. Para verificar isso, quebraria de propósito uma chamada coberta por um mock e confirmaria que o teste falha nos dois runners. **Eu ficaria no Jest** se o ganho aparecesse só nos unitários rápidos e o tempo do PR continuasse dominado por banco, rede ou inicialização da aplicação. Nesse cenário, vocês já teriam identificado onde investir para encurtar o CI.
