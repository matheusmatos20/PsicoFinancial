window.Utils = {
  currencyToNumber(value) {
    const normalized = (value || "").replace(/\./g, "").replace(",", ".").replace(/[^\d.-]/g, "");
    return Number(normalized || 0);
  },
  formatCurrency(value) {
    return new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(Number(value || 0));
  },
  formatDate(iso) {
    if (!iso) return "-";
    return new Intl.DateTimeFormat("pt-BR", { timeZone: "America/Sao_Paulo" }).format(new Date(iso));
  },
  maskMoneyInput(input) {
    input.addEventListener("input", () => {
      const n = input.value.replace(/\D/g, "");
      const v = (Number(n) / 100).toFixed(2);
      input.value = Number(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    });
  },
};
