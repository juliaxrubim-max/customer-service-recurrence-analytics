"""Leitura dos tickets sintéticos. Tags vêm como texto separado por ``|`` e viram array."""
from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from src.config import ESQUEMA_TICKETS


def le_tickets(spark: SparkSession, caminho: str) -> DataFrame:
    df = spark.read.csv(str(caminho), header=True, schema=ESQUEMA_TICKETS, nullValue="")
    return df.withColumn("tags", F.split(F.col("tags"), r"\|"))


def adiciona_datas(df: DataFrame) -> DataFrame:
    """Colunas ``data`` (dia) e ``mes`` (aaaa-mm) derivadas de ``data_criacao``."""
    return (df.withColumn("data", F.to_date("data_criacao"))
              .withColumn("mes", F.date_format("data_criacao", "yyyy-MM")))
