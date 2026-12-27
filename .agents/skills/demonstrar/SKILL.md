---
name: demonstrar
description: Grava um vídeo curto do produto em uso, a partir de um roteiro reexecutável, em dois formatos. O guia ensina uma tarefa passo a passo. A demonstração de mudanças mostra o que há de novo, corrigido ou melhorado, com antes e depois. Usa o meio de gravação e a forma de publicar que o projeto definir, como o gravador de um jogo, e traz um gravador para aplicações no navegador. Use quando pedirem um vídeo de passo a passo para um cliente, um vídeo das mudanças de uma entrega ou um vídeo para anexar a um PR. Só publica o vídeo quando o pedido ou o projeto mandar. Não edita vídeos prontos.
license: Apache-2.0
---

# Demonstrar em vídeo

Entregue um vídeo que alguém entende sem ter visto o código nem a conversa. O vídeo vem de
um roteiro em arquivo, que pode ser regravado quando o produto mudar.

## Escolher o formato

Deduza do pedido o público e o que ele precisa ver.

- **Guia:** ensina alguém a fazer uma tarefa. Mostra o percurso do começo ao fim, com
  legendas em forma de instrução e as palavras de quem vai usar. Serve para clientes,
  treinamento e documentação.
- **Demonstração de mudanças:** mostra o que mudou numa entrega, como funcionalidades
  novas, correções e melhorias. Quem assiste já conhece o produto e quer ver a diferença,
  não aprender o caminho. Serve para PRs, notas de versão e apresentação de uma entrega.

Mantenha o vídeo curto; um PR raramente precisa de mais de um minuto. Percorra o produto
de verdade antes de escrever o roteiro: um passo que você não executou é hipótese.

## Escolher o meio de gravação

Cada projeto grava de um jeito. Procure nesta ordem e use o primeiro que servir:

1. **O que o projeto define.** Leia as instruções do projeto e procure um gravador próprio,
   como o script de cenários de um jogo, e a convenção de onde guardar e como publicar os
   vídeos. Siga o que existir; não troque o gravador do projeto pelo desta skill.
2. **Aplicação no navegador.** Use o gravador que acompanha esta skill, descrito em
   [browser.md](browser.md).
3. **Outro meio.** Num jogo, aplicativo de desktop, aplicativo móvel ou terminal, use o
   recurso de gravação da própria plataforma, dirigido por um roteiro: a gravação de filme
   do motor do jogo, a gravação de tela do emulador ou um gravador de sessão de terminal.

Qualquer que seja o meio, a gravação precisa de três coisas:

- **Roteiro reexecutável.** Os passos ficam num arquivo versionado e rodam sozinhos. Não
  grave conduzindo o produto à mão.
- **Tela do usuário livre.** Rode sem janela, ou fora da área de trabalho em uso, quando o
  meio permitir. Se a gravação for tomar a tela, avise antes.
- **Saída conferível.** Um MP4 e quadros extraídos dele, para você ver o que foi gravado.

Se o projeto não tem um meio que cumpra isso, diga o que falta e proponha criar o gravador
no projeto. Criá-lo é uma mudança no projeto: faça só se o pedido permitir.

Quando a forma de gravar e de publicar ficar combinada, sugira registrá-la nas instruções
do projeto, para as próximas gravações não redescobrirem.

## Demonstrar mudanças

Leia o diff, ou a lista da entrega, e separe o que aparece para quem usa. Se nada aparece,
diga isso e não grave.

- Abra dizendo o que mudou, cada item com o tipo: correção, novo ou melhoria. Mostre uma
  mudança por vez, cada uma anunciada.
- Numa correção ou mudança de comportamento, mostre o antes e o depois, identificados na
  tela, com os mesmos passos nos dois.
- Numa funcionalidade nova não há antes: destaque o que é novo e use-o uma vez.
- A legenda afirma o que mudou e o efeito disso: "O formulário avisa e nada é salvo". Não
  é instrução de uso.
- Vá direto à diferença. O caminho até ela fica na preparação ou em passos sem legenda.
- A narração conta o que mudou e por que importa, uma frase por mudança ou passo. Ela
  acrescenta o motivo; não repete a legenda.

O antes é a versão anterior rodando de verdade, por exemplo a branch base em outro worktree.
Não simule o antes nem reutilize uma imagem antiga. Se não for possível rodar a versão
anterior, grave só o depois e diga isso na entrega. Desfaça ao terminar o que você subiu
para gravar.

## Preparar o ambiente

Grave num ambiente local ou de demonstração, com usuário e dados criados para isso. Não
grave dados reais de clientes, segredos, nem telas que os exponham. Se o projeto não tiver
um ambiente assim, diga o que falta e combine com o usuário antes de criar dados.

Credenciais entram por variáveis de ambiente, nunca escritas no roteiro. Não leia arquivos
`.env`; peça ao usuário que defina as variáveis.

## Escrever o roteiro

Guarde o roteiro onde o projeto guarda os seus, ou no local combinado, para regravar depois.

- A preparação fica fora do vídeo, que começa no ponto que interessa.
- Abra dizendo o que será mostrado. Num guia, separe em partes só um percurso longo.
- Num guia, a legenda é uma instrução curta, no vocabulário do produto: "Abra o formulário".
- Espere pelo resultado visível de cada ação, em vez de uma pausa fixa.
- A narração diz o que vai acontecer no passo, não o que já aconteceu. Uma frase por
  passo. Use voz quando pedirem ou quando o projeto já tiver uma configurada; sem ela, as
  legendas precisam bastar sozinhas.

## Conferir

Veja quadros de todas as partes do vídeo antes de entregar. Se o gravador não os gerar,
extraia um a cada dois segundos:

```text
ffmpeg -i <video.mp4> -vf fps=1/2 <pasta>/frame-%03d.png
```

Confira que cada parte mostra o estado esperado, que as legendas cabem e estão legíveis e
que nada sensível aparece. Quadros não mostram movimento nem som: diga se você assistiu ao
vídeo ou só viu os quadros, e se a narração foi ouvida por alguém.

Se um passo falhar, corrija o roteiro pelo produto real. Não aumente esperas para esconder
um passo errado.

## Entregar

Informe o caminho do vídeo, a duração, o roteiro usado e o que foi conferido. Vídeos,
quadros e relatórios ficam fora do versionamento do código, salvo convenção do projeto.

Publique só quando o pedido incluir isso ou as instruções do projeto mandarem, e do jeito
que o projeto definir. Num repositório público o arquivo enviado fica público: confirme com
o usuário antes. Sem convenção do projeto, num PR do GitHub:

```text
gh pr comment <número> --body "<o que o vídeo mostra>" --attach <video.mp4>
```

- A opção `--attach` existe nas versões recentes do GitHub CLI; confira com
  `gh pr comment --help`. Sem ela, entregue o caminho e diga que o arquivo precisa ser
  arrastado para o PR no navegador.
- O anexo precisa ser MP4. Converta outro formato:
  `ffmpeg -i <entrada> -c:v libx264 -pix_fmt yuv420p -movflags +faststart <video.mp4>`.
- Um vídeo grande demais para anexar pede um roteiro menor ou um trecho em GIF:
  `ffmpeg -ss <início> -t <segundos> -i <video.mp4> -vf "fps=12,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" <trecho.gif>`.

Na publicação, diga em uma frase o que o vídeo mostra e em qual ambiente foi gravado. O
vídeo demonstra o percurso gravado; não substitui os testes nem prova os casos que não
aparecem nele.
