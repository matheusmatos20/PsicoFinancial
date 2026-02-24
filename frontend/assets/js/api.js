const API_BASE = "http://localhost:8000/api/v1";

window.API = {
  token: localStorage.getItem("access_token") || "",

  setToken(token) {
    this.token = token;
    localStorage.setItem("access_token", token);
  },

  async request(path, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
      ...(options.headers || {}),
    };
    const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
    if (res.status === 204) return null;
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || "Erro de requisição");
    return data;
  },

  login(email, password) {
    return this.request("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
  },

  me() { return this.request("/auth/me"); },
  dashboard() { return this.request("/reports/dashboard"); },
  clients() { return this.request("/clients"); },
  createClient(payload) { return this.request("/clients", { method: "POST", body: JSON.stringify(payload) }); },
  sessions() { return this.request("/sessions"); },
  createSession(payload) { return this.request("/sessions", { method: "POST", body: JSON.stringify(payload) }); },
  plans() { return this.request("/plans"); },
  createPlan(payload) { return this.request("/plans", { method: "POST", body: JSON.stringify(payload) }); },
  transactions() { return this.request("/transactions"); },
  createTransaction(payload) { return this.request("/transactions", { method: "POST", body: JSON.stringify(payload) }); },
  expenses() { return this.request("/expenses"); },
  createExpense(payload) { return this.request("/expenses", { method: "POST", body: JSON.stringify(payload) }); },
  notifications() { return this.request("/notifications"); },
  generateNotifications() { return this.request("/notifications/generate", { method: "POST" }); },
  reportPeriod(start, end) { return this.request(`/reports/period?start=${start}&end=${end}`); },
  adjustmentRules() { return this.request("/settings/adjustments"); },
  createAdjustmentRule(payload) { return this.request("/settings/adjustments", { method: "POST", body: JSON.stringify(payload) }); },
  googleStart() { return this.request("/google/oauth/start"); },
  googleEvents() { return this.request("/google/calendar/events"); },
  googleSync() { return this.request("/google/calendar/sync", { method: "POST" }); },
};
