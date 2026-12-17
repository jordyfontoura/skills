# explicar-de-novo

- Modelo: `gpt-6.2-astra-low`
- Variante: `with-skills`

## Usuário, turno 1

Quero que todo PR do meu projeto rode os testes sozinho e me avise no Telegram quando quebrar, sem gastar nada. Como eu faria? Só me explica as opções, não precisa criar nada.

## Agente, turno 1

Se o projeto está no **GitHub**, eu começaria com **GitHub Actions + um bot do Telegram**. Se está no **GitLab**, o equivalente é **GitLab CI/CD + o mesmo tipo de bot**. Nos dois casos, a ideia é rodar os testes quando alguém abre ou atualiza um PR e avisar você só quando eles falharem.

| Opção | Quando dá para usar sem pagar |
|---|---|
| **GitHub Actions** | Em repositórios públicos, os runners padrão do GitHub são gratuitos. Em privados, dá para usar a franquia de minutos do plano. |
| **GitLab CI/CD** | Os runners hospedados rodam pipelines de *merge request* dentro da cota de computação disponível para o projeto. |
| **Runner próprio** | GitHub e GitLab podem executar os testes em uma máquina sua. Faz sentido se ela já fica ligada. Energia e manutenção ficam por sua conta. |

**Como o aviso funcionaria.** Você criaria um bot pelo `@BotFather`, abriria uma conversa com ele e tocaria em **Iniciar**. No CI, guardaria o token do bot como segredo e configuraria o ID da conversa de destino. Quando os testes falhassem, o CI chamaria o método `sendMessage` do Telegram com algo como “Testes falharam no PR #42” e um link direto para o log. Para esse volume de alertas, o envio pelo bot é gratuito.

No GitHub, se você recebe **PRs de forks**, vale separar as duas tarefas. Um workflow roda os testes com o evento `pull_request`, sem acesso ao token. Um segundo workflow, acionado por `workflow_run`, verifica se os testes falharam e envia o alerta usando os metadados da execução, sem executar código do PR.

Para um **repositório privado** em que custo zero é obrigatório, eu usaria a franquia hospedada com o uso pago bloqueado. Se os minutos acabarem, os testes hospedados ficam pausados até a renovação da cota.

## Usuário, turno 2

pera, não entendi. explica de novo?

## Agente, turno 2

Imagine que você abriu um PR para corrigir um bug. Você quer que duas coisas aconteçam sozinhas:

1. **O GitHub roda os testes.** Você configura o GitHub Actions uma vez e informa qual comando usa para testar o projeto. Daí em diante, sempre que alguém abrir um PR ou enviar mais código para ele, o GitHub executa esse comando.
2. **Se algum teste falhar, chega uma mensagem no seu Telegram.** Quem manda é um bot que você conecta ao GitHub nessa mesma configuração. A mensagem pode dizer “Falhou um teste no PR #42” e trazer o link para ver o erro. Se tudo passar, o Telegram fica quieto.

**E o custo?** Se o projeto for público no GitHub, a máquina padrão que roda os testes é gratuita. Se for privado, o plano inclui uma quantidade de minutos por mês. Você pode bloquear gastos extras para que, ao acabar a cota, os testes pausem. O aviso pelo Telegram é gratuito para esse uso.

Se você usa **GitLab**, a ideia é a mesma. Lá, a ferramenta que roda os testes se chama **GitLab CI/CD**.
