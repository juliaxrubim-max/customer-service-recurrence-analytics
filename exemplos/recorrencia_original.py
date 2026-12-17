"""Versão original (monolítica) da análise de recorrência diária, preservada para comparação.

A extração (tabela e filtros reais) foi removida: a função recebe um DataFrame com as colunas
Original_UserId, DataCriacao, Team, Tags (array), Data, Mes. A lógica de janelas, flags e joins é a original.
Usada em tests/test_regressao_original.py para provar que o pacote em src/ produz o mesmo resultado.
"""
from pyspark.sql import Window
from pyspark.sql import functions as F


def recorrencia_original(df):
    window_diaria = Window.partitionBy("Original_UserId", "Data").orderBy("DataCriacao")
    window_mensal = Window.partitionBy("Original_UserId", "Mes").orderBy("DataCriacao")

    df = (df
          .withColumn("OrdemTicket", F.row_number().over(window_diaria))
          .withColumn("OrdemTicketMensal", F.row_number().over(window_mensal))
          .withColumn("UserRecorrente", F.when(F.col("OrdemTicket") > 1, 1).otherwise(0))
          .withColumn("UserNovo", F.when(F.col("OrdemTicket") == 1, 1).otherwise(0))
          .withColumn("UserRecorrenteMensal", F.when(F.col("OrdemTicketMensal") > 1, 1).otherwise(0))
          .withColumn("UserNovoMensal", F.when(F.col("OrdemTicketMensal") == 1, 1).otherwise(0)))

    df_primeiro = df.filter(F.col("OrdemTicket") == 1)
    df_posteriores = df.filter(F.col("OrdemTicket") > 1)

    df_join = (df_primeiro.alias("p")
               .join(df_posteriores.alias("r"),
                     (F.col("p.Original_UserId") == F.col("r.Original_UserId"))
                     & (F.col("p.Data") == F.col("r.Data"))
                     & (F.col("r.DataCriacao") > F.col("p.DataCriacao")), "left")
               .withColumn("MesmaFila", F.when(F.col("p.Team") == F.col("r.Team"), 1).otherwise(0))
               .withColumn("TagsEmComum", F.array_intersect(F.col("p.Tags"), F.col("r.Tags")))
               .withColumn("MesmoAssunto", F.when(F.size("TagsEmComum") > 0, 1).otherwise(0)))

    df_final = (df_join
                .groupBy("p.Original_UserId", "p.Data", "p.DataCriacao", "p.Team", "p.Tags",
                         "p.UserNovoMensal", "p.UserRecorrenteMensal")
                .agg(F.countDistinct("r.DataCriacao").alias("QuantidadeRetornos"),
                     F.countDistinct(F.when(F.col("MesmaFila") == 1, F.col("r.DataCriacao"))).alias("RetornosMesmaFila"),
                     F.countDistinct(F.when(F.col("MesmoAssunto") == 1, F.col("r.DataCriacao"))).alias("RetornosMesmoAssunto"))
                .withColumn("UserRecorrente", F.when(F.col("QuantidadeRetornos") > 0, 1).otherwise(0))
                .withColumn("UserNovo", F.when(F.col("QuantidadeRetornos") == 0, 1).otherwise(0)))
    return df_final
