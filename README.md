# Recorrência de atendimentos e eficiência operacional

Investigação analítica sobre o aumento de **transbordos** (passagem do chatbot para atendimento humano) e como transformar o achado em **priorização estratégica**: da pergunta “por que os tickets cresceram?” à descoberta de que **ticket não é usuário**, e de ali a um conjunto de oportunidades de melhoria para o planejamento do trimestre seguinte.

> **Dados sintéticos.** Todo número deste repositório vem de um gerador com semente fixa (`scripts/gera_dados_sinteticos.py`). Não há dado, nome, tabela ou regra de cliente. Nenhuma economia financeira nem redução de transbordo foi medida: o simulador é um cenário hipotético.

**Demonstração interativa:** https://juliaxrubim-max.github.io/customer-service-recurrence-analytics/ (GitHub Pages; ou abra `index.html` localmente).

## A história

1. **Crescimento de tickets.** O volume de atendimentos humanos de um grande canal de chatbot cresceu bastante de um ano para o outro.
2. **Hipótese do crescimento natural.** O canal crescia ~1–2% ao mês (~20% em 12 meses): o volume absoluto, sozinho, engana.
3. **Tickets × usuários únicos.** Ao separar os dois, o número de pessoas que pediram atendimento humano *não* acompanhou os tickets (no caso real, foi menor no ano mais recente). O foco passa a ser **recorrência**.
4. **Três mecanismos** investigados: multiplicação de tickets na espera, retorno pelo mesmo assunto, e jornadas/notificações que levavam ao atendimento humano onde havia resolução automatizada possível.
5. **Comunicação executiva:** apresentação para lideranças de operação de atendimento humano e inovação, com cerca de **30 oportunidades de melhoria** em níveis de esforço diferentes, para avaliação no planejamento trimestral do cliente.

O que **não** foi medido: o acompanhamento quantitativo pós-implementação não fez parte do escopo, então não se atribui economia comprovada nem redução comprovada de transbordos.

## Demonstrações (em `index.html`)

| | |
|---|---|
| ![tickets x usuários](docs/imagens/tickets-vs-usuarios.png) | ![multiplicação](docs/imagens/demo-multiplicacao-espera.png) |
| ![recorrência temporal](docs/imagens/demo-recorrencia-temporal.png) | ![tags](docs/imagens/demo-tags-arrays.png) |
| ![simulador](docs/imagens/simulador-financeiro.png) | |

- **Multiplicação na espera:** limite de espera, tempo até haver atendente e tempo até pedir de novo geram N tickets para 1 necessidade.
- **Recorrência temporal:** mesmo dia, até 30 dias, período todo, e novo × recorrente por mês.
- **Comparação de arrays de tags:** `array_intersect` e a flag `mesmo_assunto` (um sinal, não uma prova).
- **Simulador financeiro:** custo de 12 meses com e sem redução percentual de tickets, com premissas editáveis e fictícias.

## Estrutura

```
src/            pacote PySpark (recorrência, espera, assunto, comparativo, simulação)
notebooks/      analise_recorrencia.py (Databricks ou local)
scripts/        gerador de dados sintéticos e exportação para a página
js/             simulacao.js (mesmo cálculo do Python) e dados.js (gerado)
exemplos/       versão original monolítica, preservada para comparação
tests/          31 testes, incluindo regressão contra o original
docs/           arquitetura, regras, dicionário de dados, original × demonstrativo
index.html      demonstração interativa
```

## Como rodar

```bash
pip install -r requirements.txt
python scripts/gera_dados_sinteticos.py            # data/sample_tickets.csv
python notebooks/analise_recorrencia.py            # saida/resultados.json
python scripts/exporta_dados_js.py                 # js/dados.js (usado por index.html)
pytest                                             # 31 testes (~25 s, Spark local)
```

Requer Java para o Spark local. Os testes de paridade Python × JavaScript usam `node` (e são ignorados se `js/simulacao.js` não existir).

## Decisões de método

- **Recorrência diária fiel ao original:** retorno exige criação *estritamente posterior* ao primeiro ticket do dia; tickets no mesmo instante não contam. Há teste de regressão contra o código original (`exemplos/`).
- **Desempate determinístico:** na ordem do usuário, empates de horário são resolvidos por `id_ticket`.
- **Espera ≠ recorrência:** tickets da mesma sequência de espera têm as mesmas tags por construção; o retorno “pelo mesmo assunto” exclui a própria sequência e conta a partir do último ticket dela.
- **Detecção de sequências de espera é uma reconstrução demonstrativa** (continuação se o anterior foi encerrado por espera longa e o novo veio até 15 min depois). O método usado no trabalho real não está neste repositório.
- **Tag em comum é sinal, não prova** de problema não resolvido.

## Limites

- Dados sintéticos: os percentuais exibidos (ex.: +13% tickets, −14% usuários únicos) foram desenhados para exercitar o método.
- Spark local, volume pequeno: não houve teste de escala.
- Simulação financeira hipotética, sem medição de resultado.

Veja também [`docs/`](docs/).
