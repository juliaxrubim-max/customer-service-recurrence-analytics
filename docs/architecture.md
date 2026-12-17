# Arquitetura

```
data/sample_tickets.csv ──► source.le_tickets (tags "a|b" → array)
                              │
        ┌─────────────────────┼──────────────────────┬───────────────────┐
        ▼                     ▼                      ▼                   ▼
 recorrencia.py          espera.py              comparativo.py      (simulacao.py)
 ordens, diária,         marca_sequencias,      tickets × usuários   cenário hipotético
 mensal, janela 30d      sequencias, resumo     por ano              (espelha js/)
        │                     │
        └──────► assunto.py ◄─┘  (retorno pelo mesmo assunto, sem contar a própria sequência)
                              │
          notebooks/analise_recorrencia.py ──► saida/resultados.json ──► js/dados.js ──► index.html
```

- Funções puras sobre DataFrames; nada lê ou grava fora de `source.py` e do notebook.
- `notebooks/_params.py` usa widgets do Databricks se existirem e `argparse` fora dele.
- `simulacao.py` e `js/simulacao.js` implementam o mesmo cálculo; `tests/test_comparativo_simulacao.py` compara os dois via `node`.
