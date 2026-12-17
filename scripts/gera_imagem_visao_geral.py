"""Imagem 'visão geral' do projeto (matplotlib). Só usa fatos do caso; nada quantificado além do que foi dito."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

P, PL, G, INK, MUT = "#6d4bd1", "#efe9fd", "#b9b3cc", "#1f1b2e", "#6b6580"
fig, ax = plt.subplots(figsize=(14, 7.2)); ax.set_xlim(0, 14); ax.set_ylim(0, 7.2); ax.axis("off")

def caixa(x, y, w, h, titulo, sub="", fc=PL, ec=P, tc=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h - 0.32, titulo, ha="center", va="center", fontsize=12.5, fontweight="bold", color=tc)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.2, sub, ha="center", va="center", fontsize=10.2, color=MUT if tc == INK else "white", linespacing=1.35)

def seta(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16, lw=1.8, color=P))

ax.text(0.2, 6.85, "Do volume de tickets à priorização do trimestre", fontsize=17, fontweight="bold", color=INK, va="center")
# Linha 1
caixa(0.2, 4.9, 3.0, 1.45, "1 · Tickets crescem", "transbordos do chatbot\nsobem ano a ano")
caixa(3.9, 4.9, 3.0, 1.45, "2 · Crescimento natural?", "canal cresce ~1–2% ao mês\n(~20% em 12 meses)")
caixa(7.6, 4.9, 3.0, 1.45, "3 · Ticket ≠ usuário", "mais tickets, menos pessoas\npedindo atendimento humano", fc=P, tc="white")
seta(3.25, 5.62, 3.85, 5.62); seta(6.95, 5.62, 7.55, 5.62)
caixa(11.0, 4.9, 2.8, 1.45, "Foco: recorrência", "quantas vezes cada\npessoa precisa pedir")
seta(10.65, 5.62, 10.95, 5.62)
# Linha 2: 3 mecanismos
ax.text(4.8, 4.36, "três mecanismos investigados", ha="center", fontsize=10.5, color=MUT, style="italic")
mec = [("Multiplicação na espera", "fila longa → ticket encerrado\n→ novo ticket (não reabre)"),
       ("Retorno pelo mesmo assunto", "tags em comum:\nsinal de baixa resolutividade"),
       ("Jornadas e notificações", "levavam ao humano onde havia\nresolução automatizada possível")]
for i, (t, s) in enumerate(mec):
    x = 0.9 + i * 4.2
    caixa(x, 2.55, 3.6, 1.5, t, s, fc="white")
    seta(12.4 if False else 12.4, 4.85, x + 1.8, 4.1) if False else None
ax.add_patch(Polygon([[0.9, 4.1], [13.9 - 0.9 - 0.0, 4.1], [7.0, 4.35]], closed=True, fc="none", ec="none"))
for i in range(3):
    seta(12.4, 4.88, 0.9 + i * 4.2 + 1.8, 4.08) if False else None
ax.plot([12.4, 12.4], [4.88, 4.62], color=P, lw=1.8); ax.plot([2.7, 12.4], [4.62, 4.62], color=P, lw=1.8)
for i in range(3):
    seta(2.7 + i * 4.2, 4.62, 2.7 + i * 4.2, 4.08)
# Linha 3
ax.add_patch(Polygon([[0.9, 2.35], [13.1, 2.35], [10.4, 1.35], [3.6, 1.35]], closed=True, fc=PL, ec=P, lw=1.6))
ax.text(7.0, 1.95, "~30 oportunidades de melhoria · esforços diferentes", ha="center", fontsize=13, fontweight="bold", color=INK)
ax.text(7.0, 1.6, "evidenciaram também a necessidade de reestruturar jornadas do chatbot", ha="center", fontsize=10, color=MUT)
ax.add_patch(FancyBboxPatch((1.9, 0.2), 10.2, 0.85, boxstyle="round,pad=0.02,rounding_size=0.18", fc=P, ec=P))
ax.text(7.0, 0.62, "Comunicação executiva → priorização no planejamento do trimestre", ha="center", va="center", fontsize=13, fontweight="bold", color="white")
fig.savefig("docs/imagens/visao-geral-do-projeto.png", dpi=150, bbox_inches="tight", facecolor="white")
