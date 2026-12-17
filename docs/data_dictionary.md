# Dicionário de dados (sintéticos)

`data/sample_tickets.csv`

| Coluna | Tipo | Descrição |
|---|---|---|
| id_ticket | string | Identificador do ticket |
| user_id | string | Usuário (fictício) |
| data_criacao | timestamp | Criação do ticket |
| data_encerramento | timestamp | Encerramento do ticket |
| fila | string | Fila de atendimento (`fila_geral`, `fila_financeiro`, `fila_suporte`) |
| tags | string | Tags separadas por `\|`; viram `array<string>` na leitura |
| motivo_encerramento | string | `atendido`, `espera_longa` ou `abandono` |
| atendido_humano | boolean | Se houve atendimento por pessoa |

`saida/resultados.json` e `js/dados.js` são derivados e também sintéticos.
