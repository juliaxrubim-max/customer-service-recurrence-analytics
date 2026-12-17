"""Multiplicação de tickets durante a espera.

Quando a espera passa de um limite, o chatbot encerra o ticket e avisa que a fila está extensa. Se o
usuário pedir atendimento de novo, **não reabre** o ticket anterior: cria um novo. Uma necessidade
vira vários registros.

O método de detecção usado no trabalho real não foi detalhado no material de origem; esta é uma
reconstrução demonstrativa: um ticket continua a sequência do anterior se o anterior foi encerrado por
espera longa e o novo foi criado até ``intervalo_max_min`` minutos depois do encerramento.
"""
from __future__ import annotations

from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

from src.config import INTERVALO_MAX_MIN, MOTIVO_ESPERA


def marca_sequencias(df: DataFrame, intervalo_max_min: int = INTERVALO_MAX_MIN) -> DataFrame:
    """Acrescenta ``id_sequencia`` (usuário + número da sequência) a cada ticket."""
    w = Window.partitionBy("user_id").orderBy("data_criacao", "id_ticket")
    gap_min = (F.col("data_criacao").cast("long") - F.lag("data_encerramento").over(w).cast("long")) / 60
    continua = ((F.lag("motivo_encerramento").over(w) == F.lit(MOTIVO_ESPERA)) & (gap_min >= 0) & (gap_min <= intervalo_max_min))
    inicio = F.when(continua, 0).otherwise(1)
    numero = F.sum(inicio).over(w.rowsBetween(Window.unboundedPreceding, Window.currentRow))
    return df.withColumn("id_sequencia", F.concat_ws("#", F.col("user_id"), numero.cast("string")))


def sequencias(df_marcado: DataFrame) -> DataFrame:
    """Uma linha por sequência: quantos tickets, e se algum foi atendido por uma pessoa."""
    return (df_marcado.groupBy("id_sequencia", "user_id")
            .agg(F.count("*").alias("tickets"), F.min("data_criacao").alias("inicio"),
                 F.max("data_criacao").alias("ultimo_ticket"),
                 F.max(F.col("atendido_humano").cast("int")).alias("teve_atendimento_humano"))
            .withColumn("multiplicada", F.col("tickets") > 1))


def resumo_espera(seqs: DataFrame) -> dict:
    """Quantas necessidades geraram mais de um ticket e quantos tickets 'extras' isso representa."""
    linhas = seqs.agg(F.count("*").alias("sequencias"), F.sum("tickets").alias("tickets"),
                      F.sum(F.col("multiplicada").cast("int")).alias("multiplicadas"),
                      F.max("tickets").alias("maximo_tickets"),
                      F.sum(F.col("tickets") - 1).alias("tickets_extras")).first()
    total = int(linhas.tickets or 0)
    extras = int(linhas.tickets_extras or 0)
    return {"sequencias": int(linhas.sequencias), "tickets": total, "sequencias_multiplicadas": int(linhas.multiplicadas or 0),
            "maximo_tickets_em_uma_sequencia": int(linhas.maximo_tickets or 0), "tickets_extras": extras,
            "pct_tickets_extras": round(100 * extras / total, 2) if total else 0.0}
