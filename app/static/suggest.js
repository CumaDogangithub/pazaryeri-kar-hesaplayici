"use strict";

document.getElementById("suggest-btn").addEventListener("click", async () => {
  clearError();
  const kind = document.getElementById("target-kind").value;
  const value = document.getElementById("target-value").value;
  const out = document.getElementById("suggest-result");
  const body = {
    product: readProduct(),
    rounding: document.getElementById("rounding").value,
  };
  if (kind === "margin") body.target_margin_percent = value;
  else body.target_profit = value;

  try {
    const data = await postJSON("/api/suggest-price", body);
    out.innerHTML = `Önerilen satış fiyatı: <strong>${fmt(data.suggested_price)}</strong>
      (beklenen kâr ${fmt(data.report.expected_profit_per_order)}, marj %${num.format(data.report.margin_percent)})
      <button type="button" class="link" id="apply-price">Forma uygula</button>`;
    document.getElementById("apply-price").addEventListener("click", () => {
      form.elements.sale_price.value = data.suggested_price;
      showReport(data.report);
    });
  } catch (error) {
    out.textContent = "";
    showError(error.message);
  }
});
