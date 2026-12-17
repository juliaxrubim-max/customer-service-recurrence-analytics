import os
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)


@pytest.fixture(scope="session")
def spark():
    from pyspark.sql import SparkSession
    s = (SparkSession.builder.master("local[2]").appName("testes")
         .config("spark.sql.shuffle.partitions", "2").config("spark.ui.enabled", "false")
         .config("spark.driver.host", "127.0.0.1").config("spark.driver.bindAddress", "127.0.0.1").getOrCreate())
    s.sparkContext.setLogLevel("ERROR")
    yield s
    s.stop()


@pytest.fixture(scope="session")
def tickets_sinteticos(spark):
    from src.source import le_tickets
    return le_tickets(spark, str(RAIZ / "data" / "sample_tickets.csv")).cache()


def cria(spark, linhas):
    """linhas: (id, user, criacao, encerramento, fila, [tags], motivo, atendido)"""
    from datetime import datetime
    from pyspark.sql import functions as F
    d = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S") if s else None
    esquema = ("id_ticket string, user_id string, data_criacao timestamp, data_encerramento timestamp, "
               "fila string, tags array<string>, motivo_encerramento string, atendido_humano boolean")
    return spark.createDataFrame([(i, u, d(c), d(e), f, t, m, a) for i, u, c, e, f, t, m, a in linhas], esquema)
