# Regras de negócio e definições

| Termo | Definição usada |
|---|---|
| Ticket | Um registro de atendimento humano solicitado a partir do chatbot |
| Usuário único | `user_id` distinto no período |
| Recorrente (dia) | Segundo ticket em diante do mesmo usuário no mesmo dia (`ordem_dia > 1`) |
| Recorrente (mês) | Segundo ticket em diante do usuário no mesmo mês |
| Retorno (diária) | Ticket do mesmo usuário e dia, criado **estritamente depois** do primeiro do dia |
| Janela de N dias | `primeiro.data ≤ retorno.data ≤ primeiro.data + N` (dias corridos); “até N dias” exclui o mesmo dia |
| Mesma fila | `fila` igual à do primeiro ticket |
| Mesmo assunto | `size(array_intersect(tags_1, tags_2)) > 0`. **Sinal, não prova** |
| Sequência de espera | Tickets encadeados: o anterior foi encerrado por `espera_longa` e o novo foi criado entre 0 e 15 min após o encerramento |
| Tickets extras | `tickets − 1` por sequência: o que a multiplicação adiciona sobre a necessidade real |
| Retorno pelo mesmo assunto | Dias até o próximo ticket do usuário (fora da sequência) com tag em comum, medido a partir do último ticket da sequência |

## Simulação financeira
`volume(m) = tickets × (1 + crescimento)^(m−1)`; com redução `r`, `volume × (1 − r)` a partir do mês de início. Custo = volume × custo unitário. É um cenário: não mede resultado.
