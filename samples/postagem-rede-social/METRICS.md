# Métricas: postagem-rede-social

Gerado por `scripts/samples.py` a partir dos `run.json`. Os tokens de entrada incluem
as instruções do próprio agente; compare variantes do mesmo modelo.

| Modelo | Variante | Entrada | Em cache | Saída | Raciocínio | Ferramentas | Tempo | Palavras | Skills usadas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6.2-astra-low | without-skills | 13.767 | 0 | 189 | 0 | 0 | 10 s | 138 | — |
| gpt-6.2-astra-low | with-skills | 14.143 | 11.648 | 152 | 0 | 0 | 9 s | 108 | — |
| gpt-6.1-sol-medium | without-skills | 12.418 | 10.112 | 172 | 0 | 0 | 9 s | 122 | — |
| gpt-6.1-sol-medium | with-skills | 40.904 | 32.065 | 284 | 0 | 4 | 15 s | 117 | escrever-claro |
