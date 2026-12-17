# Backup diário

`backup.py` copia as pastas listadas em `config.json` para o disco externo e mantém os
últimos 7 dias. O Agendador de Tarefas do Windows roda o script todo dia às 23h:

```text
python backup.py
```

O script registra o início, as cópias, a remoção de backups antigos e o resultado em
`logs/backup.log`, ao lado de `backup.py`, mesmo quando roda sem janela. Cada entrada
tem data, hora e nível (`INFO` ou `ERROR`); os erros incluem os detalhes da exceção.
O arquivo gira ao atingir 5 MiB, mantendo até 3 arquivos anteriores.

O código de saída é 0 em caso de sucesso e 1 quando há falha de cópia, configuração
ou execução (incluindo a limpeza de backups antigos). A conta usada pelo Agendador
de Tarefas precisa ter permissão para criar e escrever na pasta `logs`. Se não for
possível iniciar o log, o script escreve o erro na saída de erros e retorna 1 antes
de iniciar o backup.
