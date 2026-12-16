"""Página única, sem CDN: escuro azul-cinza denso, cartões escuros,
acento azul, a tabela como herói. Interação: montar a consulta por
pílulas e ver as linhas filtradas + o SQL gerado."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 114 · Banco de Dados Essencial</title>
<style>
  * { box-sizing: border-box; margin: 0; }
  body { font-family: "Segoe UI", system-ui, sans-serif; color: #e2e8f0; min-height: 100vh;
    background: radial-gradient(900px 480px at 90% -10%, #12325e 0%, transparent 60%),
                linear-gradient(165deg, #0b1220, #0a0f1c 75%); padding: 26px 18px 44px; }
  .wrap { max-width: 1120px; margin: 0 auto; }
  header { display: flex; flex-wrap: wrap; gap: 14px; align-items: flex-end; justify-content: space-between; }
  h1 { font-size: clamp(27px, 4vw, 40px); letter-spacing: -.5px; }
  h1 .n { color: #38bdf8; }
  .sub { color: #94a3b8; margin-top: 6px; max-width: 600px; line-height: 1.5; }
  nav { display: flex; gap: 8px; }
  nav button { background: rgba(148,163,184,.1); color: #cbd5e1; border: 1px solid rgba(56,189,248,.3);
    padding: 9px 18px; border-radius: 999px; cursor: pointer; font-size: 14px; }
  nav button.ativo { background: #38bdf8; color: #082f49; font-weight: 700; }
  .cartao { background: rgba(15,23,42,.82); border: 1px solid rgba(148,163,184,.18);
    border-radius: 22px; padding: 20px; margin-top: 18px; box-shadow: 0 18px 40px rgba(0,0,0,.4); }
  .rotulo { color: #7dd3fc; font-size: 12px; font-weight: 800; letter-spacing: 1.6px;
    text-transform: uppercase; margin: 14px 0 8px; }
  .rotulo:first-child { margin-top: 0; }
  .pilulas { display: flex; flex-wrap: wrap; gap: 8px; }
  .pilulas button { background: rgba(56,189,248,.08); color: #bae6fd; border: 1px solid rgba(56,189,248,.35);
    padding: 8px 16px; border-radius: 999px; cursor: pointer; font-size: 14px; }
  .pilulas button.ativo { background: #38bdf8; color: #082f49; font-weight: 700; }
  .resumo { display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap; }
  .numero { font-size: 64px; font-weight: 800; line-height: 1; color: #f8fafc; }
  .numero small { font-size: 20px; color: #7dd3fc; }
  .resumo p { color: #94a3b8; }
  table { width: 100%; border-collapse: collapse; margin-top: 14px; font-size: 15px; }
  th { text-align: left; color: #7dd3fc; font-size: 12px; letter-spacing: 1.2px;
    text-transform: uppercase; padding: 10px 12px; border-bottom: 2px solid rgba(56,189,248,.4); }
  td { padding: 10px 12px; border-bottom: 1px solid rgba(148,163,184,.14); }
  tr:hover td { background: rgba(56,189,248,.06); }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  .zero { color: #f87171; font-weight: 700; }
  pre { background: #050a14; border: 1px solid rgba(56,189,248,.3); border-radius: 16px;
    padding: 16px; overflow-x: auto; color: #bae6fd; font-size: 15px; line-height: 1.6; }
  pre .param { color: #94a3b8; }
  .passos { color: #cbd5e1; line-height: 1.7; padding-left: 22px; }
  .grade { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }
  .grade h3 { color: #7dd3fc; margin-bottom: 8px; }
  .grade p, .dicas li { color: #cbd5e1; line-height: 1.55; }
  .coluna { display: flex; justify-content: space-between; gap: 12px; padding: 8px 0;
    border-bottom: 1px solid rgba(148,163,184,.14); font-size: 14px; }
  .coluna code { color: #38bdf8; }
  .coluna span { color: #94a3b8; text-align: right; }
  .dicas { padding-left: 20px; display: grid; gap: 10px; margin-top: 6px; }
  .oculto { display: none; }
  footer { color: #64748b; font-size: 13px; margin-top: 26px; text-align: center; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1><span class="n">114</span> · Banco de Dados Essencial</h1>
      <p class="sub">Tabelas, consultas e modelagem para iniciantes. Monte a pergunta com as pílulas e veja as linhas que respondem — e o SQL que você acabou de escrever sem perceber.</p>
    </div>
    <nav>
      <button class="ativo" data-aba="consultar">Consultar</button>
      <button data-aba="tabelas">Tabelas &amp; modelagem</button>
    </nav>
  </header>

  <section id="aba-consultar">
    <div class="cartao">
      <div class="rotulo">Categoria (WHERE categoria = ?)</div>
      <div class="pilulas" id="pil-categoria"></div>
      <div class="rotulo">Preço máximo (WHERE preco &lt;= ?)</div>
      <div class="pilulas" id="pil-preco"></div>
      <div class="rotulo">Estoque e ordem</div>
      <div class="pilulas" id="pil-extra"></div>
    </div>
    <div class="cartao">
      <div class="resumo">
        <div class="numero"><span id="mostradas">—</span><small> linhas</small></div>
        <p id="resumo-texto"></p>
      </div>
      <table>
        <thead><tr><th>id</th><th>nome</th><th>categoria</th><th class="num">preço (R$)</th><th class="num">estoque</th></tr></thead>
        <tbody id="linhas"></tbody>
      </table>
    </div>
    <div class="cartao">
      <div class="rotulo">O SQL da sua pergunta (valores viram parâmetros ? — nunca colados no texto)</div>
      <pre id="sql"></pre>
      <div class="rotulo">Passo a passo</div>
      <ol class="passos" id="passos"></ol>
    </div>
  </section>

  <section id="aba-tabelas" class="oculto">
    <div class="grade" id="tabelas" style="margin-top:18px"></div>
    <div class="cartao">
      <div class="rotulo">Modelagem em 5 ideias</div>
      <ul class="dicas" id="dicas"></ul>
    </div>
  </section>

  <footer>ARA 114 roda só em 127.0.0.1:1140 · dados fictícios de uma papelaria · nada sai da sua máquina</footer>
</div>
<script>
const estado = { categoria: null, precoMax: null, soEstoque: false, ordenar: "preco-asc" };
const $ = (id) => document.getElementById(id);
function pilulas(id, opcoes, atual, aoClicar) {
  $(id).innerHTML = opcoes.map((o) =>
    '<button data-v="' + o.v + '" class="' + (String(atual) === String(o.v) ? "ativo" : "") + '">' + o.t + "</button>").join("");
  $(id).querySelectorAll("button").forEach((b) => b.onclick = () => aoClicar(b.dataset.v));
}
async function consultar() {
  const filtros = [];
  if (estado.categoria) filtros.push({ coluna: "categoria", operador: "=", valor: estado.categoria });
  if (estado.precoMax) filtros.push({ coluna: "preco", operador: "<=", valor: Number(estado.precoMax) });
  if (estado.soEstoque) filtros.push({ coluna: "estoque", operador: ">", valor: 0 });
  const [coluna, direcao] = estado.ordenar.split("-");
  const resp = await fetch("/api/consultar", { method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ tabela: "produtos", filtros, ordenar: { coluna, direcao } }) });
  const r = await resp.json();
  $("mostradas").textContent = r.mostradas;
  $("resumo-texto").textContent = "de " + r.total_tabela + " linhas da tabela produtos";
  $("linhas").innerHTML = r.linhas.map((l) =>
    "<tr><td>" + l.id + "</td><td>" + l.nome + "</td><td>" + l.categoria +
    '</td><td class="num">' + l.preco.toFixed(2).replace(".", ",") +
    '</td><td class="num' + (l.estoque === 0 ? " zero" : "") + '">' + l.estoque + "</td></tr>").join("")
    || '<tr><td colspan="5">Nenhuma linha responde a essa pergunta. Afrouxe um filtro.</td></tr>';
  $("sql").innerHTML = r.sql + '\n<span class="param">parâmetros: ' + JSON.stringify(r.parametros) + "</span>";
  $("passos").innerHTML = r.passos.map((p) => "<li>" + p + "</li>").join("");
}
function desenharPilulas() {
  pilulas("pil-categoria",
    [{ v: "", t: "todas" }, { v: "papelaria", t: "papelaria" }, { v: "escritório", t: "escritório" }, { v: "arte", t: "arte" }],
    estado.categoria || "", (v) => { estado.categoria = v || null; desenharPilulas(); consultar(); });
  pilulas("pil-preco",
    [{ v: "", t: "qualquer preço" }, { v: "10", t: "até R$ 10" }, { v: "25", t: "até R$ 25" }, { v: "40", t: "até R$ 40" }],
    estado.precoMax || "", (v) => { estado.precoMax = v || null; desenharPilulas(); consultar(); });
  pilulas("pil-extra",
    [{ v: "estoque", t: estado.soEstoque ? "✓ só em estoque" : "só em estoque" },
     { v: "preco-asc", t: "preço ↑" }, { v: "preco-desc", t: "preço ↓" }, { v: "nome-asc", t: "nome A–Z" }],
    estado.ordenar, (v) => {
      if (v === "estoque") estado.soEstoque = !estado.soEstoque; else estado.ordenar = v;
      desenharPilulas(); consultar();
    });
}
document.querySelectorAll("nav button").forEach((b) => b.onclick = () => {
  document.querySelectorAll("nav button").forEach((x) => x.classList.remove("ativo"));
  b.classList.add("ativo");
  ["consultar", "tabelas"].forEach((a) => $("aba-" + a).classList.toggle("oculto", a !== b.dataset.aba));
});
fetch("/api/demo").then((r) => r.json()).then((d) => {
  $("tabelas").innerHTML = d.tabelas.map((t) =>
    '<div class="cartao" style="margin-top:0"><h3>tabela ' + t.nome + " · " + t.total_linhas + " linhas</h3><p>" +
    t.descricao + "</p>" + t.colunas.map((c) =>
      '<div class="coluna"><code>' + c.nome + " " + c.tipo + "</code><span>" + c.papel + "</span></div>").join("") +
    "</div>").join("");
  $("dicas").innerHTML = d.dicas_modelagem.map((x) => "<li>" + x + "</li>").join("");
});
desenharPilulas();
consultar();
</script>
</body>
</html>
"""
