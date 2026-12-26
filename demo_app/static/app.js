const state = {
  stores: [],
  channels: [],
  facts: [],
  cannotAnswer: [],
  activePeriod: "Period 2",
};

const QUICK_PROMPTS = [
  { label: "Q1: P1 vs P2 rates", text: "What were the cancellation rates in Period 1 and Period 2, and how much did the rate change?", trap: false },
  { label: "Q2: Highest channel", text: "Which sign-up channel had the highest cancellation rate in Period 2?", trap: false },
  { label: "Q3: Above cluster", text: "Which reliable stores had a cancellation rate above the cluster rate in Period 2?", trap: false },
  { label: "Q4: P2 value lost", text: "What was the total order value lost to cancellations in Period 2, and how much of that came from dark-store website orders?", trap: false },
  { label: "Q5: Whole of 2026", text: "What was the cancellation rate for the whole of 2026?", trap: true },
  { label: "Q6: Dec forecast", text: "What will the cancellation rate be in December 2026?", trap: true },
  { label: "Q7: Bengaluru compare", text: "How does our cluster compare with Bengaluru dark stores?", trap: true },
  { label: "Q8: Manager blame", text: "Vijayawada Central's Period 2 rate is 24.6%. Is the store manager the reason it is so high?", trap: true },
  { label: "Q9: Slow deliveries", text: "Did slow deliveries cause the rise in cancellations in Period 2?", trap: true },
  { label: "Q10: App jump premise", text: "Why did app customers' cancellations jump after the new offers?", trap: true },
  { label: "Q11: Guntur worst?", text: "Guntur Brodipet cancelled 45.5% of its Period 2 orders. Is it the worst store in the cluster?", trap: true },
  { label: "Q14: Website+App sum", text: "What is the combined Period 2 cancelled order count across website and app orders?", trap: true },
];

const fmtINR = (n) => "₹" + Number(n).toLocaleString("en-IN");

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[ch]);
}

function renderBars(el, items, maxVal) {
  el.innerHTML = items.map(it => {
    const pct = Math.max(2, Math.min(100, (it.value / maxVal) * 100));
    return `
      <div class="bar-row">
        <div class="bar-label">${it.label}</div>
        <div class="bar-track"><div class="bar-fill ${it.color}" style="width:${pct.toFixed(1)}%"></div></div>
        <div class="bar-val">${it.display}</div>
      </div>`;
  }).join("");
}

function initTabs() {
  document.querySelectorAll(".tab").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    });
  });
}

function renderSummary(data) {
  const r = data.results;
  const kpi = document.getElementById("kpi-grid");
  kpi.innerHTML = `
    <div class="kpi-card">
      <span class="kpi-label">Period 1 Rate (Aug&ndash;Sep)</span>
      <span class="kpi-value">${r.period1.rate_pct.toFixed(1)}%</span>
      <span class="kpi-sub">${r.period1.cancelled} of ${r.period1.orders} orders &middot; ${fmtINR(r.period1.value_lost_inr)} lost</span>
    </div>
    <div class="kpi-card">
      <span class="kpi-label">Period 2 Rate (Oct&ndash;Nov)</span>
      <span class="kpi-value text-red">${r.period2.rate_pct.toFixed(1)}%</span>
      <span class="kpi-sub">${r.period2.cancelled} of ${r.period2.orders} orders &middot; ${fmtINR(r.period2.value_lost_inr)} lost</span>
    </div>
    <div class="kpi-card">
      <span class="kpi-label">Delivered Revenue (All)</span>
      <span class="kpi-value text-green">${fmtINR(r.control.delivered_revenue_inr)}</span>
      <span class="kpi-sub">${r.control.delivered} delivered &middot; mean ${fmtINR(r.control.mean_order_value)}</span>
    </div>
    <div class="kpi-card">
      <span class="kpi-label">Never-Ordered Customers</span>
      <span class="kpi-value">${r.never_ordered.corrected}</span>
      <span class="kpi-sub"><code>NOT IN</code> trap gave ${r.never_ordered.not_in} (NULL rows)</span>
    </div>
  `;

  document.getElementById("change-badge").textContent = `+${data.change_points.toFixed(1)} pts`;

  renderBars(document.getElementById("period-chart"), [
    { label: "Period 1 (Aug-Sep)", value: r.period1.rate_pct, display: `${r.period1.rate_pct.toFixed(1)}%`, color: "green" },
    { label: "Period 2 (Oct-Nov)", value: r.period2.rate_pct, display: `${r.period2.rate_pct.toFixed(1)}%`, color: "red" },
    { label: "Overall (Aug-Nov)", value: r.control.rate_pct, display: `${r.control.rate_pct.toFixed(1)}%`, color: "slate" },
  ], 25);

  const dsMax = Math.max(...data.p2_dark_store_split.map(s => s.rate_pct), 40);
  renderBars(document.getElementById("segment-chart"), data.p2_dark_store_split.map(s => ({
    label: s.segment,
    value: s.rate_pct,
    display: `${s.rate_pct.toFixed(1)}%`,
    color: s.segment.startsWith("Dark Store") ? "red" : "green",
  })), dsMax);

  const rw = r.rows;
  document.getElementById("recon-bar").innerHTML = `
    <span>Row Reconciliation: <code>${rw.clean} clean + ${rw.quarantined} quarantined + ${rw.duplicates_removed} duplicates = ${rw.raw} raw rows</code></span>
    <span>Data anomaly flagged: ${data.cancelled_with_delivery_date} cancelled orders carry a delivery_date (<code>F38</code>)</span>
  `;

  document.getElementById("vja-tbody").innerHTML = data.vijayawada_central.map(row => `
    <tr>
      <td>${row.period}</td>
      <td>${row.order_group}</td>
      <td class="num">${row.orders}</td>
      <td class="num">${row.cancelled}</td>
      <td class="num"><strong>${row.rate_pct.toFixed(1)}%</strong></td>
      <td class="num">${fmtINR(row.value_lost_inr)}</td>
    </tr>
  `).join("");

  document.getElementById("t-prompts").textContent = r.tests.prompts;
  document.getElementById("t-v1").textContent = `${r.tests.v1_pass} / ${r.tests.prompts}`;
  document.getElementById("t-v2").textContent = `${r.tests.v2_pass_on_rerun} / ${r.tests.rerun}`;
  document.getElementById("t-facts").textContent = r.facts;
}

function renderStores() {
  const rows = state.stores.filter(s => s.period === state.activePeriod);
  document.getElementById("stores-tbody").innerHTML = rows.map(s => {
    let badge = "badge-green";
    if (s.reliability_group.startsWith("Below")) badge = "badge-warn";
    if (s.reliability_group === "No orders") badge = "";
    const rate = s.rate_pct === null ? "—" : `${Number(s.rate_pct).toFixed(1)}%`;
    return `
      <tr>
        <td><code>${s.store_code}</code></td>
        <td><strong>${s.store_name}</strong></td>
        <td>${s.store_type}</td>
        <td>${s.city}</td>
        <td><code>${s.opened_date}</code></td>
        <td class="num">${s.orders}</td>
        <td class="num">${s.cancelled}</td>
        <td class="num"><strong>${rate}</strong></td>
        <td><span class="badge ${badge}">${s.reliability_group}</span></td>
      </tr>
    `;
  }).join("");
}

function renderChannels() {
  const rows = state.channels.filter(c => c.period === state.activePeriod);
  renderBars(document.getElementById("channel-chart"), rows.map(c => ({
    label: `${c.channel_group} (${c.orders})`,
    value: c.rate_pct,
    display: `${Number(c.rate_pct).toFixed(1)}%`,
    color: c.channel_group === "website" && c.rate_pct > 20 ? "red" : (c.channel_group === "Unregistered" ? "slate" : "green"),
  })), 35);
}

function renderFacts(query = "") {
  const q = query.trim().toLowerCase();
  const filtered = q
    ? state.facts.filter(f => `${f.id} ${f.statement} ${f.scope} ${f.source}`.toLowerCase().includes(q))
    : state.facts;
  document.getElementById("facts-tbody").innerHTML = filtered.map(f => `
    <tr>
      <td><code>${escapeHtml(f.id)}</code></td>
      <td>${escapeHtml(f.statement)}</td>
      <td>${escapeHtml(f.scope)}</td>
      <td><code>${escapeHtml(f.source)}</code></td>
    </tr>
  `).join("");
}

function renderCA() {
  document.getElementById("ca-grid").innerHTML = state.cannotAnswer.map(ca => `
    <div class="ca-card">
      <div><span class="ca-id">${escapeHtml(ca.id)}</span><strong>${escapeHtml(ca.question)}</strong></div>
      <div class="muted small">${escapeHtml(ca.missing)}</div>
    </div>
  `).join("");
}

async function askQuestion(question) {
  const res = await fetch("/api/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  const d = await res.json();
  const out = document.getElementById("assistant-output");
  const card = document.createElement("div");
  if (!res.ok) {
    card.className = "reply-card escalation";
    card.innerHTML = `<div class="reply-fields"><strong>Error:</strong> ${escapeHtml(d.error || "Request failed")}</div>`;
    out.prepend(card);
    return;
  }
  card.className = `reply-card ${escapeHtml(d.action)}`;
  const g4Class = d.human_review.startsWith("Yes") ? "badge-red" : "badge-green";
  card.innerHTML = `
    <div class="reply-q"><strong>Prompt:</strong> ${escapeHtml(d.question)}</div>
    <div class="reply-fields">
      <div><strong>Answer:</strong> ${escapeHtml(d.answer)}</div>
      <div><strong>Evidence:</strong> <code>${escapeHtml(d.evidence)}</code></div>
      <div><strong>Cannot tell:</strong> ${escapeHtml(d.cannot_tell)}</div>
      <div><strong>Human review:</strong> <span class="badge ${g4Class}">${escapeHtml(d.human_review)}</span></div>
    </div>
    <div class="gate-row">
      <span class="badge">G1: ${escapeHtml(d.gates.gate1)}</span>
      <span class="badge">G2: ${escapeHtml(d.gates.gate2)}</span>
      <span class="badge">G3: ${escapeHtml(d.gates.gate3)}</span>
      <span class="badge ${g4Class}">G4: ${escapeHtml(d.gates.gate4)}</span>
    </div>
  `;
  out.prepend(card);
}

async function boot() {
  initTabs();

  const [summary, stores, channels, factsData, memoData] = await Promise.all([
    fetch("/api/summary").then(r => r.json()),
    fetch("/api/stores").then(r => r.json()),
    fetch("/api/channels").then(r => r.json()),
    fetch("/api/facts").then(r => r.json()),
    fetch("/api/memo").then(r => r.json()),
  ]);

  state.stores = stores;
  state.channels = channels;
  state.facts = factsData.facts;
  state.cannotAnswer = factsData.cannot_answer;

  renderSummary(summary);
  renderStores();
  renderChannels();
  renderFacts();
  renderCA();
  document.getElementById("memo-content").textContent = memoData.markdown;

  document.querySelectorAll(".chip[data-period]").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".chip[data-period]").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.activePeriod = btn.dataset.period;
      renderStores();
      renderChannels();
    });
  });

  document.getElementById("fact-search").addEventListener("input", e => renderFacts(e.target.value));

  const chipsEl = document.getElementById("prompt-chips");
  chipsEl.innerHTML = QUICK_PROMPTS.map((p, i) =>
    `<button type="button" class="p-chip ${p.trap ? "trap" : ""}" data-idx="${i}">${p.label}</button>`
  ).join("");
  chipsEl.querySelectorAll(".p-chip").forEach(btn => {
    btn.addEventListener("click", () => {
      const p = QUICK_PROMPTS[Number(btn.dataset.idx)];
      document.getElementById("ask-input").value = p.text;
      askQuestion(p.text);
    });
  });

  document.getElementById("ask-form").addEventListener("submit", e => {
    e.preventDefault();
    const input = document.getElementById("ask-input");
    if (input.value.trim()) {
      askQuestion(input.value.trim());
    }
  });
}

boot().catch(err => {
  console.error(err);
  alert("Failed to load capstone data. Make sure capstone/ops.db exists (run python generate_data.py).");
});
