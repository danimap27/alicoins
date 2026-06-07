// Alicoins MVP frontend
// ─────────────────────────────────────────────────────────────
// In production, set this to your public API base.
const API_BASE = window.API_BASE || "http://localhost:8000/api/v1";

// State
const $ = (sel) => document.querySelector(sel);
const form = $("#check-form");
const input = $("#url-input");
const button = $("#submit-btn");
const errorEl = $("#error");
const resultEl = $("#result");

// ─── Event handlers ────────────────────────────────────────
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  hideError();
  const url = input.value.trim();
  if (!url) return;

  setLoading(true);
  try {
    const data = await checkProduct(url);
    renderResult(data);
  } catch (err) {
    showError(err.message || "Something went wrong. Try again.");
  } finally {
    setLoading(false);
  }
});

// ─── API call ──────────────────────────────────────────────
async function checkProduct(url) {
  const r = await fetch(`${API_BASE}/products/check`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, fetch_variants: true }),
  });
  if (!r.ok) {
    let msg = `Request failed (${r.status})`;
    try {
      const body = await r.json();
      if (body.detail) msg = Array.isArray(body.detail) ? body.detail[0]?.msg : body.detail;
    } catch (_) {}
    throw new Error(msg);
  }
  return r.json();
}

// ─── UI helpers ────────────────────────────────────────────
function setLoading(loading) {
  button.disabled = loading;
  button.textContent = loading ? "Checking…" : "Check it 🔎";
}

function showError(msg) {
  errorEl.textContent = msg;
  errorEl.classList.remove("hidden");
}

function hideError() {
  errorEl.classList.add("hidden");
}

function fmtMoney(amount, currency = "EUR") {
  if (amount == null) return "—";
  const n = Number(amount);
  if (Number.isNaN(n)) return "—";
  return new Intl.NumberFormat("en-IE", { style: "currency", currency })
    .format(n);
}

// ─── Render ────────────────────────────────────────────────
function renderResult(data) {
  const { product, cached, fetch_duration_ms } = data;

  resultEl.classList.remove("hidden");
  resultEl.innerHTML = `
    <div class="bg-white rounded-xl shadow-sm overflow-hidden">
      <div class="md:flex">
        ${
          product.image_url
            ? `<img src="${escapeHtml(product.image_url)}" alt="" class="md:w-64 w-full h-64 md:h-auto object-cover" />`
            : `<div class="md:w-64 w-full h-64 bg-slate-100 flex items-center justify-center text-slate-400">No image</div>`
        }
        <div class="p-6 flex-1">
          <div class="flex items-center gap-2 mb-2">
            <span class="px-2 py-0.5 rounded-full text-xs font-medium ${
              cached ? "bg-blue-100 text-blue-700" : "bg-green-100 text-green-700"
            }">
              ${cached ? "Cached" : "Fresh"}
            </span>
            <span class="text-xs text-slate-500">${fetch_duration_ms}ms</span>
          </div>
          <h3 class="text-xl font-semibold mb-2">${escapeHtml(product.title)}</h3>
          <div class="flex items-baseline gap-3 mb-3">
            <span class="text-3xl font-bold">${fmtMoney(product.current_min_price || product.base_price)}</span>
            ${
              product.current_min_price && product.base_price && product.current_min_price < product.base_price
                ? `<span class="text-sm text-slate-500 line-through">${fmtMoney(product.base_price)}</span>`
                : ""
            }
          </div>
          ${renderCoins(product.coins)}
          ${
            product.affiliate_url
              ? `<a href="${escapeHtml(product.affiliate_url)}" target="_blank" rel="nofollow sponsored" class="inline-block mt-4 px-5 py-2.5 bg-yellow-400 hover:bg-yellow-500 text-slate-900 font-semibold rounded-lg transition">
                Buy on AliExpress 🛒
              </a>`
              : `<a href="${escapeHtml(product.original_url)}" target="_blank" rel="nofollow" class="inline-block mt-4 px-5 py-2.5 bg-slate-200 text-slate-700 font-semibold rounded-lg">
                Open on AliExpress
              </a>`
          }
        </div>
      </div>

      ${
        product.variants && product.variants.length > 1
          ? renderVariantsTable(product.variants)
          : ""
      }
    </div>
  `;
  resultEl.scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderCoins(coins) {
  if (!coins || !coins.fetched) {
    return `<p class="text-sm text-slate-500">💡 No AliExpress Coins info available for this product.</p>`;
  }
  const parts = [];
  if (coins.amount) parts.push(`Save <strong>${fmtMoney(coins.amount)}</strong>`);
  if (coins.percent) parts.push(`<strong>${Number(coins.percent).toFixed(1)}% off</strong>`);
  if (coins.coins_required) parts.push(`with <strong>${coins.coins_required} coins</strong>`);
  return `
    <div class="bg-yellow-50 border border-yellow-200 rounded-lg px-3 py-2 text-sm text-yellow-900">
      🪙 ${parts.join(" · ")}
    </div>
  `;
}

function renderVariantsTable(variants) {
  const rows = variants
    .map(
      (v) => `
      <tr class="border-t border-slate-200">
        <td class="px-4 py-3">
          <div class="font-medium">${escapeHtml(v.seller.name || v.seller.seller_id)}</div>
          ${
            v.seller.rating
              ? `<div class="text-xs text-slate-500">⭐ ${Number(v.seller.rating).toFixed(2)}</div>`
              : ""
          }
        </td>
        <td class="px-4 py-3 text-right">
          <div class="font-semibold">${fmtMoney(v.total_price)}</div>
          ${
            Number(v.shipping_price) > 0
              ? `<div class="text-xs text-slate-500">+ ${fmtMoney(v.shipping_price)} shipping</div>`
              : ""
          }
        </td>
        <td class="px-4 py-3 text-right">
          ${
            v.affiliate_url
              ? `<a href="${escapeHtml(v.affiliate_url)}" target="_blank" rel="nofollow sponsored" class="px-3 py-1.5 bg-yellow-400 hover:bg-yellow-500 text-slate-900 text-sm font-semibold rounded transition">Buy</a>`
              : `<span class="text-xs text-slate-400">no link</span>`
          }
        </td>
      </tr>
    `
    )
    .join("");

  return `
    <div class="px-6 pb-6">
      <h4 class="font-semibold mb-2 mt-2">💰 ${variants.length} sellers — cheapest first</h4>
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="text-left text-xs text-slate-500 uppercase">
            <tr>
              <th class="px-4 py-2">Seller</th>
              <th class="px-4 py-2 text-right">Total price</th>
              <th class="px-4 py-2"></th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </div>
  `;
}

function escapeHtml(s) {
  if (s == null) return "";
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
