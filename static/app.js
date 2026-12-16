if (location.protocol === "file:") {
  document.querySelector("main").insertAdjacentHTML(
    "afterbegin",
    '<p class="painel erro">Esta página precisa do servidor. Rode <code>python3 app.py</code> ' +
      'e acesse <a href="http://127.0.0.1:8000">http://127.0.0.1:8000</a>.</p>'
  );
}

const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

const form = document.getElementById("form-transacao");
const erroEl = document.getElementById("erro");
const filtroMes = document.getElementById("filtro-mes");
const listaEl = document.getElementById("lista-transacoes");
const vazioEl = document.getElementById("vazio");
const categoriasEl = document.getElementById("categorias-resumo");

function hojeISO() {
  const d = new Date();
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 10);
}

function formatarData(iso) {
  const [a, m, d] = iso.split("-");
  return `${d}/${m}/${a}`;
}

function queryMes() {
  return filtroMes.value ? `?mes=${filtroMes.value}` : "";
}

async function carregar() {
  const [transacoes, resumo] = await Promise.all([
    fetch(`/api/transacoes${queryMes()}`).then((r) => r.json()),
    fetch(`/api/resumo${queryMes()}`).then((r) => r.json()),
  ]);
  renderTransacoes(transacoes);
  renderResumo(resumo);
}

function renderTransacoes(transacoes) {
  listaEl.replaceChildren();
  vazioEl.hidden = transacoes.length > 0;

  for (const t of transacoes) {
    const tr = document.createElement("tr");
    const sinal = t.tipo === "receita" ? "+" : "−";
    const celulas = [
      formatarData(t.data),
      t.descricao,
      t.categoria,
    ];
    for (const texto of celulas) {
      const td = document.createElement("td");
      td.textContent = texto;
      tr.appendChild(td);
    }

    const tdValor = document.createElement("td");
    tdValor.className = `num valor-${t.tipo}`;
    tdValor.textContent = `${sinal} ${moeda.format(t.valor)}`;
    tr.appendChild(tdValor);

    const tdAcao = document.createElement("td");
    const btn = document.createElement("button");
    btn.className = "remover";
    btn.title = "Remover";
    btn.textContent = "✕";
    btn.addEventListener("click", () => remover(t.id));
    tdAcao.appendChild(btn);
    tr.appendChild(tdAcao);

    listaEl.appendChild(tr);
  }
}

function renderResumo(resumo) {
  document.getElementById("total-receitas").textContent = moeda.format(resumo.receitas);
  document.getElementById("total-despesas").textContent = moeda.format(resumo.despesas);
  const saldoEl = document.getElementById("saldo");
  saldoEl.textContent = moeda.format(resumo.saldo);
  saldoEl.style.color = resumo.saldo < 0 ? "#dc2626" : "";

  categoriasEl.replaceChildren();
  const entradas = Object.entries(resumo.despesas_por_categoria);
  if (entradas.length === 0) {
    const li = document.createElement("li");
    li.className = "vazio";
    li.textContent = "Sem despesas no período.";
    categoriasEl.appendChild(li);
    return;
  }
  const maior = entradas[0][1];
  for (const [categoria, valor] of entradas) {
    const li = document.createElement("li");
    li.innerHTML = `
      <div class="rotulo"><span></span><span></span></div>
      <div class="trilho"><div class="preenchido"></div></div>`;
    const [nomeEl, valorEl] = li.querySelectorAll(".rotulo span");
    nomeEl.textContent = categoria;
    valorEl.textContent = moeda.format(valor);
    li.querySelector(".preenchido").style.width = `${(valor / maior) * 100}%`;
    categoriasEl.appendChild(li);
  }
}

async function remover(id) {
  if (!confirm("Remover esta transação?")) return;
  await fetch(`/api/transacoes/${id}`, { method: "DELETE" });
  carregar();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const dados = Object.fromEntries(new FormData(form));
  const resp = await fetch("/api/transacoes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(dados),
  });

  if (!resp.ok) {
    const { erros } = await resp.json();
    erroEl.textContent = erros.join(" ");
    erroEl.hidden = false;
    return;
  }

  erroEl.hidden = true;
  form.reset();
  form.data.value = hojeISO();
  carregar();
});

filtroMes.addEventListener("change", carregar);
document.getElementById("limpar-filtro").addEventListener("click", () => {
  filtroMes.value = "";
  carregar();
});

form.data.value = hojeISO();
filtroMes.value = hojeISO().slice(0, 7);
carregar();
