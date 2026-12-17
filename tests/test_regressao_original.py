"""O pacote deve reproduzir, no que é comum, o resultado do código original."""
from pyspark.sql import functions as F

from exemplos.recorrencia_original import recorrencia_original
from src.recorrencia import recorrencia_diaria
from src.source import adiciona_datas


def test_mesmo_resultado_que_o_original(tickets_sinteticos):
    novo = recorrencia_diaria(tickets_sinteticos)
    orig_in = (adiciona_datas(tickets_sinteticos)
               .select(F.col("user_id").alias("Original_UserId"), F.col("data_criacao").alias("DataCriacao"),
                       F.col("fila").alias("Team"), F.col("tags").alias("Tags"), F.col("data").alias("Data"), F.col("mes").alias("Mes")))
    orig = recorrencia_original(orig_in)
    a = sorted((r.user_id, str(r.data), r.quantidade_retornos, r.retornos_mesma_fila, r.retornos_mesmo_assunto, r.recorrente, r.novo)
               for r in novo.collect())
    b = sorted((r.Original_UserId, str(r.Data), r.QuantidadeRetornos, r.RetornosMesmaFila, r.RetornosMesmoAssunto, r.UserRecorrente, r.UserNovo)
               for r in orig.collect())
    assert len(a) > 1000 and a == b
