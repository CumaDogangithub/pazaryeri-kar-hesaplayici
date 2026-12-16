"use strict";

const form = document.getElementById("product-form");
const resultBox = document.getElementById("result");
const errorBox = document.getElementById("error");
const marketplaceSelect = document.getElementById("marketplace");
const categorySelect = document.getElementById("category");
let marketplaces = [];

const tl = new Intl.NumberFormat("tr-TR", { style: "currency", currency: "TRY" });
const num = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 2 });

function fmt(value) {
  return tl.format(Number(value));
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.classList.add("hidden");
  errorBox.textContent = "";
}

function readProduct() {
  const data = new FormData(form);
  const product = {};
  for (const [key, value] of data.entries()) {
    if (value === "") continue;
    product[key] = value;
  }
  product.cost_includes_vat = form.elements.cost_includes_vat.checked;
  product.apply_ecommerce_withholding = form.elements.apply_ecommerce_withholding.checked;
  product.quantity = Number(product.quantity || 1);
  if (product.shipping_cost !== undefined) delete product.desi;
  return product;
}

async function postJSON(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((d) => d.msg).join(", ")
      : data.detail;
    throw new Error(detail || "Beklenmeyen bir hata oluştu");
  }
  return data;
}

function reportTable(report) {
  const rows = report.lines
    .map(
      (line) =>
        `<tr><td>${line.label}</td><td>${fmt(line.gross)}</td><td>${fmt(line.net)}</td><td>${fmt(line.vat)}</td></tr>`
    )
    .join("");
  const profitClass = report.is_profitable ? "positive" : "negative";
  return `
    <table>
      <thead><tr><th>Kalem</th><th>KDV dahil</th><th>KDV hariç</th><th>KDV</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
    <dl class="summary">
      <div><dt>Komisyon oranı</dt><dd>%${num.format(report.commission_rate)}</dd></div>
      <div><dt>Birim kâr (iade hariç)</dt><dd>${fmt(report.unit_profit)}</dd></div>
      <div><dt>Beklenen kâr / sipariş</dt><dd class="${profitClass}">${fmt(report.expected_profit_per_order)}</dd></div>
      <div><dt>Marj</dt><dd>%${num.format(report.margin_percent)}</dd></div>
      <div><dt>ROI</dt><dd>${report.roi_percent === null ? "-" : "%" + num.format(report.roi_percent)}</dd></div>
      <div><dt>Ödenecek KDV</dt><dd>${fmt(report.vat_payable)}</dd></div>
      <div><dt>E-ticaret stopajı</dt><dd>${fmt(report.ecommerce_withholding)}</dd></div>
      <div><dt>Hakediş</dt><dd>${fmt(report.payout)}</dd></div>
      <div><dt>Toplam kâr (${report.quantity} adet)</dt><dd class="${profitClass}">${fmt(report.total_profit)}</dd></div>
    </dl>`;
}

function showReport(report) {
  const title = report.name ? `${report.name} — ` : "";
  const mp = marketplaces.find((m) => m.key === report.marketplace);
  resultBox.innerHTML = `<h2>${title}${mp ? mp.name : report.marketplace}</h2>${reportTable(report)}`;
  resultBox.classList.remove("hidden");
}

function showComparison(data) {
  const rows = data.reports
    .map((r) => {
      const mp = marketplaces.find((m) => m.key === r.marketplace);
      const best = r.marketplace === data.best_marketplace ? " class=\"best\"" : "";
      return `<tr${best}><td>${mp ? mp.name : r.marketplace}</td><td>%${num.format(r.commission_rate)}</td>
        <td>${fmt(r.expected_profit_per_order)}</td><td>%${num.format(r.margin_percent)}</td><td>${fmt(r.payout)}</td></tr>`;
    })
    .join("");
  resultBox.innerHTML = `
    <h2>Karşılaştırma</h2>
    <table>
      <thead><tr><th>Pazaryeri</th><th>Komisyon</th><th>Beklenen kâr</th><th>Marj</th><th>Hakediş</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
  resultBox.classList.remove("hidden");
}

function fillCategories() {
  const mp = marketplaces.find((m) => m.key === marketplaceSelect.value);
  const current = categorySelect.value;
  categorySelect.innerHTML = '<option value="">Varsayılan</option>';
  if (!mp) return;
  for (const [key, rate] of Object.entries(mp.commission_rates)) {
    const option = document.createElement("option");
    option.value = key;
    option.textContent = `${key} (%${num.format(rate)})`;
    categorySelect.appendChild(option);
  }
  categorySelect.value = current in mp.commission_rates ? current : "";
}

async function loadMarketplaces() {
  const response = await fetch("/api/marketplaces");
  marketplaces = await response.json();
  marketplaceSelect.innerHTML = marketplaces
    .map((m) => `<option value="${m.key}">${m.name}</option>`)
    .join("");
  fillCategories();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();
  try {
    showReport(await postJSON("/api/calculate", readProduct()));
  } catch (error) {
    showError(error.message);
  }
});

document.getElementById("compare-btn").addEventListener("click", async () => {
  clearError();
  try {
    // Kategori anahtarları iki pazaryerinde aynıdır, bu yüzden ürün olduğu gibi gönderilir.
    const data = await postJSON("/api/compare", { product: readProduct() });
    showComparison(data);
  } catch (error) {
    showError(error.message);
  }
});

marketplaceSelect.addEventListener("change", fillCategories);
loadMarketplaces().catch(() => showError("Pazaryeri ayarları yüklenemedi"));
