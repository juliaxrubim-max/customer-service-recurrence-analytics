# Original × demonstrativo

| | Original (trabalho real) | Este repositório |
|---|---|---|
| Dados | Tabela de tickets encerrados do cliente | CSV sintético, semente fixa |
| Estrutura | Script único em notebook | Pacote com funções, notebook e testes |
| Recorrência diária | Janelas por usuário/dia e usuário/mês, joins e agregações | Mesma lógica, preservada em `exemplos/` e coberta por teste de regressão |
| Desempate de horário | Só por data de criação | Também por `id_ticket` (ordem determinística) |
| Janela de 30 dias | Descrita na análise | Implementada (`retornos_janela`) |
| Multiplicação na espera | Identificada nos dados | **Reconstrução demonstrativa** (regra explícita e parametrizável) |
| Tickets × usuários | Comparação entre anos | `comparativo.py` |
| Resultados | Apresentação executiva com ~30 oportunidades | Números **sintéticos**; sem economia ou redução de transbordo atribuídas |
