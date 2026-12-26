---
name: demonstrar
description: Grava um vídeo curto no navegador, a partir de um roteiro de passos versionado, em dois formatos. O guia ensina uma tarefa passo a passo, com legendas e narração opcional. A demonstração de mudanças mostra o que há de novo, corrigido ou melhorado, com antes e depois e destaque do que mudou. Use quando pedirem um vídeo de passo a passo para um cliente, um vídeo das mudanças de uma entrega ou um vídeo para anexar a um PR. Só anexa ao PR quando o pedido incluir isso. Não edita vídeos prontos nem grava aplicativos fora do navegador.
license: Apache-2.0
---

# Demonstrar em vídeo

Entregue um vídeo que alguém entende sem ter visto o código nem a conversa. O vídeo vem de
um roteiro em arquivo, que pode ser regravado quando a tela mudar.

## Escolher o formato

Deduza do pedido o público e o que ele precisa ver.

- **Guia:** ensina alguém a fazer uma tarefa. Mostra o percurso do começo ao fim, com
  legendas em forma de instrução e as palavras de quem vai usar. Serve para clientes,
  treinamento e documentação.
- **Demonstração de mudanças:** mostra o que mudou numa entrega, como funcionalidades
  novas, correções e melhorias. Quem assiste já conhece o produto e quer ver a diferença,
  não aprender o caminho. Serve para PRs, notas de versão e apresentação de uma entrega.

Mantenha o vídeo curto; um PR raramente precisa de mais de um minuto. Percorra a tela real
antes de escrever o roteiro: um passo que você não executou é hipótese.

## Demonstrar mudanças

Leia o diff, ou a lista da entrega, e separe o que aparece na tela para quem usa. Se nada
aparece, diga isso e não grave.

- Abra com um cartão que lista as mudanças, cada uma com o tipo: correção, novo ou melhoria.
  Dê a cada mudança o seu cartão curto e mostre uma por vez.
- Numa correção ou mudança de comportamento, mostre o antes e o depois, com o selo de cada
  um na tela e os mesmos passos nos dois.
- Numa funcionalidade nova não há antes: destaque o elemento novo e use-o uma vez.
- A legenda afirma o que mudou e o efeito disso: "O formulário avisa e nada é salvo". Não
  é instrução de uso.
- Vá direto à diferença. O caminho até a tela fica na preparação ou em passos sem legenda.
- A narração conta o que mudou e por que importa, uma frase por cartão ou passo. Ela
  acrescenta o motivo; não repete a legenda.

O antes é a versão anterior rodando de verdade, por exemplo a branch base em outro worktree
e outra porta. Não simule o antes nem reutilize uma imagem antiga. Se não for possível
rodar a versão anterior, grave só o depois e diga isso na entrega. Desfaça ao terminar o
que você subiu para gravar.

## Preparar o ambiente

Grave num ambiente local ou de demonstração, com usuário e dados criados para isso. Não
grave dados reais de clientes, segredos, nem telas que os exponham. Se o projeto não tiver
um ambiente assim, diga o que falta e combine com o usuário antes de criar dados.

Credenciais entram por variáveis de ambiente, como `${DEMO_PASSWORD}`, nunca escritas no
roteiro. Não leia arquivos `.env`; peça ao usuário que defina as variáveis.

O gravador [record.mjs](record.mjs) acompanha esta skill. Ele precisa de:

- Node.js e o Playwright 1.59 ou mais recente, instalado no projeto de onde o comando roda.
- `ffmpeg` e `ffprobe` no PATH, para o MP4, a narração e os quadros de conferência. Sem
  eles o vídeo sai em WebM, mudo.

Acrescentar o Playwright ao projeto é uma mudança de dependência: faça só se o pedido
permitir. Caso contrário, rode o gravador a partir de uma pasta de trabalho fora do
versionamento que tenha o Playwright instalado.

## Escrever o roteiro

O roteiro é um arquivo JSON com a preparação, que não é gravada, e os passos gravados. O
formato, as ações e a narração estão em [storyboard.md](storyboard.md). Guarde-o no
projeto, no local combinado ou em `demos/`, para regravar depois.

- Deixe o login e a navegação inicial em `setup`. O vídeo começa na tela que interessa.
- Aponte os elementos pelo que a pessoa vê: papel e nome, rótulo ou texto. Use seletor CSS
  só quando não houver alternativa.
- Abra com um capítulo que diz o que será mostrado. Num guia, use outros capítulos só para
  separar etapas de um percurso longo.
- Num guia, escreva a legenda como instrução curta, no vocabulário da tela: "Abra o formulário".
- Depois de uma ação que carrega algo, acrescente um passo `wait` pelo resultado visível,
  em vez de uma pausa fixa.
- A narração diz o que vai acontecer no passo, não o que já aconteceu. Uma frase por
  passo. Os dois formatos aceitam voz: use-a quando o roteiro do projeto já tiver um comando
  de narração ou quando pedirem; sem ela, as legendas precisam bastar sozinhas.

## Gravar

```text
node <pasta desta skill>/record.mjs check <roteiro.json>
node <pasta desta skill>/record.mjs record <roteiro.json> --out <video.mp4>
```

`check` confere o formato e lista as variáveis de ambiente que faltam, sem abrir o
navegador. `record` executa a preparação, grava os passos e escreve, ao lado do vídeo, um
relatório `.report.json` com o início e o fim de cada passo e uma pasta `.frames` com um
quadro por passo. Grave o vídeo, o relatório e os quadros fora do versionamento.

Se um passo falhar, o comando termina com erro, informa o passo e guarda o que foi gravado
até ali em `.failed.mp4`. Corrija o roteiro pela tela real; não aumente esperas para
esconder um seletor errado.

## Conferir

Abra os quadros de todos os passos antes de entregar. Confira que cada um mostra o estado
esperado, que a legenda cabe e está legível e que nada sensível aparece. Os quadros não
mostram movimento nem som: diga se você assistiu ao vídeo ou só viu os quadros, e se a
narração foi ouvida por alguém.

Leia os avisos do relatório. Um vídeo acima do limite de anexo precisa de um roteiro menor.

## Entregar

Informe o caminho do vídeo, a duração, o roteiro usado e o que foi conferido.

Anexe a um PR só quando o pedido incluir isso ou as instruções do projeto mandarem. Num
repositório público o arquivo enviado fica público: confirme com o usuário antes.

```text
gh pr comment <número> --body "<o que o vídeo mostra>" --attach <video.mp4>
```

A opção `--attach` existe nas versões recentes do GitHub CLI; confira com
`gh pr comment --help`. Sem ela, entregue o caminho e diga que o arquivo precisa ser
arrastado para o PR no navegador. No comentário, diga em uma frase o que o vídeo mostra e
em qual ambiente foi gravado. O vídeo demonstra o percurso gravado; não substitui os testes
nem prova os casos que não aparecem nele.
