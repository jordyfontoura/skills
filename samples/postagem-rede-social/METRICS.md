# Métricas: postagem-rede-social

Gerado por `scripts/samples.py` a partir dos `run.json`. Os tokens de entrada incluem
as instruções do próprio agente; compare variantes do mesmo modelo.

| Modelo | Variante | Entrada | Em cache | Saída | Raciocínio | Ferramentas | Tempo | Palavras | Skills usadas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| opus-5.5-medium | without-skills | 10.172 | 4.428 | 707 | 50 | 0 | 11 s | 253 | — |
| opus-5.5-medium | with-skills | 29.628 | 17.157 | 1.599 | 838 | 1 | 19 s | 228 | redigir |
| gpt-6.1-sol-medium | without-skills | 12.418 | 10.112 | 172 | 0 | 0 | 9 s | 122 | — |
| gpt-6.1-sol-medium | with-skills | 40.904 | 32.065 | 284 | 0 | 4 | 15 s | 117 | escrever-claro |
