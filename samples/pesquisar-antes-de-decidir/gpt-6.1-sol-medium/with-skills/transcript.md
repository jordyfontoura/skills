# pesquisar-antes-de-decidir

- Modelo: `gpt-6.1-sol-medium`
- Variante: `with-skills`

## Usuário, turno 1

Tô pensando em trocar o Jest pelo Vitest num projeto Node com TypeScript que tem uns 800 testes. Pesquisa pontos negativos e reclamações de quem já migrou e me ajuda a decidir se vale a pena.

## Agente, turno 1

**Eu faria um piloto, mas não migraria os 800 testes só pela promessa de velocidade.** Se o Jest está estável e o tempo de execução é aceitável, manter é uma decisão bem defensável. A troca ganha força quando há uma dor concreta: dependências ESM, configuração de transformação difícil de manter ou lentidão comprovadamente causada pelo runner.

Pesquisei relatos de migração e confrontei as reclamações com a documentação atual. Estes são os pontos que mais pesam.

**1. O Vitest pode ficar mais lento, especialmente no CI.**

Um usuário com mais de 300 testes relatou que o pipeline passou de **3 para 11 minutos** ao migrar para Vitest 4.0.18. Depois de ajustes, ficou em aproximadamente 8,5 minutos, e ele interrompeu a migração. Os mantenedores apontaram diferenças de isolamento e de carregamento de dependências CJS/ESM como possíveis causas; não houve uma reprodução que estabelecesse a causa daquele caso. [Discussão no GitHub](https://github.com/vitest-dev/vitest/discussions/9683)

A equipe da Subito também encontrou repositórios mais lentos com a configuração inicial. A migração de 10.144 testes envolveu ajuste de workers, problemas de estabilidade e um rollback antes de uma nova tentativa bem-sucedida. O relato trata de **Vitest 4, em agosto de 2026**. [Relato da equipe](https://dev.to/subito/we-migrated-10144-tests-from-jest-to-vitest-in-3-weeks-the-honest-ai-assisted-truth-527)

Esses casos são majoritariamente de frontend: o custo de `jsdom` não se transfere diretamente para seu backend. Eles demonstram que velocidade precisa ser medida no seu CI, não que o Vitest será mais lento.

**2. Alguns ganhos enormes dependem de reduzir o isolamento.**

Um relato mais próximo de backend descreve 1.370 simulações passando de **428 para 23 segundos**. Porém, o Vitest com os padrões era mais lento que o Jest: o ganho veio de `isolate: false`, evitando recarregar o motor de regras por arquivo. [Relato de Colin Cheung](https://colincheung.dev/blog/jest-to-vitest/)

Isso faz os arquivos no mesmo worker compartilharem estado de módulos. Se seus testes alteram singletons, caches ou estado global, você assume mais responsabilidade pela limpeza. A própria documentação apresenta esse compromisso. [Documentação de isolamento](https://vitest.dev/guide/improving-performance.html#test-isolation)

**3. Compatibilidade com Jest não significa equivalência de comportamento.**

Aqui está um custo de migração mais previsível:

| Se sua suíte usa… | O que merece revisão |
|---|---|
| Mocks de módulos carregados com `require()` | O Vitest não suporta esse tipo de mock. |
| `__mocks__` implícitos | É necessário chamar `vi.mock()`, inclusive por um arquivo de setup. |
| `jest.requireActual()` | A alternativa `vi.importActual()` é assíncrona. |
| `mockReset()` | No Vitest, pode restaurar a implementação original, enquanto no Jest vira uma função vazia. |
| Factories de mocks com export default | O formato do retorno precisa ser adaptado. |

São diferenças documentadas, não apenas reclamações individuais. O risco é alterar o que o teste verifica durante uma conversão mecânica de `jest` para `vi`. [Guia de migração](https://vitest.dev/guide/migration/jest.html), [API de mocks e limite de `require()`](https://vitest.dev/api/vi.html)

**4. TypeScript pode exigir preservar partes do pipeline atual.**

Se houver NestJS, injeção de dependências ou código que dependa de `emitDecoratorMetadata`, eu testaria isso logo no começo: a documentação atual do Vite descreve suporte apenas parcial a essa opção. Não presumiria que a transformação terá o mesmo resultado do pipeline existente. [Limitações de TypeScript no Vite](https://vite.dev/guide/features.html#typescript-compiler-options)

**5. Coverage precisa ser comparado com o mesmo conjunto de arquivos.**

Por padrão, o Vitest mostra os arquivos importados durante a execução; é necessário configurar `coverage.include` para incluir também código não exercitado. Uma porcentagem maior depois da troca pode simplesmente representar um denominador menor. [Configuração de coverage](https://vitest.dev/guide/coverage#including-and-excluding-files-from-coverage-report)

Para decidir no seu projeto, eu usaria este critério:

| Situação atual | Minha recomendação |
|---|---|
| Jest estável, rápido o suficiente, sem atrito recorrente | **Ficar no Jest.** |
| Problemas frequentes com ESM ou transformação | **Priorizar um piloto de Vitest.** |
| Principal problema é velocidade | **Medir antes de aprovar a migração.** |
| Muitos mocks CJS ou dependência de metadata | **Começar pelos testes mais difíceis.** |

Meu piloto teria um limite inicial de **um ou dois dias**, como orçamento de investigação, sem promessa de concluir a migração. Eu escolheria arquivos que cubram mocks complexos, timers, banco e inicialização da aplicação; compararia execução local e CI, com e sem coverage, mantendo o isolamento inicialmente. Também preservaria a checagem de tipos existente e provocaria algumas falhas conhecidas para confirmar que os testes continuam detectando os mesmos problemas.

**Com as informações que você deu, minha decisão provisória é manter Jest e autorizar apenas esse piloto.** Os 800 testes, por si só, não justificam a troca; a complexidade dos mocks e o tempo que vocês perdem hoje são critérios mais úteis. Os relatos encontrados ajudam a identificar riscos, mas não permitem prever o desempenho da sua suíte — e os números de Vitest 4 não devem ser tratados como benchmark da versão atual.
