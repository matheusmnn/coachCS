const $ = (s) => document.querySelector(s);
const main = $("#main");
const demoSel = $("#demo");
const playerSel = $("#player");

const esc = (s) => String(s).replace(/[&<>"]/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const pct = (x) => (x == null ? "—" : (x * 100).toFixed(1) + "%");
const n1 = (x) => Number(x).toFixed(1);
const n2 = (x) => Number(x).toFixed(2);

const DEATH_COLORS = {
  rifle: "var(--paper)",
  pistol: "var(--muted)",
  sniper: "var(--acid)",
  granada: "var(--signal)",
  outro: "var(--faint)",
};

function statusMsg(big, sub, isErr) {
  main.innerHTML = `<div class="status"><div class="big ${isErr ? "err" : ""}">${esc(big)}</div><div class="k">${esc(sub || "")}</div></div>`;
}

async function j(url) {
  const r = await fetch(url);
  const data = await r.json();
  if (!r.ok || data.error) throw new Error(data.error || "falha");
  return data;
}

async function init() {
  try {
    const { demos } = await j("/api/demos");
    if (!demos.length) {
      statusMsg("Nenhuma demo encontrada", "coloque um .dem em demos/ ou tests/fixtures/");
      return;
    }
    demoSel.innerHTML = demos.map((d) => `<option value="${esc(d.path)}">${esc(d.name)}</option>`).join("");
    await loadPlayers();
  } catch (e) {
    statusMsg("Erro ao listar demos", e.message, true);
  }
}

async function loadPlayers() {
  playerSel.disabled = true;
  playerSel.innerHTML = `<option>carregando…</option>`;
  statusMsg("Lendo a demo…", "isso parseia o arquivo — leva alguns segundos");
  try {
    const { players } = await j("/api/players?demo=" + encodeURIComponent(demoSel.value));
    playerSel.innerHTML = players.map((p) => `<option value="${esc(p.steamid)}">${esc(p.name)}</option>`).join("");
    playerSel.disabled = false;
    await loadReport();
  } catch (e) {
    statusMsg("Erro ao ler a demo", e.message, true);
  }
}

async function loadReport() {
  statusMsg("Calculando métricas…", "crossfire, utility, economia, rating");
  try {
    const rep = await j(`/api/report?demo=${encodeURIComponent(demoSel.value)}&player=${encodeURIComponent(playerSel.value)}`);
    render(rep);
  } catch (e) {
    statusMsg("Erro ao calcular", e.message, true);
  }
}

function cell(label, value, sub, cls) {
  return `<div class="cell"><span class="k">${label}</span><div class="v ${cls || ""}">${value}</div>${sub ? `<div class="s">${sub}</div>` : ""}</div>`;
}

function render(rep) {
  const a = rep.accuracy, r = rep.rates, k = rep.kast, d = rep.deaths, u = rep.utility;
  const total = Math.max(d.total, 1);
  const mk = Object.entries(r.multikills).filter(([, v]) => v > 0)
    .map(([kk, v]) => `${kk}K×${v}`).join("  ") || "nenhum";

  const bar = Object.entries(d.by_bucket).filter(([, v]) => v > 0)
    .map(([b, v]) => `<span style="width:${(v / total) * 100}%;background:${DEATH_COLORS[b] || "var(--faint)"}"></span>`).join("");
  const legend = Object.entries(d.by_bucket)
    .map(([b, v]) => `<span class="li"><span class="sw" style="background:${DEATH_COLORS[b] || "var(--faint)"}"></span><span class="n">${v}</span><span class="t">${b}</span></span>`).join("");

  const gren = d.grenade_round_numbers.length
    ? `<div class="gren"><b>Morreu de granada</b> nos rounds <span class="rounds">${d.grenade_round_numbers.join(", ")}</span></div>`
    : "";

  main.innerHTML = `
    <section class="hero">
      <div class="rating-box">
        <div class="rating-num">${n2(rep.rating)}</div>
        <div class="rating-cap k">${esc(rep.rating_label)}</div>
      </div>
      <div class="who">
        <div class="name">${esc(rep.player.name)}</div>
        <div class="meta">
          <span>mapa <b>${esc(rep.map_name)}</b></span>
          <span>rounds <b>${r.rounds}</b></span>
          <span>K-D <b>${a.kills}-${a.deaths}</b></span>
        </div>
      </div>
    </section>

    <section class="sec">
      <div class="sec-h"><span class="idx">01</span><h2>Telemetria de fragging</h2></div>
      <div class="grid">
        ${cell("K / D", n2(a.kd), `${a.kills} kills · ${a.deaths} mortes`, a.kd >= 1 ? "good" : "bad")}
        ${cell("ADR", n1(r.adr), "dano por round")}
        ${cell("KAST", pct(k.kast_pct), `${k.assists} assists`)}
        ${cell("Headshot", pct(a.hs_pct), `${a.headshots} de ${a.kills}`)}
        ${cell("KPR", n2(r.kpr), "kills por round")}
        ${cell("DPR", n2(r.dpr), "mortes por round")}
        ${cell("Sobrevivência", pct(r.survival_pct), "rounds vivo")}
        ${cell("Multi-kills", mk === "nenhum" ? "—" : mk.split("  ")[0], mk)}
      </div>
    </section>

    <section class="sec">
      <div class="sec-h"><span class="idx">02</span><h2>Como você morre</h2></div>
      <div class="bar">${bar}</div>
      <div class="legend">${legend}</div>
      ${gren}
    </section>

    <section class="sec">
      <div class="sec-h"><span class="idx">03</span><h2>Utility</h2></div>
      <div class="util">
        ${cell("HE", u.thrown.he)}
        ${cell("Flash", u.thrown.flash)}
        ${cell("Smoke", u.thrown.smoke)}
        ${cell("Molotov", u.thrown.molotov)}
      </div>
      <div class="util-foot">
        <span>total <b>${u.thrown_total}</b></span>
        <span>por round <b>${n2(u.per_round)}</b></span>
        <span>dano de HE <b>${u.he_damage}</b></span>
      </div>
    </section>
  `;
}

demoSel.addEventListener("change", loadPlayers);
playerSel.addEventListener("change", loadReport);
init();
