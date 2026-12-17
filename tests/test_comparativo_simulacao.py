import json
import subprocess
from pathlib import Path

import pytest

from src.comparativo import tickets_vs_usuarios, variacao_percentual
from src.simulacao import projeta
from tests.conftest import cria

RAIZ = Path(__file__).resolve().parents[1]


def test_tickets_crescem_e_usuarios_unicos_caem_nos_dados_sinteticos(tickets_sinteticos):
    c = tickets_vs_usuarios(tickets_sinteticos)
    v = variacao_percentual(c, 2025, 2026)
    assert v["tickets"] > 0 and v["usuarios_unicos"] < 0 and v["tickets_por_usuario"] > 0


def test_comparativo_conta_usuario_unico_uma_vez(spark):
    l = [("1", "a", "2025-06-01 10:00:00", None, "f", ["x"], "atendido", True),
         ("2", "a", "2025-06-02 10:00:00", None, "f", ["x"], "atendido", True),
         ("3", "b", "2026-06-01 10:00:00", None, "f", ["x"], "atendido", True)]
    r = {x.ano: x for x in tickets_vs_usuarios(cria(spark, l)).collect()}
    assert (r[2025].tickets, r[2025].usuarios_unicos, r[2025].tickets_por_usuario) == (2, 1, 2.0)


def test_simulacao_sem_reducao_nao_muda_o_custo():
    r = projeta(1000, 5, 1.5, 0)
    assert r["diferenca"] == 0 and r["custo_base"] == r["custo_cenario"]


def test_simulacao_valores_conhecidos():
    r = projeta(1000, 5, 0, 10, meses=12)             # sem crescimento: 12 * 1000 * 5 = 60.000; 10% = 6.000
    assert r["custo_base"] == pytest.approx(60000) and r["diferenca"] == pytest.approx(6000)
    assert r["tickets_evitados"] == pytest.approx(1200)


def test_simulacao_inicio_da_reducao():
    r = projeta(1000, 5, 0, 10, meses=12, inicio_reducao=7)  # só 6 meses com redução
    assert r["diferenca"] == pytest.approx(3000)


def test_simulacao_crescimento_composto():
    r = projeta(1000, 1, 10, 0, meses=3)
    assert r["custo_base"] == pytest.approx(1000 + 1100 + 1210)


@pytest.mark.parametrize("args", [(-1, 5, 1, 10), (100, -5, 1, 10), (100, 5, 1, 101), (100, 5, 1, -1)])
def test_simulacao_premissas_invalidas(args):
    with pytest.raises(ValueError):
        projeta(*args)


@pytest.mark.skipif(not (RAIZ / "js" / "simulacao.js").exists(), reason="js ainda não existe")
@pytest.mark.parametrize("args", [(1000, 5, 1.5, 10, 12, 1), (25000, 4.2, 1.0, 17.5, 12, 4), (800, 6, 0, 0, 6, 1), (5000, 3, 2.2, 30, 24, 10)])
def test_paridade_python_js(args):
    script = f"const s=require('{RAIZ}/js/simulacao.js');console.log(JSON.stringify(s.projeta(...{list(args)})));"
    js = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
    py = projeta(*args)
    for k in ("custo_base", "custo_cenario", "diferenca", "tickets_evitados"):
        assert js[k] == pytest.approx(py[k], rel=1e-9)
    assert len(js["meses"]) == len(py["meses"])
