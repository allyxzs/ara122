"""Página do ARA 122: preto profundo, vidro, neon roxo, dado gigante
como herói e números grandes de chance. Interação: simular muitos
lançamentos (moeda/dado) com semente fixa e ver a frequência
convergir — o mesmo LCG do núcleo, em JS local."""

from . import core

_PONTOS_DADO = {
    1: [(50, 50)],
    2: [(28, 28), (72, 72)],
    3: [(26, 26), (50, 50), (74, 74)],
    4: [(28, 28), (72, 28), (28, 72), (72, 72)],
    5: [(26, 26), (74, 26), (50, 50), (26, 74), (74, 74)],
    6: [(28, 24), (72, 24), (28, 50), (72, 50), (28, 76), (72, 76)],
}


def _dado_svg(face=6):
    pontos = "".join(
        f'<circle cx="{x}" cy="{y}" r="9" fill="#f3eaff"/>' for x, y in _PONTOS_DADO[face]
    )
    return (
        '<svg id="dado" viewBox="0 0 100 100" width="190" height="190" role="img" '
        'aria-label="Dado">'
        '<defs><linearGradient id="dg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#7c3aed"/><stop offset="1" stop-color="#d946ef"/>'
        "</linearGradient></defs>"
        '<rect x="3" y="3" width="94" height="94" rx="20" fill="url(#dg)"/>'
        f'<g id="pontos">{pontos}</g></svg>'
    )


def pagina_html(demo=None):
    demo = demo or core.demo()
    exemplos = "".join(
        f'<div class="exemplo"><div class="chance">{e["traducao"]["porcentagem"]}</div>'
        f'<div><b>{e["nome"]}</b><br><small>1 em {core._um_em_texto(e["traducao"]["um_em"])} · {e["nota"]}</small></div></div>'
        for e in demo["exemplos_reais"]
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 122 · Probabilidade Intuitiva</title>
<style>
  :root{{--fundo:#06030d;--vidro:rgba(167,139,250,.08);--borda:rgba(167,139,250,.28);
    --texto:#f3eaff;--suave:#b9a3e3;--roxo:#a78bfa;--rosa:#ff6ee7;--lima:#7cfc9a}}
  *{{box-sizing:border-box}} body{{margin:0;font-family:"Segoe UI",system-ui,sans-serif;color:var(--texto);
    background:radial-gradient(900px 520px at 80% -10%,#2e1065 0,transparent 60%),
               radial-gradient(700px 460px at -10% 110%,#1b0f33 0,transparent 55%),var(--fundo);min-height:100vh}}
  .wrap{{max-width:1180px;margin:0 auto;padding:28px 22px 48px}}
  header{{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}}
  .marca{{display:flex;gap:14px;align-items:center}}
  .logo{{width:54px;height:54px;border-radius:16px;display:grid;place-items:center;font-weight:800;font-size:20px;
    background:linear-gradient(135deg,#7c3aed,#d946ef);color:#fff;box-shadow:0 0 30px rgba(217,70,239,.5)}}
  h1{{margin:0;font-size:30px}} h1 span{{color:var(--rosa)}}
  .sub{{color:var(--suave);margin-top:3px}}
  nav{{display:flex;gap:8px}} nav a{{color:var(--suave);text-decoration:none;padding:8px 16px;border-radius:999px;
    border:1px solid var(--borda);background:var(--vidro);font-size:14px}}
  nav a.ativo{{color:#160a2e;background:linear-gradient(90deg,#a78bfa,#ff6ee7);font-weight:700;border-color:transparent}}
  .grade{{display:grid;grid-template-columns:1.15fr 1fr;gap:18px;margin-top:22px}}
  @media(max-width:900px){{.grade{{grid-template-columns:1fr}}}}
  .cartao{{background:var(--vidro);border:1px solid var(--borda);border-radius:24px;padding:24px;
    backdrop-filter:blur(14px);box-shadow:0 18px 44px rgba(0,0,0,.5)}}
  .heroi{{display:flex;gap:26px;align-items:center;flex-wrap:wrap}}
  #dado{{filter:drop-shadow(0 0 34px rgba(217,70,239,.55));transition:transform .18s ease}}
  .chance-grande{{font-size:84px;font-weight:800;line-height:1;
    background:linear-gradient(90deg,#a78bfa,#ff6ee7);-webkit-background-clip:text;background-clip:text;color:transparent}}
  .rotulo{{color:var(--suave);text-transform:uppercase;letter-spacing:1.4px;font-size:12px}}
  .controles{{margin-top:20px;display:grid;gap:14px}}
  .pilulas{{display:flex;gap:8px;flex-wrap:wrap}}
  .pilula{{border:1px solid var(--borda);background:transparent;color:var(--suave);border-radius:999px;
    padding:9px 18px;cursor:pointer;font-size:15px}}
  .pilula.ativa{{background:linear-gradient(90deg,#7c3aed,#d946ef);color:#fff;font-weight:700;border-color:transparent}}
  input[type=range]{{width:100%;accent-color:#d946ef;height:28px}}
  .linha-slider{{display:flex;justify-content:space-between;color:var(--suave);font-size:14px}}
  .linha-slider b{{color:var(--texto);font-size:18px}}
  button.acao{{border:none;cursor:pointer;border-radius:999px;padding:14px 28px;font-weight:800;font-size:16px;
    background:linear-gradient(90deg,#a78bfa,#ff6ee7);color:#160a2e}}
  .curva{{margin-top:18px;background:rgba(0,0,0,.35);border:1px solid var(--borda);border-radius:18px;padding:14px}}
  .metricas{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:18px}}
  .metrica{{background:var(--vidro);border:1px solid var(--borda);border-radius:18px;padding:16px}}
  .metrica small{{color:var(--suave);text-transform:uppercase;letter-spacing:1px;font-size:11px}}
  .metrica b{{display:block;font-size:30px;margin-top:4px}}
  .exemplo{{display:flex;gap:18px;align-items:center;padding:14px 4px;border-bottom:1px solid rgba(167,139,250,.16)}}
  .exemplo:last-child{{border-bottom:none}}
  .exemplo .chance{{font-size:30px;font-weight:800;min-width:128px;color:var(--roxo)}}
  .exemplo small{{color:var(--suave)}}
  .armadilha{{border-left:4px solid var(--rosa);background:rgba(255,110,231,.08);
    padding:14px 18px;border-radius:0 16px 16px 0;margin-top:18px;line-height:1.55}}
  footer{{color:var(--suave);margin-top:26px;font-size:13px;text-align:center}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="marca"><div class="logo">122</div>
      <div><h1>Probabilidade <span>Intuitiva</span></h1>
      <div class="sub">Chance e risco explicados com exemplos reais — sem fórmula decorada</div></div>
    </div>
    <nav><a class="ativo" href="#">Simulador</a><a href="/api/demo">API demo</a><a href="/api/health">Saúde</a></nav>
  </header>

  <div class="grade">
    <section class="cartao">
      <div class="heroi">
        {_dado_svg(6)}
        <div>
          <div class="rotulo" id="rotulo-chance">Frequência de caras</div>
          <div class="chance-grande" id="frequencia">50,0%</div>
          <div style="color:var(--suave)" id="detalhe">teórico: 50% · a moeda não tem memória</div>
        </div>
      </div>
      <div class="controles">
        <div class="pilulas">
          <button class="pilula ativa" id="modo-moeda">🪙 Moeda</button>
          <button class="pilula" id="modo-dado">🎲 Dado (face 6)</button>
        </div>
        <div>
          <div class="linha-slider"><span>Lançamentos</span><b id="n-rotulo">10.000</b></div>
          <input type="range" id="n" min="10" max="100000" step="10" value="10000">
        </div>
        <button class="acao" id="simular">Simular com semente {core.SEMENTE_PADRAO} (determinístico)</button>
      </div>
      <div class="curva"><svg id="curva" viewBox="0 0 640 190" width="100%" role="img"
        aria-label="Curva de convergência da frequência"></svg></div>
      <div class="metricas">
        <div class="metrica"><small>Sucessos</small><b id="sucessos">–</b></div>
        <div class="metrica"><small>Esperado</small><b id="esperado">–</b></div>
        <div class="metrica"><small>Desvio</small><b id="desvio">–</b></div>
      </div>
    </section>

    <section class="cartao">
      <h2 style="margin-top:0">Risco traduzido</h2>
      {exemplos}
      <div class="armadilha">⚠ {demo["armadilha"]}</div>
    </section>
  </div>

  <footer>ARA 122 · roda só em 127.0.0.1:{core.PORTA_PADRAO} · simulação com semente fixa, reproduzível ·
  nenhum dado sai desta máquina</footer>
</div>
<script>
const SEMENTE = {core.SEMENTE_PADRAO};
let modo = "moeda";
const fmtPct = f => (f * 100).toLocaleString("pt-BR", {{minimumFractionDigits: 1, maximumFractionDigits: 2}}) + "%";
const fmtNum = n => n.toLocaleString("pt-BR");
function gerador(semente) {{
  let estado = semente % 4294967296 || 1;
  return () => {{ estado = (1664525 * estado + 1013904223) % 4294967296; return estado / 4294967296; }};
}}
const PONTOS = {{1:[[50,50]],2:[[28,28],[72,72]],3:[[26,26],[50,50],[74,74]],
  4:[[28,28],[72,28],[28,72],[72,72]],5:[[26,26],[74,26],[50,50],[26,74],[74,74]],
  6:[[28,24],[72,24],[28,50],[72,50],[28,76],[72,76]]}};
function mostrarFace(face) {{
  document.getElementById("pontos").innerHTML =
    PONTOS[face].map(p => '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="9" fill="#f3eaff"/>').join("");
  const dado = document.getElementById("dado");
  dado.style.transform = "rotate(" + (Math.random() * 24 - 12) + "deg) scale(1.05)";
  setTimeout(() => dado.style.transform = "", 200);
}}
function simular() {{
  const n = Number(document.getElementById("n").value);
  document.getElementById("n-rotulo").textContent = fmtNum(n);
  const rand = gerador(SEMENTE);
  const teorica = modo === "moeda" ? 0.5 : 1 / 6;
  let sucessos = 0, ultimaFace = 6;
  const marcos = [];
  for (let i = 1; i <= n; i++) {{
    if (modo === "moeda") {{ if (rand() < 0.5) sucessos++; }}
    else {{ ultimaFace = Math.floor(rand() * 6) + 1; if (ultimaFace === 6) sucessos++; }}
    if (i === n || (i >= 10 && Math.log10(i) % 0.25 < 1 / i)) marcos.push([i, sucessos / i]);
  }}
  if (marcos[marcos.length - 1][0] !== n) marcos.push([n, sucessos / n]);
  const freq = sucessos / n;
  document.getElementById("frequencia").textContent = fmtPct(freq);
  document.getElementById("rotulo-chance").textContent =
    modo === "moeda" ? "Frequência de caras" : "Frequência da face 6";
  document.getElementById("detalhe").textContent =
    "teórico: " + fmtPct(teorica) + " · semente " + SEMENTE + " · mesmo resultado sempre";
  document.getElementById("sucessos").textContent = fmtNum(sucessos);
  document.getElementById("esperado").textContent = fmtNum(Math.round(n * teorica));
  document.getElementById("desvio").textContent = fmtPct(Math.abs(freq - teorica));
  mostrarFace(modo === "dado" ? ultimaFace : 6);
  // curva de convergência (x em log)
  const L = 640, A = 190, esq = 46, dir = 14, topo = 14, base = 30;
  const margem = Math.max(0.06, Math.max(...marcos.map(p => Math.abs(p[1] - teorica))) * 1.15);
  const ymin = teorica - margem, ymax = teorica + margem;
  const xDe = v => esq + (Math.log10(Math.max(10, v)) - 1) / 4 * (L - esq - dir);
  const yDe = f => topo + (ymax - f) / (ymax - ymin) * (A - topo - base);
  let svg = '<line x1="' + esq + '" y1="' + yDe(teorica) + '" x2="' + (L - dir) + '" y2="' + yDe(teorica) +
    '" stroke="#7cfc9a" stroke-width="2" stroke-dasharray="7 5"/>' +
    '<text x="4" y="' + (yDe(teorica) + 4) + '" fill="#7cfc9a" font-size="12">' + fmtPct(teorica) + '</text>';
  svg += '<path d="' + marcos.map((p, i) => (i ? "L" : "M") + xDe(p[0]).toFixed(1) + "," + yDe(p[1]).toFixed(1)).join(" ") +
    '" fill="none" stroke="#ff6ee7" stroke-width="3" stroke-linejoin="round"/>';
  const ultimo = marcos[marcos.length - 1];
  svg += '<circle cx="' + xDe(ultimo[0]) + '" cy="' + yDe(ultimo[1]) + '" r="5" fill="#ff6ee7"/>' +
    '<text x="' + (L - dir) + '" y="' + (A - 8) + '" text-anchor="end" fill="#b9a3e3" font-size="12">' +
    'lançamentos (log) → ' + fmtNum(n) + '</text>';
  document.getElementById("curva").innerHTML = svg;
}}
document.getElementById("modo-moeda").onclick = e => {{
  modo = "moeda";
  e.target.classList.add("ativa"); document.getElementById("modo-dado").classList.remove("ativa");
  simular();
}};
document.getElementById("modo-dado").onclick = e => {{
  modo = "dado";
  e.target.classList.add("ativa"); document.getElementById("modo-moeda").classList.remove("ativa");
  simular();
}};
document.getElementById("n").addEventListener("input", simular);
document.getElementById("simular").onclick = simular;
simular();
</script>
</body>
</html>
"""
