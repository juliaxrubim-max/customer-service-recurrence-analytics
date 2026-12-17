"""Tickets x usuários únicos, entre períodos."""
from __future__ import annotations

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def tickets_vs_usuarios(df: DataFrame) -> DataFrame:
    """Por ano: tickets, usuários únicos e tickets por usuário.

    Volume de tickets e quantidade de usuários únicos medem fenômenos diferentes: o mesmo usuário
    pode gerar vários tickets em um único problema.
    """
    return (df.withColumn("ano", F.year("data_criacao")).groupBy("ano")
            .agg(F.count("*").alias("tickets"), F.countDistinct("user_id").alias("usuarios_unicos"))
            .withColumn("tickets_por_usuario", F.round(F.col("tickets") / F.col("usuarios_unicos"), 3))
            .orderBy("ano"))


def variacao_percentual(comparativo: DataFrame, de: int, para: int) -> dict:
    por_ano = {r["ano"]: r for r in comparativo.collect()}
    pct = lambda a, b: round(100 * (b - a) / a, 2)
    return {"tickets": pct(por_ano[de]["tickets"], por_ano[para]["tickets"]),
            "usuarios_unicos": pct(por_ano[de]["usuarios_unicos"], por_ano[para]["usuarios_unicos"]),
            "tickets_por_usuario": pct(por_ano[de]["tickets_por_usuario"], por_ano[para]["tickets_por_usuario"])}
