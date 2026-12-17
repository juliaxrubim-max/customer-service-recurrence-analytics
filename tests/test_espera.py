from tests.conftest import cria
from src.espera import marca_sequencias, sequencias, resumo_espera
from src.assunto import retornos_mesmo_assunto, distribuicao


def _cadeia():
    # usuário a: 3 tickets encadeados pela espera (gaps 2 e 5 min) + 1 ticket separado dias depois
    return [
        ("1", "a", "2026-06-01 10:00:00", "2026-06-01 10:10:00", "f", ["x"], "espera_longa", False),
        ("2", "a", "2026-06-01 10:12:00", "2026-06-01 10:25:00", "f", ["x"], "espera_longa", False),
        ("3", "a", "2026-06-01 10:30:00", "2026-06-01 10:50:00", "f", ["x"], "atendido", True),
        ("4", "a", "2026-06-05 09:00:00", "2026-06-05 09:10:00", "f", ["x"], "atendido", True),
        ("5", "b", "2026-06-01 11:00:00", "2026-06-01 11:10:00", "f", ["y"], "atendido", True),
    ]


def test_cadeia_de_espera_vira_uma_sequencia(spark):
    s = {r.user_id + str(r.tickets): r for r in sequencias(marca_sequencias(cria(spark, _cadeia()))).collect()}
    assert set(s) == {"a3", "a1", "b1"}
    assert s["a3"].multiplicada and not s["a1"].multiplicada


def test_intervalo_maior_que_o_limite_quebra_a_sequencia(spark):
    l = [("1", "a", "2026-06-01 10:00:00", "2026-06-01 10:10:00", "f", ["x"], "espera_longa", False),
         ("2", "a", "2026-06-01 10:40:00", "2026-06-01 10:50:00", "f", ["x"], "atendido", True)]  # 30 min depois
    assert sequencias(marca_sequencias(cria(spark, l), 15)).count() == 2
    assert sequencias(marca_sequencias(cria(spark, l), 45)).count() == 1


def test_so_continua_se_o_anterior_foi_espera_longa(spark):
    l = [("1", "a", "2026-06-01 10:00:00", "2026-06-01 10:10:00", "f", ["x"], "atendido", True),
         ("2", "a", "2026-06-01 10:12:00", "2026-06-01 10:20:00", "f", ["x"], "atendido", True)]
    assert sequencias(marca_sequencias(cria(spark, l))).count() == 2


def test_resumo_espera(spark):
    r = resumo_espera(sequencias(marca_sequencias(cria(spark, _cadeia()))))
    assert r == {"sequencias": 3, "tickets": 5, "sequencias_multiplicadas": 1, "maximo_tickets_em_uma_sequencia": 3,
                 "tickets_extras": 2, "pct_tickets_extras": 40.0}


def test_assunto_ignora_tickets_da_mesma_sequencia(spark):
    m = marca_sequencias(cria(spark, _cadeia()))
    prox = {r.id_ticket: r.dias_ate_retorno for r in retornos_mesmo_assunto(m).collect()}
    assert prox == {"3": 4}                      # só o último da cadeia retorna (ticket 4, +4 dias)
    com = {r.id_ticket: r.dias_ate_retorno for r in retornos_mesmo_assunto(m, excluir_mesma_sequencia=False).collect()}
    assert com["1"] == 0 and com["2"] == 0 and com["3"] == 4


def test_distribuicao_por_faixa():
    from pyspark.sql import SparkSession
    s = SparkSession.getActiveSession()
    df = s.createDataFrame([("a", 0), ("b", 3), ("c", 20), ("d", 45)], "id_ticket string, dias_ate_retorno int")
    assert distribuicao(df, 10) == {"mesmo_dia": 1, "1_a_7_dias": 1, "8_a_30_dias": 1, "mais_de_30_dias": 1, "sem_retorno": 6}


def test_limite_do_intervalo_e_inclusivo(spark):
    l = [("1", "a", "2026-06-01 10:00:00", "2026-06-01 10:10:00", "f", ["x"], "espera_longa", False),
         ("2", "a", "2026-06-01 10:25:00", "2026-06-01 10:30:00", "f", ["x"], "atendido", True)]   # exatamente 15 min
    assert sequencias(marca_sequencias(cria(spark, l), 15)).count() == 1


def test_ticket_criado_antes_do_encerramento_anterior_nao_continua(spark):
    l = [("1", "a", "2026-06-01 10:00:00", "2026-06-01 10:30:00", "f", ["x"], "espera_longa", False),
         ("2", "a", "2026-06-01 10:20:00", "2026-06-01 10:40:00", "f", ["x"], "atendido", True)]   # sobreposição: gap negativo
    assert sequencias(marca_sequencias(cria(spark, l), 15)).count() == 2
