const pages = [
  ["dashboard", "Dashboard"],
  ["clients", "Clientes"],
  ["sessions", "Atendimentos"],
  ["plans", "Planos/Contratos"],
  ["finance", "Financeiro"],
  ["reports", "Relatórios"],
  ["settings", "Configurações"],
];

function setLoading(active) {
  document.getElementById("skeleton").classList.toggle("hidden", !active);
}

function switchPage(key) {
  pages.forEach(([k]) => document.getElementById(`page-${k}`).classList.toggle("hidden", k !== key));
  document.getElementById("page-title").textContent = pages.find(([k]) => k === key)?.[1] || "";
  renderPage(key);
}

function buildMenus() {
  const menu = document.getElementById("menu");
  const mobile = document.getElementById("mobile-menu");
  menu.innerHTML = "";
  mobile.innerHTML = "";
  pages.forEach(([key, label]) => {
    const btn = document.createElement("button");
    btn.className = "ghost";
    btn.textContent = label;
    btn.onclick = () => switchPage(key);
    menu.appendChild(btn);

    const m = document.createElement("button");
    m.className = "ghost";
    m.textContent = label.split("/")[0];
    m.onclick = () => switchPage(key);
    mobile.appendChild(m);
  });
}

async function renderDashboard() {
  const data = await API.dashboard();
  document.getElementById("page-dashboard").innerHTML = `
    <div class="grid-3">
      <div class="card"><h3>Entradas</h3><strong>${Utils.formatCurrency(data.month_income)}</strong></div>
      <div class="card"><h3>Saídas</h3><strong>${Utils.formatCurrency(data.month_expense)}</strong></div>
      <div class="card"><h3>Lucro</h3><strong>${Utils.formatCurrency(data.month_profit)}</strong></div>
    </div>
    <div class="grid-3">
      <div class="card"><h4>Próximos atendimentos</h4><p>${data.upcoming_sessions}</p></div>
      <div class="card"><h4>Atrasos</h4><p>${data.overdue_count}</p></div>
      <div class="card"><h4>Reajustes pendentes</h4><p>${data.pending_adjustments}</p></div>
    </div>`;
}

async function renderClients() {
  const list = await API.clients();
  const rows = list.map(c => [c.name, c.email || "-", c.phone || "-", Utils.formatCurrency(c.default_session_value)]);
  document.getElementById("page-clients").innerHTML = `
    <div class="row"><button id="new-client">Novo cliente</button></div>
    ${Components.table(["Nome", "Email", "Telefone", "Valor Padrão"], rows)}`;
  document.getElementById("new-client").onclick = () => {
    Components.modal("Novo cliente", `
      <form id="form-client" class="grid-2">
        <input name="name" placeholder="Nome" required />
        <input name="email" type="email" placeholder="Email" />
        <input name="phone" placeholder="Telefone" />
        <input name="default_session_value" placeholder="Valor sessão" id="money-client" />
        <button type="submit">Salvar</button>
      </form>
    `);
    Utils.maskMoneyInput(document.getElementById("money-client"));
    document.getElementById("form-client").onsubmit = async e => {
      e.preventDefault();
      const form = new FormData(e.target);
      await API.createClient({
        name: form.get("name"),
        email: form.get("email") || null,
        phone: form.get("phone") || null,
        default_session_value: Utils.currencyToNumber(form.get("default_session_value")),
      });
      Components.closeModal();
      Components.toast("Cliente salvo");
      renderClients();
    };
  };
}

async function renderSessions() {
  const [sessions, clients] = await Promise.all([API.sessions(), API.clients()]);
  document.getElementById("page-sessions").innerHTML = `
    <div class="row">
      <button id="new-session">Nova sessão</button>
      <button id="sync-google" class="ghost">Sincronizar com Google Agenda</button>
    </div>
    ${Components.table(["Cliente", "Data", "Tipo", "Status", "Valor"], sessions.map(s => [
      clients.find(c => c.id === s.client_id)?.name || s.client_id,
      Utils.formatDate(s.scheduled_at),
      s.revenue_type,
      s.status,
      Utils.formatCurrency(s.value),
    ]))}
    <div class="card"><h4>Calendário simples (semanal)</h4><canvas id="calendar-canvas" width="700" height="170"></canvas></div>
  `;
  drawSimpleCalendar(sessions);
  document.getElementById("sync-google").onclick = async () => {
    await API.googleSync();
    Components.toast("Sincronização iniciada");
  };
  document.getElementById("new-session").onclick = () => openSessionForm(clients);
}

function drawSimpleCalendar(sessions) {
  const canvas = document.getElementById("calendar-canvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#2f855a";
  sessions.slice(0, 7).forEach((s, i) => {
    const x = 15 + i * 95;
    const h = 30 + Number(s.value) / 10;
    ctx.fillRect(x, 150 - h, 55, h);
    ctx.fillText(new Date(s.scheduled_at).toLocaleDateString("pt-BR"), x, 165);
  });
}

function openSessionForm(clients) {
  Components.modal("Nova sessão", `
    <form id="form-session" class="grid-2">
      <select name="client_id" required>${clients.map(c => `<option value="${c.id}">${c.name}</option>`).join("")}</select>
      <input name="scheduled_at" type="datetime-local" required />
      <select name="revenue_type"><option>PARTICULAR</option><option>CLINIC</option><option>PLAN</option><option>AVULSO</option></select>
      <input id="money-session" name="value" placeholder="Valor" />
      <button type="submit">Salvar</button>
    </form>
  `);
  Utils.maskMoneyInput(document.getElementById("money-session"));
  document.getElementById("form-session").onsubmit = async e => {
    e.preventDefault();
    const form = new FormData(e.target);
    await API.createSession({
      client_id: Number(form.get("client_id")),
      scheduled_at: new Date(form.get("scheduled_at")).toISOString(),
      revenue_type: form.get("revenue_type"),
      value: Utils.currencyToNumber(form.get("value")),
      status: "PENDENTE",
      duration_minutes: 50,
    });
    Components.closeModal();
    Components.toast("Sessão criada");
    renderSessions();
  };
}

async function renderPlans() {
  const plans = await API.plans();
  document.getElementById("page-plans").innerHTML = `
    <div class="row"><button id="new-plan">Novo plano mensal</button></div>
    ${Components.table(["Nome", "Cliente", "Mensalidade", "Sessões", "Validade"], plans.map(p => [
      p.name,
      p.client_id,
      Utils.formatCurrency(p.monthly_value),
      p.unlimited_sessions ? "Ilimitado" : (p.sessions_included || 0),
      p.ends_at || "Indeterminado"
    ]))}
    <p class="card">Contratos com clínica podem ser gerenciados pela API (`/clinics`, `/contracts`) e facilmente ligados nesta tela.</p>
  `;
  document.getElementById("new-plan").onclick = async () => {
    const clients = await API.clients();
    Components.modal("Novo plano", `
      <form id="form-plan" class="grid-2">
        <select name="client_id">${clients.map(c => `<option value="${c.id}">${c.name}</option>`).join("")}</select>
        <input name="name" placeholder="Nome do plano" required />
        <input id="money-plan" name="monthly_value" placeholder="Mensalidade" />
        <input name="sessions_included" type="number" placeholder="Sessões incluídas" />
        <input name="starts_at" type="date" required />
        <input name="ends_at" type="date" />
        <button type="submit">Salvar</button>
      </form>
    `);
    Utils.maskMoneyInput(document.getElementById("money-plan"));
    document.getElementById("form-plan").onsubmit = async e => {
      e.preventDefault();
      const f = new FormData(e.target);
      await API.createPlan({
        client_id: Number(f.get("client_id")),
        name: f.get("name"),
        monthly_value: Utils.currencyToNumber(f.get("monthly_value")),
        sessions_included: f.get("sessions_included") ? Number(f.get("sessions_included")) : null,
        unlimited_sessions: !f.get("sessions_included"),
        starts_at: f.get("starts_at"),
        ends_at: f.get("ends_at") || null,
      });
      Components.closeModal();
      renderPlans();
    };
  };
}

async function renderFinance() {
  const [transactions, expenses] = await Promise.all([API.transactions(), API.expenses()]);
  document.getElementById("page-finance").innerHTML = `
    <div class="row"><button id="new-tx">Novo lançamento</button><button id="new-expense" class="ghost">Nova despesa</button></div>
    <h4>Lançamentos</h4>
    ${Components.table(["Tipo", "Descrição", "Valor", "Status", "Vencimento"], transactions.map(t => [t.entry_type, t.description, Utils.formatCurrency(t.amount), t.status, t.due_date]))}
    <h4>Despesas recorrentes/variáveis</h4>
    ${Components.table(["Descrição", "Valor", "Recorrente", "Próximo venc.", "Status"], expenses.map(e => [e.description, Utils.formatCurrency(e.amount), e.is_recurring ? "Sim" : "Não", e.next_due_date, e.status]))}
    <div class="card"><a href="http://localhost:8000/api/v1/reports/export/csv?start=2026-01-01&end=2026-12-31" target="_blank">Exportar CSV</a></div>
  `;
  document.getElementById("new-tx").onclick = () => openTxForm();
  document.getElementById("new-expense").onclick = () => openExpenseForm();
}

function openTxForm() {
  Components.modal("Novo lançamento", `
    <form id="form-tx" class="grid-2">
      <select name="entry_type"><option>ENTRADA</option><option>SAIDA</option></select>
      <input name="description" placeholder="Descrição" required />
      <input id="money-tx" name="amount" placeholder="Valor" required />
      <select name="status"><option>PENDENTE</option><option>PAGO</option><option>ATRASADO</option><option>CANCELADO</option><option>ESTORNADO</option></select>
      <input name="due_date" type="date" required />
      <button type="submit">Salvar</button>
    </form>
  `);
  Utils.maskMoneyInput(document.getElementById("money-tx"));
  document.getElementById("form-tx").onsubmit = async e => {
    e.preventDefault();
    const f = new FormData(e.target);
    await API.createTransaction({
      entry_type: f.get("entry_type"),
      description: f.get("description"),
      amount: Utils.currencyToNumber(f.get("amount")),
      status: f.get("status"),
      due_date: f.get("due_date"),
    });
    Components.closeModal();
    renderFinance();
  };
}

function openExpenseForm() {
  Components.modal("Nova despesa", `
    <form id="form-exp" class="grid-2">
      <input name="description" placeholder="Descrição" required />
      <input id="money-exp" name="amount" placeholder="Valor" />
      <select name="is_recurring"><option value="false">Variável</option><option value="true">Recorrente</option></select>
      <input name="next_due_date" type="date" required />
      <button type="submit">Salvar</button>
    </form>
  `);
  Utils.maskMoneyInput(document.getElementById("money-exp"));
  document.getElementById("form-exp").onsubmit = async e => {
    e.preventDefault();
    const f = new FormData(e.target);
    await API.createExpense({
      description: f.get("description"),
      amount: Utils.currencyToNumber(f.get("amount")),
      is_recurring: f.get("is_recurring") === "true",
      next_due_date: f.get("next_due_date"),
      status: "PENDENTE",
    });
    Components.closeModal();
    renderFinance();
  };
}

async function renderReports() {
  const start = new Date();
  const isoStart = `${start.getFullYear()}-${String(start.getMonth() + 1).padStart(2, "0")}-01`;
  const isoEnd = `${start.getFullYear()}-${String(start.getMonth() + 1).padStart(2, "0")}-31`;
  const report = await API.reportPeriod(isoStart, isoEnd);
  document.getElementById("page-reports").innerHTML = `
    <div class="grid-3">
      <div class="card"><h4>Entradas período</h4><strong>${Utils.formatCurrency(report.income_total)}</strong></div>
      <div class="card"><h4>Saídas período</h4><strong>${Utils.formatCurrency(report.expense_total)}</strong></div>
      <div class="card"><h4>Resultado</h4><strong>${Utils.formatCurrency(report.profit_total)}</strong></div>
    </div>
    <div class="card"><h4>Origem (Particular x Clínica etc.)</h4><pre>${JSON.stringify(report.by_origin, null, 2)}</pre></div>
    <div class="card"><h4>Categoria de despesa</h4><pre>${JSON.stringify(report.by_expense_category, null, 2)}</pre></div>
  `;
}

async function renderSettings() {
  const rules = await API.adjustmentRules();
  document.getElementById("page-settings").innerHTML = `
    <div class="row"><button id="new-rule">Nova regra de reajuste anual</button><button id="google-connect" class="ghost">Conectar Google Agenda</button></div>
    ${Components.table(["Tipo", "Valor", "Global", "Cliente", "Contrato", "Último ajuste"], rules.map(r => [r.adjustment_type, r.value, r.applies_globally ? "Sim" : "Não", r.client_id || "-", r.contract_id || "-", r.last_applied_at || "-"]))}
    <div class="card"><button id="google-events" class="ghost">Ver próximos eventos</button><div id="google-events-content"></div></div>
  `;
  document.getElementById("new-rule").onclick = () => {
    Components.modal("Nova regra", `
      <form id="form-rule" class="grid-2">
        <select name="adjustment_type"><option>PERCENT</option><option>FIXED</option></select>
        <input name="value" type="number" step="0.01" placeholder="Valor" required />
        <select name="applies_globally"><option value="true">Global</option><option value="false">Por vínculo</option></select>
        <button type="submit">Salvar</button>
      </form>
    `);
    document.getElementById("form-rule").onsubmit = async e => {
      e.preventDefault();
      const f = new FormData(e.target);
      await API.createAdjustmentRule({
        adjustment_type: f.get("adjustment_type"),
        value: Number(f.get("value")),
        applies_globally: f.get("applies_globally") === "true",
      });
      Components.closeModal();
      renderSettings();
    };
  };
  document.getElementById("google-connect").onclick = async () => {
    const data = await API.googleStart();
    window.open(data.authorization_url, "_blank");
  };
  document.getElementById("google-events").onclick = async () => {
    const data = await API.googleEvents();
    document.getElementById("google-events-content").innerHTML = `<pre>${JSON.stringify(data.items || [], null, 2)}</pre>`;
  };
}

async function renderPage(key) {
  try {
    setLoading(true);
    if (key === "dashboard") await renderDashboard();
    if (key === "clients") await renderClients();
    if (key === "sessions") await renderSessions();
    if (key === "plans") await renderPlans();
    if (key === "finance") await renderFinance();
    if (key === "reports") await renderReports();
    if (key === "settings") await renderSettings();
  } catch (err) {
    Components.toast(err.message, "erro");
  } finally {
    setLoading(false);
  }
}

async function initializeApp() {
  try {
    if (!API.token) return;
    await API.me();
    document.getElementById("login-view").classList.add("hidden");
    document.getElementById("app-view").classList.remove("hidden");
    buildMenus();
    switchPage("dashboard");
  } catch {
    localStorage.removeItem("access_token");
  }
}

document.getElementById("login-form").addEventListener("submit", async e => {
  e.preventDefault();
  try {
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    if (!email || !password) throw new Error("Preencha email e senha.");
    const tokens = await API.login(email, password);
    API.setToken(tokens.access_token);
    Components.toast("Login efetuado");
    initializeApp();
  } catch (err) {
    Components.toast(err.message, "erro");
  }
});

document.getElementById("btn-generate-notifications").onclick = async () => {
  await API.generateNotifications();
  Components.toast("Alertas atualizados");
};

document.getElementById("toggle-sidebar").onclick = () => {
  document.getElementById("sidebar").classList.toggle("hidden");
};

document.getElementById("toggle-theme").onclick = () => {
  const dark = document.body.dataset.theme === "dark";
  document.body.dataset.theme = dark ? "" : "dark";
};

initializeApp();
