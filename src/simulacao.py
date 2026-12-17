"""Simulação financeira hipotética. Espelha js/simulacao.js; os dois são conferidos por teste.

Não é uma medição: mostra, para premissas informadas, quanto custaria o volume de tickets com e sem
uma redução percentual. Nenhum resultado real foi medido.
"""
from __future__ import annotations


def projeta(tickets_mes: float, custo_unitario: float, crescimento_mensal: float, reducao_pct: float,
            meses: int = 12, inicio_reducao: int = 1) -> dict:
    """Projeção mensal do custo operacional dos tickets.

    ``crescimento_mensal`` e ``reducao_pct`` em pontos percentuais (1.5 = 1,5%). A redução vale a
    partir do mês ``inicio_reducao`` (1 = primeiro mês) e se aplica ao volume já projetado.
    """
    if tickets_mes < 0 or custo_unitario < 0 or not (0 <= reducao_pct <= 100) or meses < 1:
        raise ValueError("premissas inválidas")
    linhas, base_total, cen_total = [], 0.0, 0.0
    for m in range(1, meses + 1):
        base = tickets_mes * (1 + crescimento_mensal / 100) ** (m - 1)
        cen = base * (1 - reducao_pct / 100) if m >= inicio_reducao else base
        linhas.append({"mes": m, "tickets_base": base, "tickets_cenario": cen,
                       "custo_base": base * custo_unitario, "custo_cenario": cen * custo_unitario})
        base_total += base * custo_unitario
        cen_total += cen * custo_unitario
    return {"meses": linhas, "custo_base": base_total, "custo_cenario": cen_total, "diferenca": base_total - cen_total,
            "tickets_evitados": sum(l["tickets_base"] - l["tickets_cenario"] for l in linhas)}
