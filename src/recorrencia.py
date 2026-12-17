"""Recorrência de atendimentos: no dia, no mês e em uma janela de dias."""
from __future__ import annotations

from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

from src.config import JANELA_DIAS
from src.source import adiciona_datas


def adiciona_ordens(df: DataFrame) -> DataFrame:
    """Posição de cada ticket na sequência do usuário, no dia e no mês.

    O desempate por ``id_ticket`` é uma melhoria da demonstração: com dois tickets no mesmo instante,
    ordenar só por data de criação deixaria a ordem (e portanto quem é o "primeiro") indefinida.
    """
    base = adiciona_datas(df) if "data" not in df.columns else df
    ordem = lambda *chaves: Window.partitionBy("user_id", *chaves).orderBy("data_criacao", "id_ticket")
    return (base
            .withColumn("ordem_dia", F.row_number().over(ordem("data")))
            .withColumn("ordem_mes", F.row_number().over(ordem("mes")))
            .withColumn("novo_dia", F.when(F.col("ordem_dia") == 1, 1).otherwise(0))
            .withColumn("recorrente_dia", F.when(F.col("ordem_dia") > 1, 1).otherwise(0))
            .withColumn("novo_mes", F.when(F.col("ordem_mes") == 1, 1).otherwise(0))
            .withColumn("recorrente_mes", F.when(F.col("ordem_mes") > 1, 1).otherwise(0)))


def recorrencia_diaria(df: DataFrame) -> DataFrame:
    """Para cada (usuário, dia): o primeiro atendimento e quantos retornos vieram depois, no mesmo dia.

    Também separa retornos na mesma fila e com assunto em comum (tags). A coincidência de tags é
    um sinal para investigação, não prova de que o atendimento anterior não resolveu o problema.
    """
    d = adiciona_ordens(df)
    primeiro = d.filter(F.col("ordem_dia") == 1).select(
        "user_id", "data", "data_criacao", "fila", "tags", "novo_mes", "recorrente_mes")
    depois = d.filter(F.col("ordem_dia") > 1).select("user_id", "data", "data_criacao", "fila", "tags")
    cond = ((F.col("p.user_id") == F.col("r.user_id")) & (F.col("p.data") == F.col("r.data"))
            & (F.col("r.data_criacao") > F.col("p.data_criacao")))
    j = (primeiro.alias("p").join(depois.alias("r"), cond, "left")
         .withColumn("mesma_fila", F.when(F.col("p.fila") == F.col("r.fila"), 1).otherwise(0))
         .withColumn("tags_em_comum", F.array_intersect(F.col("p.tags"), F.col("r.tags")))
         .withColumn("mesmo_assunto", F.when(F.size("tags_em_comum") > 0, 1).otherwise(0)))
    return (j.groupBy(F.col("p.user_id").alias("user_id"), F.col("p.data").alias("data"),
                      F.col("p.data_criacao").alias("primeiro_atendimento"), F.col("p.fila").alias("fila"),
                      F.col("p.tags").alias("tags"), F.col("p.novo_mes").alias("novo_mes"),
                      F.col("p.recorrente_mes").alias("recorrente_mes"))
            .agg(F.countDistinct("r.data_criacao").alias("quantidade_retornos"),
                 F.countDistinct(F.when(F.col("mesma_fila") == 1, F.col("r.data_criacao"))).alias("retornos_mesma_fila"),
                 F.countDistinct(F.when(F.col("mesmo_assunto") == 1, F.col("r.data_criacao"))).alias("retornos_mesmo_assunto"))
            .withColumn("recorrente", F.when(F.col("quantidade_retornos") > 0, 1).otherwise(0))
            .withColumn("novo", F.when(F.col("quantidade_retornos") == 0, 1).otherwise(0)))


def resumo_mensal(df: DataFrame) -> DataFrame:
    """Por mês: tickets, usuários únicos, usuários com mais de um ticket e tickets por usuário."""
    por_usuario = adiciona_datas(df).groupBy("mes", "user_id").agg(F.count("*").alias("tickets"))
    return (por_usuario.groupBy("mes")
            .agg(F.sum("tickets").cast("long").alias("tickets"), F.count("*").alias("usuarios_unicos"),
                 F.sum(F.when(F.col("tickets") > 1, 1).otherwise(0)).cast("long").alias("usuarios_recorrentes"))
            .withColumn("tickets_por_usuario", F.round(F.col("tickets") / F.col("usuarios_unicos"), 3))
            .orderBy("mes"))


def retornos_janela(df: DataFrame, dias: int = JANELA_DIAS) -> DataFrame:
    """Por usuário, a partir do primeiro ticket do período: retornos no mesmo dia e em até ``dias`` dias.

    Janela em dias corridos: ``primeiro.data < retorno.data <= primeiro.data + dias``.
    Também conta quantos retornos têm assunto em comum com o primeiro ticket.
    """
    ordem = Window.partitionBy("user_id").orderBy("data_criacao", "id_ticket")
    d = adiciona_datas(df).withColumn("_n", F.row_number().over(ordem))
    primeiro = d.filter(F.col("_n") == 1).select(
        F.col("user_id").alias("user_id"), F.col("id_ticket").alias("p_id"),
        F.col("data").alias("p_data"), F.col("tags").alias("p_tags"))
    outros = d.select(F.col("user_id").alias("r_user"), F.col("id_ticket").alias("r_id"),
                      F.col("data").alias("r_data"), F.col("tags").alias("r_tags"))
    cond = ((F.col("user_id") == F.col("r_user")) & (F.col("r_id") != F.col("p_id"))
            & (F.col("r_data") >= F.col("p_data")) & (F.col("r_data") <= F.date_add(F.col("p_data"), dias)))
    j = (primeiro.join(outros, cond, "left")
         .withColumn("mesmo_dia", F.col("r_data") == F.col("p_data"))
         .withColumn("mesmo_assunto", F.size(F.array_intersect("p_tags", "r_tags")) > 0))
    return (j.groupBy("user_id")
            .agg(F.countDistinct(F.when(F.col("mesmo_dia"), F.col("r_id"))).alias("retornos_mesmo_dia"),
                 F.countDistinct(F.when(~F.col("mesmo_dia"), F.col("r_id"))).alias(f"retornos_ate_{dias}_dias"),
                 F.countDistinct(F.when(F.col("mesmo_assunto"), F.col("r_id"))).alias("retornos_mesmo_assunto")))
