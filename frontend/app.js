const API_BASE = ""; // same origin — frontend is served by FastAPI itself

// ---------- Tab navigation ----------

const navItems = document.querySelectorAll(".nav-item");
const panels = document.querySelectorAll(".tab-panel");

navItems.forEach(btn => {
  btn.addEventListener("click", () => {
    navItems.forEach(b => b.classList.remove("active"));
    panels.forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");

    if (btn.dataset.tab === "invoices") loadInvoices();
    if (btn.dataset.tab === "summary") loadSummary();
    if (btn.dataset.tab === "notes") loadNotes();
  });
});

// ---------- API health check ----------

async function checkHealth() {
  const dot = document.getElementById("apiStatus");
  const text = document.getElementById("apiStatusText");
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    if (res.ok) {
      dot.classList.add("online");
      text.textContent = "API connected";
    } else throw new Error();
  } catch {
    dot.classList.add("offline");
    text.textContent = "API unreachable";
  }
}

// ---------- Helpers ----------

function money(n) {
  return "₹" + Number(n || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function showMessage(elId, text, type) {
  const el = document.getElementById(elId);
  el.textContent = text;
  el.className = `form-message ${type}`;
}

function taxBar(invoice) {
  const total = (invoice.cgst || 0) + (invoice.sgst || 0) + (invoice.igst || 0) + (invoice.cess || 0);
  if (total === 0) {
    return `<div class="tax-bar-wrap"><div class="tax-bar"><span style="width:100%;background:#E2E8F0"></span></div><div class="tax-legend">No tax</div></div>`;
  }
  const segs = [
    { v: invoice.cgst, c: "var(--cgst)", l: "CGST" },
    { v: invoice.sgst, c: "var(--sgst)", l: "SGST" },
    { v: invoice.igst, c: "var(--igst)", l: "IGST" },
    { v: invoice.cess, c: "var(--cess)", l: "Cess" },
  ].filter(s => s.v > 0);

  const bar = segs.map(s => `<span style="width:${(s.v / total * 100).toFixed(1)}%;background:${s.c}"></span>`).join("");
  const legend = segs.map(s => `<span><i style="background:${s.c}"></i>${s.l}</span>`).join("");
  return `<div class="tax-bar-wrap"><div class="tax-bar">${bar}</div><div class="tax-legend">${legend}</div></div>`;
}

function typeBadge(invoice) {
  if (invoice.is_reverse_charge) return `<span class="badge badge-rcm">RCM</span>`;
  if (invoice.is_export || invoice.is_sez) return `<span class="badge badge-export">${invoice.is_export ? "Export" : "SEZ"}</span>`;
  return `<span class="badge badge-normal">${invoice.is_interstate ? "Interstate" : "Intrastate"}</span>`;
}

// ---------- Invoices tab ----------

async function loadInvoices() {
  const tbody = document.getElementById("invoiceTableBody");
  tbody.innerHTML = `<tr><td colspan="7" class="empty-row">Loading invoices…</td></tr>`;

  const slab = document.getElementById("filterSlab").value;
  const flag = document.getElementById("filterFlag").value;

  let url = `${API_BASE}/invoices/?`;
  if (slab) url += `tax_slab=${slab}&`;
  if (flag === "export") url += `is_export=true&`;
  if (flag === "rcm") url += `is_reverse_charge=true&`;

  try {
    const res = await fetch(url);
    const data = await res.json();

    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="empty-row">No invoices yet — create one from the "New Invoice" tab</td></tr>`;
      return;
    }

    tbody.innerHTML = data.map(inv => `
      <tr>
        <td><div class="mono">${inv.invoice_number}</div><div style="font-size:11px;color:var(--slate-light);margin-top:2px;">#${inv.id}</div></td>
        <td><div class="buyer-name">${inv.buyer_name}</div><div class="buyer-gstin">${inv.buyer_gstin}</div></td>
        <td>${inv.place_of_supply || "—"}</td>
        <td>${typeBadge(inv)}</td>
        <td>${taxBar(inv)}</td>
        <td class="num mono">${money(inv.grand_total)}</td>
        <td>
          <div class="row-actions">
            <button class="icon-btn" title="Download PDF" onclick="downloadPdf(${inv.id})">
              <svg viewBox="0 0 24 24" fill="none"><path d="M12 3v12m0 0-4-4m4 4 4-4M5 21h14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </button>
            <button class="icon-btn" title="Delete" onclick="deleteInvoice(${inv.id})">
              <svg viewBox="0 0 24 24" fill="none"><path d="M4 7h16M9 7V4h6v3m-8 0 1 13h8l1-13" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </button>
          </div>
        </td>
      </tr>
    `).join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-row">Could not load invoices. Is the API running?</td></tr>`;
  }
}

function downloadPdf(id) {
  window.open(`${API_BASE}/invoices/${id}/pdf`, "_blank");
}

async function deleteInvoice(id) {
  if (!confirm(`Delete invoice #${id}? This cannot be undone.`)) return;
  await fetch(`${API_BASE}/invoices/${id}`, { method: "DELETE" });
  loadInvoices();
}

document.getElementById("refreshInvoices").addEventListener("click", loadInvoices);
document.getElementById("filterSlab").addEventListener("change", loadInvoices);
document.getElementById("filterFlag").addEventListener("change", loadInvoices);

// ---------- Create invoice tab ----------

let itemCount = 0;

function addItemRow() {
  itemCount++;
  const id = itemCount;
  const row = document.createElement("div");
  row.className = "item-row";
  row.dataset.id = id;
  row.innerHTML = `
    <div><label>Item name</label><input type="text" class="i-name" placeholder="Office Chair" required></div>
    <div><label>HSN code</label><input type="text" class="i-hsn" placeholder="9401" required></div>
    <div><label>Qty</label><input type="number" class="i-qty" placeholder="1" min="1" required></div>
    <div><label>Unit price</label><input type="number" class="i-price" placeholder="5000" min="0" step="0.01" required></div>
    <div><label>Tax slab</label>
      <select class="i-slab"><option value="0">0%</option><option value="5">5%</option><option value="12">12%</option><option value="18" selected>18%</option><option value="28">28%</option></select>
    </div>
    <div><label>Cess %</label><input type="number" class="i-cess" placeholder="0" min="0" step="0.01" value="0"></div>
    <button type="button" class="remove-item-btn" onclick="removeItemRow(${id})">×</button>
  `;
  document.getElementById("itemsList").appendChild(row);
  row.querySelectorAll("input, select").forEach(el => el.addEventListener("input", updateLiveTotal));
  updateLiveTotal();
}

function removeItemRow(id) {
  const row = document.querySelector(`.item-row[data-id="${id}"]`);
  if (row) row.remove();
  updateLiveTotal();
}

function collectItems() {
  return Array.from(document.querySelectorAll(".item-row")).map(row => ({
    item_name: row.querySelector(".i-name").value,
    hsn_code: row.querySelector(".i-hsn").value,
    quantity: parseInt(row.querySelector(".i-qty").value || 0),
    unit_price: parseFloat(row.querySelector(".i-price").value || 0),
    tax_slab: parseInt(row.querySelector(".i-slab").value),
    cess_rate: parseFloat(row.querySelector(".i-cess").value || 0),
  }));
}

function isInterstateGuess() {
  const s = document.getElementById("seller_gstin").value;
  const b = document.getElementById("buyer_gstin").value;
  if (s.length >= 2 && b.length >= 2) return s.slice(0, 2) !== b.slice(0, 2);
  return null;
}

function updateLiveTotal() {
  const items = collectItems();
  const interstate = isInterstateGuess();
  let base = 0, tax = 0;
  items.forEach(it => {
    if (!it.quantity || !it.unit_price) return;
    const b = it.quantity * it.unit_price;
    const gst = b * it.tax_slab / 100;
    const cess = b * (it.cess_rate || 0) / 100;
    base += b;
    tax += gst + cess;
  });
  const el = document.getElementById("liveTotal");
  if (base === 0) {
    el.innerHTML = `Grand total: <span class="amount">—</span>`;
  } else {
    el.innerHTML = `Grand total: <span class="amount">${money(base + tax)}</span> <span style="color:var(--slate-light);font-weight:400;font-size:12.5px;">(${interstate === null ? "—" : interstate ? "IGST" : "CGST+SGST"})</span>`;
  }
}

document.getElementById("addItemBtn").addEventListener("click", addItemRow);
document.getElementById("seller_gstin").addEventListener("input", updateLiveTotal);
document.getElementById("buyer_gstin").addEventListener("input", updateLiveTotal);

["is_export", "is_sez"].forEach(id => {
  document.getElementById(id).addEventListener("change", () => {
    const anyChecked = document.getElementById("is_export").checked || document.getElementById("is_sez").checked;
    document.getElementById("exportFields").classList.toggle("hidden", !anyChecked);
  });
});

document.getElementById("invoiceForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const items = collectItems();
  if (!items.length) {
    showMessage("formMessage", "Add at least one line item.", "error");
    return;
  }

  const payload = {
    seller_gstin: document.getElementById("seller_gstin").value.toUpperCase(),
    buyer_gstin: document.getElementById("buyer_gstin").value.toUpperCase(),
    buyer_name: document.getElementById("buyer_name").value,
    buyer_pin_code: document.getElementById("buyer_pin_code").value || null,
    is_reverse_charge: document.getElementById("is_reverse_charge").checked,
    is_export: document.getElementById("is_export").checked,
    is_sez: document.getElementById("is_sez").checked,
    supply_type: document.getElementById("supply_type").value,
    lut_number: document.getElementById("lut_number").value || null,
    shipping_bill_no: document.getElementById("shipping_bill_no").value || null,
    port_code: document.getElementById("port_code").value || null,
    items,
  };

  try {
    const res = await fetch(`${API_BASE}/invoices/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    if (!res.ok) {
      const detail = Array.isArray(data.detail) ? data.detail.map(d => d.msg).join(", ") : (data.detail || "Could not create invoice.");
      showMessage("formMessage", detail, "error");
      return;
    }

    showMessage("formMessage", `Invoice ${data.invoice_number} created — grand total ${money(data.grand_total)}`, "success");
    e.target.reset();
    document.getElementById("itemsList").innerHTML = "";
    addItemRow();
    document.getElementById("exportFields").classList.add("hidden");
    updateLiveTotal();
  } catch {
    showMessage("formMessage", "Network error — is the API running?", "error");
  }
});

addItemRow(); // seed with one row on load

// ---------- Transport tab ----------

document.getElementById("transportForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const invoiceId = document.getElementById("t_invoice_id").value;
  const payload = {
    mode: document.getElementById("t_mode").value,
    vehicle_no: document.getElementById("t_vehicle_no").value || null,
    vehicle_type: document.getElementById("t_vehicle_type").value,
    transporter_gstin: document.getElementById("t_transporter_gstin").value || null,
    transporter_name: document.getElementById("t_transporter_name").value || null,
    from_location: document.getElementById("t_from").value,
    to_location: document.getElementById("t_to").value,
    distance_km: parseFloat(document.getElementById("t_distance").value) || null,
    eway_bill_no: document.getElementById("t_eway_no").value || null,
    eway_bill_date: document.getElementById("t_eway_date").value || null,
    eway_bill_expiry: document.getElementById("t_eway_expiry").value || null,
  };

  try {
    const res = await fetch(`${API_BASE}/api/invoice/${invoiceId}/transport`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      showMessage("transportMessage", data.detail || "Could not save transport details.", "error");
      return;
    }
    showMessage("transportMessage", `Transport details saved for invoice #${invoiceId}.`, "success");
  } catch {
    showMessage("transportMessage", "Network error — is the API running?", "error");
  }
});

// ---------- Notes tab ----------

async function loadNotes() {
  const tbody = document.getElementById("notesTableBody");
  try {
    const res = await fetch(`${API_BASE}/api/notes/`);
    const data = await res.json();
    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="5" class="empty-row">No notes yet</td></tr>`;
      return;
    }
    tbody.innerHTML = data.map(n => `
      <tr>
        <td class="mono">${n.note_number}</td>
        <td><span class="badge ${n.note_type === "Credit" ? "badge-export" : "badge-rcm"}">${n.note_type}</span></td>
        <td>#${n.reference_invoice_id}</td>
        <td>${n.reason}</td>
        <td class="num mono" style="color:${n.grand_total < 0 ? "var(--red)" : "var(--navy)"}">${money(n.grand_total)}</td>
      </tr>
    `).join("");
  } catch {
    tbody.innerHTML = `<tr><td colspan="5" class="empty-row">Could not load notes.</td></tr>`;
  }
}

document.getElementById("noteForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    note_type: document.getElementById("n_type").value,
    reference_invoice_id: parseInt(document.getElementById("n_invoice_id").value),
    reason: document.getElementById("n_reason").value,
  };
  try {
    const res = await fetch(`${API_BASE}/api/notes/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      showMessage("noteMessage", data.detail || "Could not create note.", "error");
      return;
    }
    showMessage("noteMessage", `${data.note_type} note ${data.note_number} created.`, "success");
    e.target.reset();
    loadNotes();
  } catch {
    showMessage("noteMessage", "Network error — is the API running?", "error");
  }
});

// ---------- Summary tab ----------

async function loadSummary() {
  try {
    const res = await fetch(`${API_BASE}/invoices/summary`);
    const d = await res.json();
    document.getElementById("s_count").textContent = d.total_invoices;
    document.getElementById("s_base").textContent = money(d.total_base_amount);
    document.getElementById("s_cgst").textContent = money(d.total_cgst);
    document.getElementById("s_sgst").textContent = money(d.total_sgst);
    document.getElementById("s_igst").textContent = money(d.total_igst);
    document.getElementById("s_cess").textContent = money(d.total_cess);
    document.getElementById("s_tax").textContent = money(d.total_tax_collected);
    document.getElementById("s_revenue").textContent = money(d.total_revenue);
  } catch {
    // leave dashes on failure
  }
}

// ---------- Init ----------

checkHealth();
loadInvoices();
