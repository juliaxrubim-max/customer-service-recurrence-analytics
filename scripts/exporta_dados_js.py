"""Converte saida/resultados.json + exemplos de usuários em js/dados.js (consumido por index.html).

Tudo vem do CSV sintético. Os exemplos são escolhidos por regra (determinística), não à mão.
"""
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
fmt = "%Y-%m-%d %H:%M:%S"


def carrega():
    por_user = {}
    for l in csv.DictReader(open(RAIZ / "data" / "sample_tickets.csv", encoding="utf-8")):
        por_user.setdefault(l["user_id"], []).append(l)
    for v in por_user.values():
        v.sort(key=lambda l: (l["data_criacao"], l["id_ticket"]))
    return por_user


def tem_cadeia(v, n):
    seq = 0
    for l in v:
        seq = seq + 1 if l["motivo_encerramento"] == "espera_longa" else 0
        if seq >= n - 1:
            return True
    return False


def escolhe(por_user):
    ids = sorted(por_user)
    d = lambda l: datetime.strptime(l["data_criacao"], fmt)
    def comum(a, b): return bool(set(a["tags"].split("|")) & set(b["tags"].split("|")))
    def ate(v, dias): return any(0 < (d(l) - d(v[0])).days <= dias and comum(v[0], l) for l in v[1:])
    def mesmo_dia(v): return any(d(l).date() == d(v[0]).date() for l in v[1:])
    regras = [
        ("Necessidade multiplicada pela espera", lambda v: tem_cadeia(v, 5) and len(v) <= 6),
        ("Retorno pelo mesmo assunto em até 30 dias", lambda v: len(v) == 2 and ate(v, 30) and (d(v[1]) - d(v[0])).days >= 10),
        ("Dois atendimentos no mesmo dia", lambda v: len(v) == 2 and mesmo_dia(v) and v[0]["motivo_encerramento"] == "atendido"),
        ("Retorno depois de mais de 30 dias", lambda v: len(v) == 2 and (d(v[1]) - d(v[0])).days > 30 and comum(v[0], v[1])),
        ("Um único ticket", lambda v: len(v) == 1),
    ]
    out = []
    for nome, r in regras:
        u = next(u for u in ids if r(por_user[u]))
        out.append({"nome": nome, "tickets": [{"t": l["data_criacao"].replace(" ", "T"), "fila": l["fila"], "tags": l["tags"].split("|"),
                                                "motivo": l["motivo_encerramento"]} for l in por_user[u]]})
    return out


if __name__ == "__main__":
    res = json.loads((RAIZ / "saida" / "resultados.json").read_text(encoding="utf-8"))
    texto = ("// Gerado por scripts/exporta_dados_js.py a partir de DADOS SINTÉTICOS (fictícios).\n"
             f"window.DADOS = {json.dumps(res, ensure_ascii=False)};\n"
             f"window.EXEMPLOS = {json.dumps(escolhe(carrega()), ensure_ascii=False)};\n")
    (RAIZ / "js" / "dados.js").write_text(texto, encoding="utf-8")
    print("js/dados.js gerado")
