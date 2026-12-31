# Segurança

## Relatar uma vulnerabilidade

Use o [relato privado de vulnerabilidades do GitHub](https://github.com/jordyfontoura/skills/security/advisories/new).
Não abra uma issue pública. Inclua a skill ou o arquivo afetado, o agente e a versão usados,
os passos para reproduzir e o efeito observado.

Considere vulnerabilidade, entre outros casos:

- Instruções numa skill que levem o agente a ler segredos, enviar dados para fora
  do projeto ou executar ações sem a autorização pedida.
- Texto oculto, como comentários HTML ou caracteres invisíveis, que mude o comportamento do agente.
- Componentes executáveis no plugin, como hooks, servidores MCP ou binários.

## Modelo de ameaça

As skills são instruções em Markdown que o agente segue com as permissões que você concedeu a
ele. Elas não substituem as permissões, confirmações e sandboxes do Claude Code, do Codex ou de
outra ferramenta. Mantenha as confirmações ativas para comandos com efeitos externos.

O plugin contém apenas skills e manifestos. O `check.py` recusa hooks, servidores MCP
ou LSP, binários e caracteres invisíveis, e a CI roda essa verificação em cada PR.

Algumas skills podem levar o agente a agir fora do repositório quando você autoriza:

| Skill | Efeito possível |
| --- | --- |
| `delegar`, `subir-regua`, `representante`, `revezar` | Início de outros agentes, que podem receber contexto do projeto. |
| `gerente` | Mergeia PRs, publica em produção quando o projeto diz como, muda CI por PR, apaga branches mergeadas, aprova propostas técnicas, abre threads para tarefas dos projetos e inicia agentes para conferir cada ação e para bancas de `criticar`. Deixa com o usuário as decisões de produto. Sem o arquivo de autonomia na branch principal, ou na fase de observação, só observa. |
| `aproveitar` | Trabalho sem aprovação a cada passo: inicia outros agentes, altera arquivos e faz commits locais numa branch própria. Não publica nem apaga. |
| `pesquisar` | Acesso à internet. |
| `atualizar-harness` | Leitura da origem desta coleção na rede. |

## Atualizações

Uma atualização do plugin muda as instruções que seus agentes seguem. Trate-a como uma
atualização de código: leia o [CHANGELOG](CHANGELOG.md) ou o diff antes. No Claude Code, a
atualização automática de marketplaces de terceiros vem desligada por padrão. Para fixar uma
versão, adicione o marketplace com uma tag, por exemplo `jordyfontoura/skills#v0.1.0`.
