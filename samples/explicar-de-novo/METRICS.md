# Métricas: explicar-de-novo

Gerado por `scripts/samples.py` a partir dos `run.json`. Os tokens de entrada incluem
as instruções do próprio agente; compare variantes do mesmo modelo.

| Modelo | Variante | Entrada | Em cache | Saída | Raciocínio | Ferramentas | Tempo | Palavras | Skills usadas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6.2-astra-low | without-skills | 41.567 | 23.174 | 1.113 | 0 | 0 | 27 s | 506 | — |
| gpt-6.2-astra-low | with-skills | 42.744 | 14.094 | 1.119 | 0 | 0 | 27 s | 484 | — |
| gpt-6.1-sol-medium | without-skills | 44.296 | 36.992 | 1.387 | 112 | 0 | 37 s | 549 | — |
| gpt-6.1-sol-medium | with-skills | 135.780 | 105.088 | 2.196 | 118 | 3 | 59 s | 700 | esclarecer |
