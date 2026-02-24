window.Components = {
  toast(message, type = "info") {
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = `${type.toUpperCase()}: ${message}`;
    document.getElementById("toast-container").appendChild(el);
    setTimeout(() => el.remove(), 3200);
  },
  modal(title, html) {
    document.getElementById("modal-title").textContent = title;
    document.getElementById("modal-body").innerHTML = html;
    document.getElementById("modal").classList.remove("hidden");
  },
  closeModal() {
    document.getElementById("modal").classList.add("hidden");
  },
  table(headers, rows) {
    if (!rows.length) return `<p class="card">Nenhum registro encontrado.</p>`;
    return `<div class="table-wrap"><table><thead><tr>${headers.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  },
};

document.getElementById("modal-close").addEventListener("click", () => Components.closeModal());
