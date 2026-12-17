# Métricas: proposta-e-aprovacao-parcial

Gerado por `scripts/samples.py` a partir dos `run.json`. Os tokens de entrada incluem
as instruções do próprio agente; compare variantes do mesmo modelo.

| Modelo | Variante | Entrada | Em cache | Saída | Raciocínio | Ferramentas | Tempo | Palavras | Skills usadas |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6.2-astra-low | without-skills | 184.416 | 175.155 | 1.687 | 0 | 5 | 48 s | 275 | — |
| gpt-6.2-astra-low | with-skills | 199.217 | 164.837 | 2.159 | 0 | 5 | 55 s | 354 | propor |
| gpt-6.1-sol-medium | without-skills | 254.284 | 231.424 | 3.617 | 52 | 6 | 108 s | 313 | — |
| gpt-6.1-sol-medium | with-skills | 244.519 | 208.208 | 4.022 | 32 | 8 | 99 s | 336 | propor |
