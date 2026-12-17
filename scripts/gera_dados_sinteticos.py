"""Gera tickets SINTÉTICOS (fictícios) para demonstrar a análise. Determinístico (semente fixa).

Os dados foram desenhados para exercitar o método: em 2026 há MAIS tickets e MENOS usuários únicos que
em 2025, com cadeias de tickets durante a espera e retornos pelo mesmo assunto. Os números não
representam nenhum cliente nem resultado real.
"""
from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

TAGS = ["acesso", "cobranca", "cadastro", "plano", "suporte_tecnico", "cancelamento", "pedido", "reembolso", "duvida_geral"]
FILAS = ["fila_geral", "fila_financeiro", "fila_suporte"]
CAMPOS = ["id_ticket", "user_id", "data_criacao", "data_encerramento", "fila", "tags", "motivo_encerramento", "atendido_humano"]

PERIODOS = {  # ano: (início, dias, usuários, prob. de espera longa em uma necessidade, prob. de nova necessidade)
    2025: (datetime(2025, 6, 1), 92, 1100, 0.06, 0.18),
    2026: (datetime(2026, 6, 1), 92, 950, 0.16, 0.26),
}


def _tags(rng: random.Random) -> list[str]:
    return sorted(rng.sample(TAGS, rng.choice([1, 2, 2, 3])))


def _necessidade(rng, user, inicio, fila, tags, p_espera, seq, fim_periodo):
    """Uma necessidade do usuário: 1 ticket, ou uma cadeia de tickets encerrados por espera longa."""
    linhas, t = [], inicio
    n = 1
    if rng.random() < p_espera:
        n = min(9, 2 + int(rng.expovariate(0.55)))
    for i in range(n):
        ultimo = i == n - 1
        dur = timedelta(minutes=rng.randint(8, 25), seconds=rng.randint(0, 59))
        if ultimo:
            motivo = "atendido" if rng.random() < 0.85 else "abandono"
        else:
            motivo = "espera_longa"
        seq[0] += 1
        linhas.append({"id_ticket": f"T{seq[0]:06d}", "user_id": user, "data_criacao": t, "data_encerramento": t + dur,
                       "fila": fila, "tags": "|".join(tags), "motivo_encerramento": motivo,
                       "atendido_humano": "true" if motivo == "atendido" else "false"})
        t = t + dur + timedelta(minutes=rng.randint(1, 12), seconds=rng.randint(0, 59))
    return linhas


def gera(seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    seq, linhas = [0], []
    for ano, (ini, dias, n_users, p_espera, p_nova) in PERIODOS.items():
        fim = ini + timedelta(days=dias)
        for u in range(n_users):
            user = f"u{ano % 100}{u:05d}"
            t0 = ini + timedelta(days=rng.randrange(dias), hours=rng.randint(8, 20), minutes=rng.randint(0, 59), seconds=rng.randint(0, 59))
            fila, tags = rng.choice(FILAS), _tags(rng)
            while True:
                linhas += _necessidade(rng, user, t0, fila, tags, p_espera, seq, fim)
                if rng.random() >= p_nova:
                    break
                t0 = t0 + timedelta(days=rng.choice([0, 0, 1, 2, 5, 9, 14, 21, 35, 50]), hours=rng.randint(1, 6), minutes=rng.randint(0, 59))
                if t0 >= fim + timedelta(days=60):
                    break
                if rng.random() < 0.6:                 # mesmo assunto (retorno por baixa resolutividade possível)
                    fila = fila if rng.random() < 0.7 else rng.choice(FILAS)
                else:                                  # assunto diferente
                    fila, tags = rng.choice(FILAS), _tags(rng)
    linhas.sort(key=lambda l: (l["data_criacao"], l["id_ticket"]))
    return linhas


def escreve(linhas: list[dict], caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for l in linhas:
            w.writerow({**l, "data_criacao": l["data_criacao"].strftime("%Y-%m-%d %H:%M:%S"),
                        "data_encerramento": l["data_encerramento"].strftime("%Y-%m-%d %H:%M:%S")})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--saida", default="data/sample_tickets.csv")
    ap.add_argument("--semente", type=int, default=42)
    a = ap.parse_args()
    ls = gera(a.semente)
    escreve(ls, Path(a.saida))
    print(f"{len(ls)} tickets sintéticos em {a.saida}")
