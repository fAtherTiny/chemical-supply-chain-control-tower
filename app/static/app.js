const statusFilter = document.querySelector("#status-filter");
const searchInput = document.querySelector("#material-search");
const delaySlider = document.querySelector("#delay-slider");
const rows = document.querySelector("#material-rows");
const detail = document.querySelector("#material-detail");
const listError = document.querySelector("#list-error");

async function getJson(url) {
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "The demo service returned an error.");
  return data;
}

function badge(status) {
  const className = status === "At risk" ? "danger" : status === "Watch" ? "warning" : "good";
  return `<span class="badge ${className}">${status}</span>`;
}

function renderRows(items) {
  document.querySelector("#result-count").textContent = `${items.length} materials`;
  rows.innerHTML = items.map((material) => `
    <tr>
      <td><button class="material-link" data-material="${material.id}"><strong>${material.id}</strong><span>${material.name}</span></button></td>
      <td>${material.supplier}</td>
      <td>${material.coverage_days} d</td>
      <td>${material.scenario_arrival_days} d</td>
      <td>${badge(material.status)}</td>
    </tr>`).join("");
  rows.querySelectorAll("[data-material]").forEach((button) => {
    button.addEventListener("click", () => loadDetail(button.dataset.material));
  });
}

async function loadDetail(id) {
  try {
    const params = new URLSearchParams({delay_days: delaySlider.value});
    const item = await getJson(`/api/materials/${encodeURIComponent(id)}?${params}`);
    detail.innerHTML = `
      <div class="detail-title"><div><h2>${item.name}</h2><p>${item.id} <span>·</span> ${item.category}</p></div>${badge(item.status)}</div>
      <p class="supplier-name">${item.supplier}</p>
      <div class="position-grid">
        <div><span>ON HAND</span><strong>${item.on_hand.toLocaleString()} <small>${item.unit}</small></strong></div>
        <div><span>DAILY DEMAND</span><strong>${item.daily_demand.toLocaleString()} <small>${item.unit}/day</small></strong></div>
        <div><span>STOCK COVER</span><strong>${item.coverage_days} <small>days</small></strong></div>
        <div><span>ORDER</span><strong>${item.order}</strong></div>
      </div>
      <div class="arrival-track">
        <div class="track-heading"><span>DEMO TIMELINE</span><span>+${delaySlider.value} day scenario</span></div>
        <div class="track"><span class="cover-bar" style="width:${Math.min(100, item.coverage_days / Math.max(item.scenario_arrival_days, 1) * 100)}%"></span><span class="arrival-marker" style="left:${Math.min(98, item.scenario_arrival_days / Math.max(item.scenario_arrival_days, item.coverage_days) * 100)}%"></span></div>
        <div class="track-labels"><span>Today</span><span>Stock cover ${item.coverage_days} d</span><span>Arrival ${item.scenario_arrival_days} d</span></div>
      </div>
      <div class="gap-callout ${item.gap_days > 0 ? "gap" : ""}"><span>PROJECTED ARRIVAL GAP</span><strong>${item.gap_days} days <small>≈ ${item.arrival_gap_units.toLocaleString()} ${item.unit}</small></strong></div>
      <p class="boundary-note">Calculation: stock on hand ÷ average daily demand, compared with expected arrival plus the selected delay. Inbound quantity is not treated as available before receipt.</p>`;
  } catch (error) {
    detail.innerHTML = `<p class="error" role="alert">${error.message}</p>`;
  }
}

async function refresh() {
  listError.hidden = true;
  document.querySelector("#delay-value").textContent = delaySlider.value;
  try {
    const delay = new URLSearchParams({delay_days: delaySlider.value});
    const [overview, list] = await Promise.all([
      getJson(`/api/overview?${delay}`),
      getJson(`/api/materials?${new URLSearchParams({delay_days: delaySlider.value, status: statusFilter.value, q: searchInput.value})}`),
    ]);
    document.querySelector("#material-count").textContent = overview.material_count;
    document.querySelector("#risk-count").textContent = overview.at_risk_count;
    document.querySelector("#watch-count").textContent = overview.watch_count;
    document.querySelector("#covered-count").textContent = overview.covered_count;
    renderRows(list.items);
  } catch (error) {
    listError.textContent = error.message;
    listError.hidden = false;
  }
}

statusFilter.addEventListener("change", refresh);
searchInput.addEventListener("input", refresh);
delaySlider.addEventListener("input", refresh);
refresh();
