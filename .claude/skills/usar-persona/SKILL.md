---
name: usar-persona
description: Envia commits e abre PRs no GitHub como uma persona dos agentes, um GitHub App com nome e foto próprios, para que a pessoa revise e aprove pelo próprio usuário. Traz o comando `agentes`, que roda `git` e `gh` como a persona sem mudar a conta da pessoa. Use quando o projeto ou a pessoa pedir que commits, pushes e PRs saiam pela persona, ou para criar e instalar uma. Não autoriza commit, push, PR, aprovação nem merge por si.
license: Apache-2.0
---

# Usar a persona dos agentes

O GitHub não deixa ninguém aprovar um PR aberto pela própria conta. Com a persona, o PR sai
em nome dos agentes e a pessoa responsável revisa de verdade.

Esta skill diz com qual identidade agir. O que fazer continua dependendo do pedido e das
regras do projeto: ela não autoriza enviar, publicar, aprovar nem mesclar.

## Trabalhar como a persona

Rode `agentes status` na pasta do projeto. Se ele mostrar a persona e o repositório, use o
comando `agentes` antes de tudo que grava autoria ou escreve no GitHub:

```text
agentes git commit -m "..."
agentes git push -u origin minha-branch
agentes gh pr create --draft ...
```

- `git commit`, `merge`, `rebase` e `cherry-pick` gravam o autor no computador, então também
  passam pelo comando. Antes de enviar, confira com `git log --format='%an %s' <base>..HEAD`.
- Leituras, como `git status`, `git diff` e `gh pr view`, podem ser feitas sem ele.
- Diga na descrição do PR quem pediu a mudança e responde por ela. O autor visível é o bot,
  e essa informação deixa de aparecer sozinha.
- Mantenha as linhas de atribuição que o projeto ou a ferramenta pedir, como `Co-Authored-By`.

O GitHub não aceita anexos enviados por um App: `agentes gh pr create --attach` falha com
"unsupported authentication type". Abra o PR sem o anexo e peça à pessoa que o inclua, ou
rode `gh pr edit <número> --attach` pela conta dela se o projeto permitir. O autor do PR não
muda.

Se o comando faltar ou falhar, não troque para a conta da pessoa por conta própria. Siga o
que o projeto definir para esse caso; sem definição, pare e avise. Não troque também o autor
de commits que já existem nem reabra PRs antigos para mudar a autoria.

Nunca aprove um PR nem use a conta da pessoa para aprovar o que a persona abriu: a revisão
perderia o sentido.

## Criar uma persona

Só quando a pessoa pedir. Cada pessoa tem a própria: a chave vale para todos os repositórios
em que o App estiver instalado, então não a compartilhe.

1. Instale o comando numa pasta do `PATH`:
   `node <pasta desta skill>/agentes.mjs comando ~/.local/bin`.
2. Rode `agentes criar "<nome>"` em segundo plano e entregue à pessoa o endereço mostrado. Ele
   só abre no computador em que o comando roda. O nome tem até 34 caracteres e precisa ser
   único no GitHub.
3. A pessoa confirma no GitHub e escolhe os repositórios. Recomende "Only select repositories".
4. Rode `agentes status` no projeto para conferir o acesso.

O App nasce privado e só pode ser instalado na conta de quem o criou. Para um repositório de
outra pessoa ou organização, a dona do App precisa torná-lo público nas configurações dele.

Antes de instalar num repositório, confira se a branch principal exige PR com aprovação. Sem
essa proteção, a persona consegue enviar direto para ela. Não inclua o App nas exceções da
regra.

## O que o comando faz

- Pede ao GitHub, a cada uso, uma credencial de até 1 hora, só para o repositório atual, e a
  cancela no fim.
- Passa a identidade e a credencial ao `git` ou ao `gh` só naquele processo. A configuração e
  o login da pessoa não mudam.
- Guarda a chave em `~/.agentes`, legível só pela pessoa. Para usar outra persona, aponte
  `AGENTES_HOME` para outra pasta.

A persona separa identidades, não é uma barreira de segurança: um agente que roda na conta da
pessoa ainda alcança o login dela. Se a chave vazar, revogue-a nas configurações do App.

Nunca mostre, copie para a conversa nem versione a chave ou uma credencial.
