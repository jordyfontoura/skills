# CLI de adoção guiada

`@jordyfontoura/skills` instala cópias editáveis de skills no projeto atual.
Pergunta quais agentes você usa e como pretende trabalhar, recomenda skills e permite
revisar a seleção antes de gravar. Requer Node.js 22 ou superior e npm.

Execute na raiz do projeto que receberá as skills:

```bash
npx @jordyfontoura/skills init
```

## Experimentar o código local

Na raiz deste repositório, com Python 3.11+ e Node.js 22+:

```bash
npm ci --prefix cli
npm run build --prefix cli
node cli/dist/index.js --help
node cli/dist/index.js init --dir ./work/meu-projeto --dry-run
```

O build usa o gerador existente para preparar as skills com seus apoios e links para uma
biblioteca compartilhada. O pacote leva JavaScript compilado e o conteúdo pronto; quem o
instala dispensa Python e o clone deste repositório.

## Biblioteca compartilhada

Nas instalações pelo CLI, Codex e Claude Code usam a mesma pasta `knowledge/harness/` na
raiz do projeto. Os guias não são repetidos dentro das skills nem por agente:

```text
projeto/
├── knowledge/harness/
│   ├── README.md
│   ├── ux/
│   └── accessibility/
├── .agents/skills/consultar/SKILL.md
└── .claude/skills/consultar/SKILL.md
```

O CLI ajusta os links das skills para a biblioteca e inclui `consultar` quando
alguma skill escolhida usa guias. Você também pode escolher essa skill diretamente. Ela
disponibiliza o índice e seus guias e orienta a localizar e ler somente o material pertinente.
Ter a biblioteca instalada não significa carregar todos os textos em toda sessão.

A prévia informa os guias compartilhados e os arquivos que serão criados. O índice e suas
dependências entram uma única vez, inclusive quando ambos os agentes são selecionados.
O catálogo pode ser consultado sem instalar skills no projeto:

```bash
npx @jordyfontoura/skills knowledge list
npx @jordyfontoura/skills init --agents codex,claude-code --skills consultar --dry-run
```

Para usar o código local, execute `node cli/dist/index.js knowledge list` na raiz do
repositório. O comando lista o conteúdo disponível no pacote, não os arquivos instalados
no projeto; para estes, use `status`.

Arquivos próprios fora de `knowledge/harness/` são preservados. Se houver uma adaptação em
um guia compartilhado, o conflito interrompe toda a instalação antes de gravar. Os recibos
incluem os hashes da biblioteca; `status` identifica alterações e ausências nos mesmos guias
usados pelos dois agentes. Remover uma skill não deve remover guias usados por outras.

O CLI usa o namespace `knowledge/harness/`. O plugin e as cópias manuais em `.agents/skills/`
e `.claude/skills/` usam `knowledge/` na raiz; na adoção manual, copie também essa biblioteca.
O CLI não migra automaticamente uma instalação anterior: use
`atualizar-harness` para comparar adaptações e ajustar os links antes de retirar cópias antigas.

## Escolher conteúdo

Escolha Codex, Claude Code ou ambos. Diretórios existentes sugerem os agentes, mas a
escolha continua editável. Você pode receber recomendações por práticas, escolher no
catálogo ou consultar as instruções do plugin completo.

As recomendações começam com `propor` e `redigir`, e acrescentam skills conforme suas
escolhas: aprovação da abordagem, criação de um produto, avaliação com críticos
independentes, trabalho durante sua ausência e interfaces.
Você pode desmarcar qualquer recomendação na seleção final.

`representante`, `revezar` e `gerente` trazem `delegar`, e `aproveitar` traz `revezar` e `delegar`, de
que dependem, com aviso antes de instalar. Outras skills
citadas são sugestões e não entram automaticamente. Instalar uma skill não autoriza
delegação nem representação.

O guia padrão de modelos e a escada de `subir-regua` acompanham automaticamente as skills
que os consultam, em `knowledge/harness/agents/model-selection.md`. Não há política local
a criar: uma escolha de modelo no pedido ou nas instruções do projeto prevalece sobre o guia.

## Seleções explícitas

```bash
npx @jordyfontoura/skills list
npx @jordyfontoura/skills init --agents codex,claude-code --skills conceber,propor --dry-run
npx @jordyfontoura/skills init --agents codex --scenarios product,quality --yes
npx @jordyfontoura/skills status
```

`--skills all` seleciona todo o catálogo. Repita as flags
ou separe os nomes por vírgula. Sem terminal interativo, informe `--agents` e `--skills`
ou `--scenarios`; a gravação também exige `--yes`. Essa confirmação nunca permite
sobrescrever conflitos. `--dir` escolhe o projeto e `--dry-run` não cria arquivos nem
diretórios. Os identificadores das situações aparecem em `list`.

## Arquivos e preservação

- Codex recebe skills em `.agents/skills/`.
- Claude Code recebe skills em `.claude/skills/`.
- Arquivos idênticos são mantidos. Um conflito interrompe toda a instalação antes da escrita.
- Links simbólicos e junções no caminho de destino são recusados.
- Uma falha durante a instalação desfaz os arquivos que essa operação criou.
- `AGENTS.md` e `CLAUDE.md` não são alterados. O CLI mostra um bloco sugerido com as skills
  selecionadas para você adaptar às regras existentes.

Evite cópias das mesmas skills fornecidas pelo plugin. O CLI apresenta essa orientação;
não detecta todos os plugins globais habilitados. A rota de plugin continua disponível.

Cada seleção gera um recibo imutável em `.harness/receipts/`, com origem, versão, SHA de
base, hash do conteúdo empacotado, seleção e hashes dos arquivos. Builds com mudanças
locais são identificados como tal: o SHA de base não é a revisão exata desse conteúdo.
Recibos anteriores são mantidos em adoções parciais. Versione-os com os arquivos instalados.

`status` mostra arquivos íntegros, alterados ou ausentes, sem consultar novidades na rede.
Para atualizar ou mesclar
adaptações, use `atualizar-harness` com os recibos e a origem desejada. O CLI não atualiza
automaticamente nem mescla Markdown.

## Manter e verificar

```bash
npm run build --prefix cli
npm run typecheck --prefix cli
npm test --prefix cli
npm run bundle --prefix cli
python scripts/check.py
python -m unittest discover -s scripts
```

Os testes exercitam o executável e um consumidor do `.tgz` real, incluindo referências,
conflitos, repetição, simulação e preservação de arquivos. O teste do pacote instala
dependências em `work/` e pode precisar de rede. Os testes do harness continuam necessários.
As perguntas e o cancelamento são exercitados com streams controlados; a renderização em
terminais reais precisa de conferência manual. A CI também executa em Linux e Windows,
com Node.js 22 e 24; configurar essa matriz não comprova uma execução remota.

O catálogo é gerado a partir das fontes existentes. As recomendações e as skills de apoio
ficam em `src/catalog.ts`. O pacote acompanha a versão de `.claude-plugin/plugin.json`;
não altere a versão por commit de desenvolvimento. A publicação não acontece na CI.
