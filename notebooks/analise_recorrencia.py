# Databricks notebook source
"""Roda a análise completa e grava os números usados pela página interativa (JSON).

Local:      python notebooks/analise_recorrencia.py --entrada data/sample_tickets.csv --saida saida
Databricks: widgets `entrada` e `saida`.
Os números gerados a partir do CSV sintético são FICTÍCIOS.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)

from pyspark.sql import SparkSession  # noqa: E402
from pyspark.sql import functions as F  # noqa: E402

from notebooks._params import parametros  # noqa: E402
from src.assunto import distribuicao, retornos_mesmo_assunto  # noqa: E402
from src.comparativo import tickets_vs_usuarios, variacao_percentual  # noqa: E402
from src.config import INTERVALO_MAX_MIN, JANELA_DIAS  # noqa: E402
from src.espera import marca_sequencias, resumo_espera, sequencias  # noqa: E402
from src.recorrencia import recorrencia_diaria, resumo_mensal, retornos_janela  # noqa: E402
from src.source import le_tickets  # noqa: E402


def main(spark, entrada, saida, ano_base=2025, ano_atual=2026):
    df = le_tickets(spark, entrada).cache()
    comp = tickets_vs_usuarios(df)
    por_ano = {int(r["ano"]): {"tickets": int(r["tickets"]), "usuarios_unicos": int(r["usuarios_unicos"]),
                                "tickets_por_usuario": float(r["tickets_por_usuario"])} for r in comp.collect()}
    marcado = marca_sequencias(df, INTERVALO_MAX_MIN).cache()
    seqs = sequencias(marcado)
    dist_seq = {int(r["tickets"]): int(r["n"]) for r in seqs.groupBy("tickets").agg(F.count("*").alias("n")).collect()}
    prox = retornos_mesmo_assunto(marcado)
    diaria = recorrencia_diaria(df)
    janela = retornos_janela(df, JANELA_DIAS)
    resultado = {
        "aviso": "DADOS SINTÉTICOS (fictícios). Não representam nenhum cliente nem resultado real.",
        "parametros": {"janela_dias": JANELA_DIAS, "intervalo_max_min": INTERVALO_MAX_MIN},
        "tickets_vs_usuarios": {"por_ano": por_ano, "variacao_pct": variacao_percentual(comp, ano_base, ano_atual)},
        "mensal": [{"mes": r["mes"], "tickets": int(r["tickets"]), "usuarios_unicos": int(r["usuarios_unicos"]),
                    "usuarios_recorrentes": int(r["usuarios_recorrentes"])} for r in resumo_mensal(df).collect()],
        "espera": {**resumo_espera(seqs), "distribuicao_tickets_por_sequencia": dist_seq},
        "mesmo_assunto": distribuicao(prox, df.count()),
        "recorrencia_diaria": diaria.agg(F.count("*").alias("usuario_dia"), F.sum("recorrente").alias("com_retorno"),
                                         F.sum("retornos_mesma_fila").alias("retornos_mesma_fila"),
                                         F.sum("retornos_mesmo_assunto").alias("retornos_mesmo_assunto")).first().asDict(),
        "usuarios_periodo_todo": {"usuarios": df.select("user_id").distinct().count(),
                                  "com_mais_de_um_ticket": df.groupBy("user_id").count().filter(F.col("count") > 1).count()},
        "janela_30_dias": janela.agg(F.count("*").alias("usuarios"),
                                     F.sum((F.col("retornos_mesmo_dia") > 0).cast("int")).alias("com_retorno_mesmo_dia"),
                                     F.sum((F.col(f"retornos_ate_{JANELA_DIAS}_dias") > 0).cast("int")).alias("com_retorno_ate_30_dias")).first().asDict(),
    }
    Path(saida).mkdir(parents=True, exist_ok=True)
    (Path(saida) / "resultados.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2, default=int), encoding="utf-8")
    return resultado


if __name__ == "__main__":
    p = parametros(entrada="data/sample_tickets.csv", saida="saida")
    spark = (SparkSession.builder.master("local[2]").appName("recorrencia")
             .config("spark.sql.shuffle.partitions", "4").config("spark.ui.enabled", "false")
             .config("spark.driver.host", "127.0.0.1").config("spark.driver.bindAddress", "127.0.0.1").getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    print(json.dumps(main(spark, p["entrada"], p["saida"]), ensure_ascii=False, indent=2, default=int))
