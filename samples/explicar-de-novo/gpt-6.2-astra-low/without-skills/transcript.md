# explicar-de-novo

- Modelo: `gpt-6.2-astra-low`
- Variante: `without-skills`

## Usuário, turno 1

Quero que todo PR do meu projeto rode os testes sozinho e me avise no Telegram quando quebrar, sem gastar nada. Como eu faria? Só me explica as opções, não precisa criar nada.

## Agente, turno 1

Se o projeto está no **GitHub**, eu usaria **GitHub Actions + um bot do Telegram**. Se está no **GitLab**, usaria o **GitLab CI/CD**. Nos dois casos, o fluxo é o mesmo. Ao abrir um PR ou enviar novos commits para ele, a plataforma roda o comando de testes do projeto. Se os testes falharem, o bot manda uma mensagem com o número do PR e o link para o log.

| Opção | Quando dá para manter custo zero |
|---|---|
| **GitHub Actions** | Em repositórios públicos, os runners padrão hospedados pelo GitHub são gratuitos. Em repositórios privados, o uso precisa caber na franquia do plano. |
| **GitLab CI/CD** | Você configura um pipeline de *merge request* e usa os runners hospedados dentro da franquia gratuita disponível para o seu grupo. |
| **Runner próprio** | Uma máquina sua executa os testes. É uma opção se você já tem equipamento ligado e disponível, mas energia e manutenção ficam por sua conta. Evite usar sua máquina pessoal para executar código de PRs externos. |

Para o **Telegram**, você cria um bot pelo `@BotFather`, inicia uma conversa com ele e guarda o token nos segredos da plataforma de CI. A etapa de aviso usa a API gratuita do Telegram para enviar a mensagem ao seu chat. Vale configurar o alerta para **falha dos testes**, para que cancelar uma execução antiga ao atualizar o PR não gere um alarme falso.

Se o projeto aceita **PRs de forks**, há um detalhe importante no GitHub. Rode os testes sem acesso ao token e envie o alerta por um segundo workflow confiável, acionado quando o primeiro terminar. Esse segundo workflow só precisa ler o resultado e mandar a mensagem, sem executar código do PR.

Para um **repositório privado** em que custo zero é obrigatório, confira também se a cobrança por minutos extras está bloqueada. Assim, se a franquia acabar, os testes aguardam a renovação ou um runner próprio e você evita uma cobrança inesperada.

## Usuário, turno 2

pera, não entendi. explica de novo?

## Agente, turno 2

Pensa assim: hoje você roda os testes para ver se uma mudança quebrou alguma coisa. Com a automação, o GitHub faz isso por você.

1. Você abre um PR com uma mudança, ou envia mais mudanças para um PR aberto.
2. O **GitHub Actions** roda o mesmo comando de testes que você rodaria no seu computador.
3. Se os testes passarem, aparece um ✅ no PR. Se falharem, um bot manda uma mensagem no seu Telegram, tipo “Os testes do PR #42 falharam”, com um link para ver o erro.

Você configura isso **uma vez**. O GitHub Actions roda os testes e o bot entrega o aviso.

**Quanto custa?** O aviso no Telegram é gratuito. Se o projeto é público no GitHub, rodar os testes em uma máquina Linux padrão do GitHub também é grátis. Se é privado, há uma franquia mensal gratuita. Para garantir custo zero, deixe bloqueada a cobrança por uso extra.

Se o projeto estiver no GitLab, a ideia é a mesma. Lá, a ferramenta que roda os testes se chama **GitLab CI/CD**.
