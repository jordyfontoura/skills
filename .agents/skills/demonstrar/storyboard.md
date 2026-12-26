# Formato do roteiro

O roteiro é um arquivo JSON lido por `record.mjs`. Os nomes dos campos ficam em inglês; os
textos mostrados e falados, no idioma do público.

```json
{
  "title": "Cadastrar um cliente",
  "baseUrl": "${DEMO_BASE_URL}",
  "viewport": { "width": 1280, "height": 720 },
  "setup": [
    { "action": "goto", "value": "/login" },
    { "action": "fill", "target": { "label": "E-mail" }, "value": "${DEMO_USER}" },
    { "action": "fill", "target": { "label": "Senha" }, "value": "${DEMO_PASSWORD}" },
    { "action": "click", "target": { "role": "button", "name": "Entrar" } },
    { "action": "wait", "url": "**/clientes" }
  ],
  "steps": [
    { "chapter": "Cadastrar um cliente", "description": "Do painel até a lista" },
    { "action": "click", "target": { "role": "button", "name": "Novo cliente" },
      "caption": "Abra o formulário",
      "narration": "Primeiro, clique em Novo cliente para abrir o formulário." },
    { "action": "fill", "target": { "label": "Nome" }, "value": "Maria Souza",
      "caption": "Preencha o nome" },
    { "action": "click", "target": { "role": "button", "name": "Salvar" },
      "caption": "Salve o cadastro" },
    { "action": "wait", "target": { "text": "Cliente salvo." },
      "caption": "O cliente aparece na lista" }
  ]
}
```

## Campos do roteiro

| Campo | Uso |
| --- | --- |
| `title` | Título do vídeo. Obrigatório. |
| `description` | Nota para quem mantém o roteiro. Não aparece no vídeo. |
| `baseUrl` | Endereço de base para os `goto` relativos. |
| `viewport` | Tamanho da gravação, com largura e altura pares. Padrão: 1280 por 720. |
| `locale` | Idioma do navegador. Padrão: `pt-BR`. |
| `storageState` | Arquivo de sessão do Playwright, relativo ao roteiro, para começar já autenticado. Contém credenciais: mantenha fora do versionamento. |
| `timeout` | Limite de cada ação, em milissegundos. Padrão: 15000. |
| `narration` | Comando que gera a voz. Veja [Narração](#narração). |
| `setup` | Passos executados antes da gravação. Não aceitam capítulo, legenda nem narração. |
| `steps` | Passos gravados. Obrigatório. |

Um texto `${NOME}` em qualquer valor é trocado pela variável de ambiente de mesmo nome. A
gravação para se ela não estiver definida.

## Passos

Um passo gravado é um capítulo, uma ação ou só uma legenda mantida na tela.

- **Capítulo:** `chapter` com o título mostra um cartão sobre a tela desfocada. Aceita
  `description`, uma etiqueta curta em `tag`, como "Correção", e uma lista de textos em
  `items`.
- **Selo:** `badge` num passo de ação fixa um selo no alto da tela, como "Antes", até outro
  passo trocá-lo ou retirá-lo com `""`.
- **Tom:** `tone` dá a cor da etiqueta ou do selo do passo: `before`, `after` ou `neutral`,
  o padrão.
- **Ação:** `action`, com `target` e `value` conforme a tabela.
- **Legenda:** `caption` aparece na base da tela durante o passo, pelo tempo de leitura.
- **Narração:** `narration` é o texto falado no passo. O passo dura pelo menos o áudio.
- **Pausa:** `pause` é o tempo mínimo depois da ação, em milissegundos. Padrão: 700.

| Ação | `target` | `value` | Efeito |
| --- | --- | --- | --- |
| `goto` | | endereço | Abre a página. |
| `click` | sim | | Clica no elemento. |
| `fill` | sim | texto | Digita letra a letra na gravação. |
| `select` | sim | rótulo da opção | Escolhe a opção de uma lista. |
| `check`, `uncheck` | sim | | Marca ou desmarca. |
| `hover` | sim | | Passa o ponteiro sobre o elemento. |
| `press` | opcional | tecla, como `Enter` | Pressiona a tecla no elemento ou na página. |
| `scroll` | sim | | Rola até o elemento ficar visível. |
| `highlight` | sim | | Contorna o elemento e escurece o resto da tela durante o passo, sem clicar. |
| `wait` | | | Espera um de: `target` visível, `url` com o padrão dado ou `value` em milissegundos. |

O `target` informa exatamente uma forma de achar o elemento:

| Forma | Exemplo |
| --- | --- |
| Papel e nome acessível | `{ "role": "button", "name": "Salvar" }` |
| Rótulo do campo | `{ "label": "Nome" }` |
| Texto visível | `{ "text": "Cliente salvo." }` |
| Texto de exemplo do campo | `{ "placeholder": "Buscar" }` |
| Identificador de teste | `{ "testId": "client-form" }` |
| Seletor CSS | `{ "css": "#footer" }` |

`exact: true` exige o texto inteiro em vez de um trecho. Se mais de um elemento
corresponder, a ação falha: torne o alvo mais específico.

O ponteiro animado e o destaque do elemento vêm do Playwright. O gravador esconde o rótulo
técnico de cada ação, porque ele mostra o seletor e não ajuda quem assiste.

## Antes e depois

Um vídeo de mudanças abre as duas versões na mesma gravação, cada uma no seu endereço. Uma
variável por versão evita endereços fixos no roteiro.

```json
{
  "title": "Cadastro de clientes: o que mudou",
  "setup": [{ "action": "goto", "value": "${DEMO_BEFORE_URL}/clientes" }],
  "steps": [
    { "chapter": "Cadastro de clientes", "tag": "O que mudou",
      "items": ["Correção: o nome passa a ser obrigatório", "Novo: busca na lista"] },
    { "chapter": "Nome obrigatório ao salvar", "tag": "Correção", "tone": "before" },
    { "action": "click", "target": { "role": "button", "name": "Salvar" },
      "badge": "Antes", "tone": "before", "caption": "O formulário aceitava salvar sem nome" },
    { "action": "highlight", "target": { "css": "#list li:last-child" },
      "caption": "Um cliente em branco entrava na lista" },
    { "action": "goto", "value": "${DEMO_AFTER_URL}/clientes", "badge": "Depois", "tone": "after" },
    { "action": "click", "target": { "role": "button", "name": "Salvar" } },
    { "action": "highlight", "target": { "text": "Informe o nome do cliente." },
      "caption": "O formulário avisa e nada é salvo" },
    { "chapter": "Busca na lista", "tag": "Novo" },
    { "action": "fill", "target": { "placeholder": "Buscar cliente" }, "value": "mar",
      "badge": "", "caption": "A lista filtra enquanto você digita" }
  ]
}
```

A preparação abre a versão anterior, para o primeiro cartão já aparecer sobre ela. O
`goto` que troca de versão leva o selo novo, e a troca aparece como um corte.

## Narração

Sem `narration.command`, o vídeo sai mudo, só com as legendas. Com ele, o gravador gera um
áudio por passo antes de gravar, mede a duração de cada um e ajusta o ritmo dos passos.

O comando recebe o texto do passo pela entrada padrão, em UTF-8, e grava o áudio no caminho
que substitui `{out}`, um arquivo `.wav`. Qualquer programa que cumpra esse contrato serve,
então trocar de voz é trocar essa linha.

Opção gratuita e local, com o [Piper](https://github.com/OHF-Voice/piper1-gpl):

```text
python -m pip install piper-tts
python -m piper.download_voices pt_BR-faber-medium --data-dir voices
```

```json
"narration": { "command": "python -m piper -m voices/pt_BR-faber-medium.onnx -f {out}" }
```

Para um serviço pago, aponte o comando para um script do projeto que leia o texto da
entrada padrão, chame o serviço e grave o áudio em `{out}`, com a chave numa variável de
ambiente. O texto narrado sai do computador nesse caso: confirme com o usuário antes de
usar um serviço externo.

`record --silent` grava sem voz um roteiro que tem narração, para conferir o percurso sem
gerar os áudios.

## Limites

- O gravador usa o Chromium e grava uma aba. Não grava outras abas, janelas do sistema nem
  aplicativos fora do navegador.
- O antes e o depois aparecem em sequência, não lado a lado.
- Não há zoom automático, trilha sonora nem edição posterior.
- O áudio começa junto com cada passo. Uma narração mais longa que o necessário deixa a
  tela parada: encurte a frase.
