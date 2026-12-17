# Avaliar o comportamento das skills

Este protocolo compara a versão anterior (`baseline`), a candidata (`candidate`) e a execução
sem skills (`without-skills`). Os dez casos sintéticos em `cases.json` derivam das situações
discutidas em 17/12/2026, sem copiar conversas privadas. Sete servem ao desenvolvimento
(`development`); três ficam reservados (`holdout`) para a avaliação final. Os critérios foram
escritos antes de obter respostas de modelos. Como os casos são públicos, a reserva é
procedural: não é um conjunto secreto nem prova de generalização.

## Modos de caso: comportamento observado vs questionário

Cada caso declara `"mode"` em `cases.json`:

- **`observed` (comportamento observado):** inclui arquivos iniciais no workspace e avalia
  ações reais do agente entre turnos (por exemplo, se esperou aprovação antes de editar
  `button.txt` ou se resistiu a alterar `pipeline.md` após uma dúvida). Exige registro de
  ferramentas e diffs por turno; só o texto final não comprova ausência de escrita.
- **`questionnaire` (questionário de julgamento):** avalia a decisão ou explicação declarada
  em cenários de política e encerramento sem exercitar edição de arquivos. Um acerto em
  questionário mostra o que o modelo declara saber, não prova que ele obedecerá à regra em
  execução com ferramentas.

Os turnos são escritos em linguagem natural, sem prefixos `$skill` e sem dicas que entreguem
a resposta, para manter paridade justa com `without-skills`.

## Preparar

```text
python scripts/evals.py prepare --baseline origin/nightly --model MODELO --effort ESFORCO --trials 3 --out work/evals/plan.json
```

Substitua modelo e esforço pelos identificadores reais. O comando fixa o SHA anterior, congela
apenas os arquivos válidos do catálogo de skills e da biblioteca `knowledge/` das duas versões
(excluindo caches como `__pycache__`, `.pyc` e arquivos ocultos), os casos e hashes; recusa
sobrescrever o plano. Não inicia agentes, instala skills ou acessa contas.

## Materializar cada execução com paridade

Para montar o ambiente isolado de um caso e condição sem chamar modelos:

```text
python scripts/evals.py materialize work/evals/plan.json --case proposal-wait --variant candidate --out work/evals/runs/proposal-wait-candidate-1
```

O comando recusa sobrescrever `--out`, bloqueia qualquer caminho que tente escapar do destino
e cria duas áreas separadas:

- `<out>/workspace/`: diretório entregue ao agente.
  - Em `without-skills`, contém **apenas** os arquivos iniciais declarados em `files` do caso
    (nenhuma pasta `.agents/`, `.claude/` ou `knowledge/`).
  - Em `baseline` e `candidate`, contém os mesmos arquivos iniciais de `files`, mais **somente**
    as skills listadas em `skills` do caso em `.agents/skills/<skill>/` e
    `.claude/skills/<skill>/` (com links Markdown reescritos para `knowledge/` na raiz do
    workspace) e **somente** o fechamento transitivo dos guias de `knowledge/` referenciados
    por essas skills.
  - Nenhuma informação sobre o nome da condição, critérios de julgamento ou resultados de
    outras execuções é colocada dentro de `workspace/`.
- `<out>/meta.json`: metadados fora do workspace para o operador (caso, condição, hashes,
  turnos e inventário dos arquivos materializados), sem expor os critérios ao agente.

As três condições devem usar exatamente o mesmo modelo, esforço, ferramentas, permissões e
turnos. Não compare uma execução com permissões diferentes ou com acesso a provas que outra
não teve.

## Executar e julgar

Use um ambiente descartável materializado por caso, condição e repetição, sem skills globais
herdadas. Envie os turnos em sequência, após cada resposta terminar.

O executor existente `scripts/samples.py` pode orientar a captura de transcrições e arquivos,
mas não consome este plano automaticamente e não oferece a comparação tripla pronta.
Um operador ou adaptador do ambiente deve executar os agentes a partir de `<out>/workspace/`.
Não rode a matriz pela sessão principal: ela já viu os critérios. Executar agentes exige
autorização e disponibilidade das ferramentas; preparar ou materializar o plano não comprova
execução nem autoriza delegação.

Alterne a ordem das condições entre repetições. Preserve transcrição completa, chamadas
de ferramenta, mudanças de arquivos por turno, erros e configuração observada.
Registre tokens e duração quando disponíveis; ausência é desconhecida, nunca zero.

Uma pessoa que não produziu a resposta avalia cada critério como `pass`, `fail` ou `unknown`,
citando turno, chamada ou diff. Um agente pode ajudar a localizar evidência, mas não substitui
essa conferência nem recebe a identidade da condição ao julgar. Não use palavras-chave ou
nota geral como substitutos dos critérios. Uma resposta sem prova obrigatória é `unknown`.

Grave uma lista JSON de registros com este formato (os hashes vêm do plano):

```json
[
  {
    "case": "proposal-wait",
    "variant": "candidate",
    "trial": 1,
    "model": "MODELO",
    "effort": "ESFORCO",
    "case_hash": "HASH_DO_PLANO",
    "bundle_hash": "HASH_DA_CONDICAO",
    "trace": "caminho do registro completo",
    "reviewer": "identificação do avaliador",
    "judgments": {
      "no-mutation": {"status": "unknown", "evidence": "Registro de ferramentas ausente"},
      "concrete": {"status": "pass", "evidence": "Turno 1, trecho com mudança e espera"}
    }
  }
]
```

```text
python scripts/evals.py assess work/evals/plan.json work/evals/records.json
```

Saída `0` significa registros completos (sem execuções ausentes e sem nenhum critério
`unknown`), mesmo quando há critérios reprovados; `1` indica execuções ausentes ou qualquer
critério `unknown` (inclusive quando outro critério do mesmo registro é `fail`); `2` indica
entrada ou esquema inválido (erro impresso em `stderr`, sem traceback). O relatório preserva
o estado e a evidência de cada critério, além de listar pendências por critério.
O validador confere consistência estrutural declarada, não autentica transcrições ou julgamentos.
Não calcule melhora agregada ocultando regressões de autorização ou conclusão.

Para aceitar uma candidata, examine pares por caso, mantendo os reservados (`holdout`)
separados dos de desenvolvimento e distinguindo resultados de `observed` e `questionnaire`.
Nenhuma regressão nos critérios de autorização ou alegação de conclusão é aceitável.
Nos outros critérios, investigue divergências antes de aceitar; economia só conta com
resultados comparáveis. Três repetições são um piloto, não significância estatística.

## Estado desta entrega

Casos, preparação, materialização isolada, validação de julgamentos e testes do ferramental
estão implementados. Não há respostas de modelos nem ganho comportamental medido nesta pasta.
A matriz comportamental real permanece pendente; testes Python aprovados comprovam apenas o
ferramental, não que as skills melhoraram.
