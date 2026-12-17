from tests.conftest import cria
from src.recorrencia import recorrencia_diaria, resumo_mensal, retornos_janela, adiciona_ordens


def _linhas():
    return [
        ("1", "a", "2026-06-01 10:00:00", "2026-06-01 10:10:00", "f1", ["x", "y"], "atendido", True),
        ("2", "a", "2026-06-01 15:00:00", "2026-06-01 15:10:00", "f1", ["y"], "atendido", True),      # mesmo dia, mesma fila, assunto comum
        ("3", "a", "2026-06-01 18:00:00", "2026-06-01 18:10:00", "f2", ["z"], "atendido", True),      # mesmo dia, outra fila, outro assunto
        ("4", "a", "2026-06-20 09:00:00", "2026-06-20 09:10:00", "f1", ["x"], "atendido", True),      # +19 dias, assunto comum
        ("5", "a", "2026-08-30 09:00:00", "2026-08-30 09:10:00", "f1", ["x"], "atendido", True),      # +90 dias
        ("6", "b", "2026-06-02 10:00:00", "2026-06-02 10:10:00", "f1", ["x"], "atendido", True),
    ]


def test_diaria_conta_retornos_mesma_fila_e_assunto(spark):
    r = {(l.user_id, str(l.data)): l for l in recorrencia_diaria(cria(spark, _linhas())).collect()}
    a = r[("a", "2026-06-01")]
    assert (a.quantidade_retornos, a.retornos_mesma_fila, a.retornos_mesmo_assunto) == (2, 1, 1)
    assert a.recorrente == 1 and a.novo == 0
    b = r[("b", "2026-06-02")]
    assert (b.quantidade_retornos, b.recorrente, b.novo) == (0, 0, 1)


def test_diaria_um_registro_por_usuario_dia(spark):
    df = recorrencia_diaria(cria(spark, _linhas()))
    assert df.count() == 4  # a em 3 dias distintos (01/06, 20/06, 30/08) + b


def test_empate_de_horario_e_resolvido_por_id(spark):
    l = [("2", "a", "2026-06-01 10:00:00", None, "f1", ["x"], "atendido", True),
         ("1", "a", "2026-06-01 10:00:00", None, "f1", ["x"], "atendido", True)]
    o = {r.id_ticket: r.ordem_dia for r in adiciona_ordens(cria(spark, l)).collect()}
    assert o == {"1": 1, "2": 2}


def test_resumo_mensal_tickets_e_usuarios(spark):
    r = {x.mes: x for x in resumo_mensal(cria(spark, _linhas())).collect()}
    assert (r["2026-06"].tickets, r["2026-06"].usuarios_unicos, r["2026-06"].usuarios_recorrentes) == (5, 2, 1)
    assert r["2026-08"].tickets == 1 and r["2026-08"].usuarios_recorrentes == 0
    assert r["2026-06"].tickets_por_usuario == 2.5


def test_janela_30_dias(spark):
    r = {x.user_id: x for x in retornos_janela(cria(spark, _linhas()), 30).collect()}
    a = r["a"]
    assert a.retornos_mesmo_dia == 2          # tickets 2 e 3
    assert a.retornos_ate_30_dias == 1        # ticket 4 (+19 d); ticket 5 (+90 d) fica fora
    assert a.retornos_mesmo_assunto == 2      # dentro da janela: tickets 2 (y) e 4 (x) compartilham tag com o primeiro (x,y); o 5 está fora
    assert r["b"].retornos_mesmo_dia == 0 and r["b"].retornos_ate_30_dias == 0


def test_janela_inclui_o_limite(spark):
    l = [("1", "a", "2026-06-01 10:00:00", None, "f", ["x"], "atendido", True),
         ("2", "a", "2026-07-01 10:00:00", None, "f", ["x"], "atendido", True),   # +30 dias exatos
         ("3", "a", "2026-07-02 10:00:00", None, "f", ["x"], "atendido", True)]   # +31
    a = retornos_janela(cria(spark, l), 30).first()
    assert a.retornos_ate_30_dias == 1


def test_flags_novo_e_recorrente(spark):
    r = {x.id_ticket: x for x in adiciona_ordens(cria(spark, _linhas())).collect()}
    assert (r["1"].novo_dia, r["1"].recorrente_dia) == (1, 0)
    assert (r["2"].novo_dia, r["2"].recorrente_dia) == (0, 1)
    assert (r["3"].novo_dia, r["3"].recorrente_dia) == (0, 1)     # terceiro do dia continua recorrente
    assert (r["4"].novo_mes, r["4"].recorrente_mes) == (0, 1)


def test_tickets_no_mesmo_instante_nao_contam_como_retorno(spark):
    """Preserva o comportamento do original: retorno exige data de criação estritamente posterior."""
    l = [("1", "a", "2026-06-01 10:00:00", None, "f", ["x"], "atendido", True),
         ("2", "a", "2026-06-01 10:00:00", None, "f", ["x"], "atendido", True)]
    r = recorrencia_diaria(cria(spark, l)).first()
    assert r.quantidade_retornos == 0
