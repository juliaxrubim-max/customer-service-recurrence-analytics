/* Simulação financeira HIPOTÉTICA. Espelha src/simulacao.py (conferido por teste).
   Não é medição: mostra o custo do volume de tickets com e sem uma redução percentual informada. */
(function (raiz, fabrica) {
  if (typeof module === "object" && module.exports) module.exports = fabrica();
  else raiz.Simulacao = fabrica();
})(typeof self !== "undefined" ? self : this, function () {
  function projeta(ticketsMes, custoUnitario, crescimentoMensal, reducaoPct, meses, inicioReducao) {
    meses = meses === undefined ? 12 : meses;
    inicioReducao = inicioReducao === undefined ? 1 : inicioReducao;
    if (ticketsMes < 0 || custoUnitario < 0 || reducaoPct < 0 || reducaoPct > 100 || meses < 1) {
      throw new Error("premissas inválidas");
    }
    var linhas = [], custoBase = 0, custoCen = 0, evitados = 0;
    for (var m = 1; m <= meses; m++) {
      var base = ticketsMes * Math.pow(1 + crescimentoMensal / 100, m - 1);
      var cen = m >= inicioReducao ? base * (1 - reducaoPct / 100) : base;
      linhas.push({ mes: m, tickets_base: base, tickets_cenario: cen, custo_base: base * custoUnitario, custo_cenario: cen * custoUnitario });
      custoBase += base * custoUnitario; custoCen += cen * custoUnitario; evitados += base - cen;
    }
    return { meses: linhas, custo_base: custoBase, custo_cenario: custoCen, diferenca: custoBase - custoCen, tickets_evitados: evitados };
  }
  return { projeta: projeta };
});
