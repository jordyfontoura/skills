# Métricas: pesquisar-antes-de-decidir

Gerado por `scripts/samples.py` a partir dos `run.json`. Os tokens de entrada incluem
as instruções do próprio agente; compare variantes do mesmo modelo.

| Modelo | Variante | Entrada | Em cache | Saída | Raciocínio | Ferramentas | Tempo | Palavras | Skills usadas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6.2-astra-low | without-skills | 34.286 | 28.123 | 900 | 0 | 2 | 33 s | 507 | — |
| gpt-6.2-astra-low | with-skills | 58.785 | 49.333 | 968 | 0 | 5 | 37 s | 510 | pesquisar |
| gpt-6.1-sol-medium | without-skills | 152.181 | 117.006 | 1.565 | 23 | 8 | 52 s | 670 | — |
| gpt-6.1-sol-medium | with-skills | 187.584 | 148.246 | 1.903 | 44 | 10 | 60 s | 775 | pesquisar |
