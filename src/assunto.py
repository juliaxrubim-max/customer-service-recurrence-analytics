"""Retorno pelo mesmo assunto, comparando arrays de tags."""
from __future__ import annotations

from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F


def retornos_mesmo_assunto(df_marcado: DataFrame, excluir_mesma_sequencia: bool = True) -> DataFrame:
    """Para cada ticket, em quantos dias veio o próximo ticket do mesmo usuário com tag em comum.

    Os tickets de uma mesma sequência de espera (ver ``espera.marca_sequencias``) têm as mesmas tags por
    construção: contá-los como "retorno pelo mesmo assunto" misturaria multiplicação de tickets com
    recorrência de verdade. Por isso são excluídos por padrão, e o retorno é medido a partir do último ticket da sequência.

    Tag em comum é um **sinal** de possível baixa resolutividade, não uma prova.
    """
    base = df_marcado
    if excluir_mesma_sequencia:  # a necessidade só "termina" no último ticket da sequência: o retorno conta a partir dele
        w = Window.partitionBy("id_sequencia")
        base_p = base.withColumn("_ultimo", F.max("data_criacao").over(w)).filter(F.col("data_criacao") == F.col("_ultimo")).drop("_ultimo")
    else:
        base_p = base
    p, r = base_p.alias("p"), base.alias("r")
    cond = ((F.col("p.user_id") == F.col("r.user_id")) & (F.col("r.data_criacao") > F.col("p.data_criacao"))
            & (F.size(F.array_intersect(F.col("p.tags"), F.col("r.tags"))) > 0))
    if excluir_mesma_sequencia:
        cond = cond & (F.col("p.id_sequencia") != F.col("r.id_sequencia"))
    pares = p.join(r, cond).select(F.col("p.id_ticket").alias("id_ticket"),
                                   F.datediff(F.col("r.data_criacao"), F.col("p.data_criacao")).alias("dias"),
                                   F.array_intersect(F.col("p.tags"), F.col("r.tags")).alias("tags_em_comum"))
    return pares.groupBy("id_ticket").agg(F.min("dias").alias("dias_ate_retorno"))


def distribuicao(proximos: DataFrame, total_tickets: int) -> dict:
    """Faixas de retorno pelo mesmo assunto. ``sem_retorno`` = tickets sem nenhum retorno com tag em comum."""
    faixa = (F.when(F.col("dias_ate_retorno") == 0, "mesmo_dia").when(F.col("dias_ate_retorno") <= 7, "1_a_7_dias")
             .when(F.col("dias_ate_retorno") <= 30, "8_a_30_dias").otherwise("mais_de_30_dias"))
    cont = {r["faixa"]: r["n"] for r in proximos.withColumn("faixa", faixa).groupBy("faixa").agg(F.count("*").alias("n")).collect()}
    out = {k: int(cont.get(k, 0)) for k in ("mesmo_dia", "1_a_7_dias", "8_a_30_dias", "mais_de_30_dias")}
    out["sem_retorno"] = total_tickets - sum(out.values())
    return out
