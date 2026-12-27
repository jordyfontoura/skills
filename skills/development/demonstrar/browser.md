# Gravar no navegador

O gravador [record.mjs](record.mjs) acompanha esta skill e grava aplicações que rodam no
navegador. Use-o quando o projeto não tiver um gravador próprio.

## Requisitos

- Node.js e o Playwright 1.59 ou mais recente, instalado no projeto de onde o comando roda.
- `ffmpeg` e `ffprobe` no PATH, para o MP4, a narração e os quadros de conferência. Sem
  eles o vídeo sai em WebM, mudo.

Acrescentar o Playwright ao projeto é uma mudança de dependência: faça só se o pedido
permitir. Caso contrário, rode o gravador a partir de uma pasta de trabalho fora do
versionamento que tenha o Playwright instalado.

## Roteiro

O roteiro é um arquivo JSON com a preparação, que não é gravada, e os passos gravados. O
formato, as ações, o antes e depois e a narração estão em [storyboard.md](storyboard.md).
Sem local combinado, guarde-o em `demos/`.

- Deixe o login e a navegação inicial em `setup`.
- Aponte os elementos pelo que a pessoa vê: papel e nome, rótulo ou texto. Use seletor CSS
  só quando não houver alternativa.
- Depois de uma ação que carrega algo, acrescente um passo `wait` pelo resultado visível.
- Credenciais entram como `${DEMO_PASSWORD}`, lidas do ambiente.
- Numa demonstração de mudanças, use um capítulo com `tag` por mudança, `badge` para o
  antes e o depois e `highlight` para apontar o que mudou.

## Comandos

```text
node <pasta desta skill>/record.mjs check <roteiro.json>
node <pasta desta skill>/record.mjs record <roteiro.json> --out <video.mp4>
```

`check` confere o formato e lista as variáveis de ambiente que faltam, sem abrir o
navegador. `record` executa a preparação, grava os passos sem abrir janela e escreve, ao
lado do vídeo, um relatório `.report.json` com o início e o fim de cada passo e uma pasta
`.frames` com um quadro por passo.

Se um passo falhar, o comando termina com erro, informa o passo e guarda o que foi gravado
até ali em `.failed.mp4`.

Leia os avisos do relatório. Um vídeo acima de 10 MB passa do limite de anexo de vídeo do
GitHub nos planos gratuitos.
