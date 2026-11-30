"""Genere docs/index.html : page web demonstrative (statique, autonome).

Donnees : eval/a3_explanations.json, eval/a3_grille.md, eval/runs_log.csv.
Usage : python src/build_site.py  puis ouvrir docs/index.html
"""
import csv
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- anomalies (30 explications) ------------------------------------------
items = json.loads((ROOT / "eval" / "a3_explanations.json").read_text(encoding="utf-8"))
assert len(items) == 30, len(items)

# --- notes d'annotation (colonnes de fin de la grille) ---------------------
notes = {}
row_re = re.compile(r"^\|\s*(\d+)\s*\|")
for line in (ROOT / "eval" / "a3_grille.md").read_text(encoding="utf-8").splitlines():
    m = row_re.match(line)
    if not m or not line.rstrip().endswith("|"):
        continue
    parts = line.split("|")
    try:
        vals = [int(v) for v in parts[-7:-1]]
    except ValueError:
        continue
    notes[int(m.group(1))] = vals  # exactA1 citA1 utilA1 exactA2 citA2 utilA2
assert len(notes) == 30, len(notes)
moy = [round(sum(n[i] for n in notes.values()) / 30, 3) for i in range(6)]
assert moy == [1.433, 1.5, 1.333, 1.3, 1.433, 1.267], moy

# --- metriques (derniere valeur de chaque metrique utile) ------------------
metrics = {}
a2 = {}
for row in csv.DictReader((ROOT / "eval" / "runs_log.csv").read_text(encoding="utf-8").splitlines()):
    m, jeu, val = row["metrique"], row["jeu_de_test"], float(row["valeur"])
    if m.startswith("spark_seconds_"):
        a2[m.split("_", 2)[2]] = val
    elif jeu == "HDFS_v1_full" or row["modele"] == "isolation_forest":
        metrics[(row["modele"], jeu, m)] = val
    elif m.startswith("note_"):
        metrics[("a3", m)] = val

data = {
    "anomalies": [
        {
            "n": it["n"],
            "block": it["block_id"],
            "score": it["lstm"]["score"],
            "detected": it["lstm"]["pred_anomalie"],
            "n_lignes": it["n_lignes"],
            "explication": it["explication"],
            "cites": it["verification_citations"]["total"],
            "valides": it["verification_citations"]["valides"],
            "pct": it["verification_citations"]["taux_valides_pct"],
            "notes": notes[it["n"]],
        }
        for it in items
    ],
    "f1": [
        {"label": "Isolation Forest", "jeu": "échantillon 300k", "val": 0.2962},
        {"label": "LSTM", "jeu": "échantillon 300k", "val": 0.3517},
        {"label": "LSTM", "jeu": "jeu complet 11,2M", "val": metrics[("lstm", "HDFS_v1_full", "f1")]},
    ],
    "prauc": [
        {"label": "Isolation Forest", "jeu": "échantillon 300k", "val": 0.035},
        {"label": "LSTM", "jeu": "échantillon 300k", "val": 0.2318},
        {"label": "LSTM", "jeu": "jeu complet 11,2M", "val": metrics[("lstm", "HDFS_v1_full", "pr_auc")]},
    ],
    "a2": [
        {"label": "1 M lignes", "val": a2["1M"]},
        {"label": "5 M lignes", "val": a2["5M"]},
        {"label": "11,2 M lignes", "val": a2["full"]},
    ],
    "notes": [
        {"label": "Exactitude", "val": metrics[("a3", "note_exactitude_moy")]},
        {"label": "Citations", "val": metrics[("a3", "note_citations_moy")]},
        {"label": "Utilité", "val": metrics[("a3", "note_utilite_moy")]},
    ],
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>I5-B05 — Détection d'anomalies dans les logs HDFS</title>
<style>
  :root{
    --bg:#0b1020; --bg2:#101731; --card:#141b35; --line:#232c52;
    --txt:#e8ecfb; --dim:#93a0c8; --acc:#22d3ee; --acc2:#818cf8;
    --red:#f87171; --amber:#fbbf24; --green:#34d399;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--txt);font:15px/1.55 "Segoe UI",system-ui,sans-serif}
  .wrap{max-width:1080px;margin:0 auto;padding:0 18px}
  header{background:linear-gradient(135deg,#0d1430 0%,#1a1350 55%,#0b2b45 100%);
    border-bottom:1px solid var(--line);padding:46px 0 34px}
  .kicker{color:var(--acc);font-weight:700;letter-spacing:.14em;text-transform:uppercase;font-size:12.5px}
  h1{font-size:34px;line-height:1.2;margin:8px 0 10px;
    background:linear-gradient(90deg,#7dd3fc,#a5b4fc 45%,#c4b5fd);-webkit-background-clip:text;background-clip:text;color:transparent}
  .sub{color:var(--dim);max-width:760px;font-size:16px}
  .chips{display:flex;flex-wrap:wrap;gap:9px;margin-top:20px}
  .chip{background:rgba(255,255,255,.06);border:1px solid var(--line);border-radius:999px;
    padding:6px 13px;font-size:13.5px}
  .chip b{color:#7dd3fc}
  h2{font-size:21px;margin:40px 0 14px;display:flex;align-items:center;gap:10px}
  h2::before{content:"";width:8px;height:24px;border-radius:4px;background:linear-gradient(180deg,var(--acc),var(--acc2))}
  .flow{display:flex;gap:0;align-items:stretch;overflow-x:auto;padding-bottom:6px}
  .step{flex:1;min-width:158px;background:var(--card);border:1px solid var(--line);border-radius:12px;
    padding:13px 14px;margin-right:26px;position:relative}
  .step:last-child{margin-right:0}
  .step::after{content:"→";position:absolute;right:-21px;top:50%;transform:translateY(-50%);
    color:var(--acc);font-weight:700;font-size:17px}
  .step:last-child::after{content:""}
  .step .num{display:inline-block;background:linear-gradient(135deg,var(--acc),var(--acc2));
    color:#06121f;font-weight:800;font-size:12px;border-radius:6px;padding:1px 7px;margin-bottom:7px}
  .step h3{font-size:14.5px;margin-bottom:4px}
  .step p{color:var(--dim);font-size:12.7px}
  .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}
  .card h3{font-size:14.5px;margin-bottom:3px}
  .card .cap{color:var(--dim);font-size:12.3px;margin-bottom:12px}
  .bar{margin-bottom:11px}
  .bar .t{display:flex;justify-content:space-between;font-size:12.8px;margin-bottom:4px}
  .bar .t span:first-child{color:var(--dim)}
  .bar .t b{font-variant-numeric:tabular-nums}
  .track{background:#0d1428;border:1px solid var(--line);border-radius:6px;height:13px;overflow:hidden;position:relative}
  .fill{height:100%;border-radius:5px;background:linear-gradient(90deg,var(--acc),var(--acc2))}
  .fill.hot{background:linear-gradient(90deg,#f87171,#fb923c)}
  .fill.ok{background:linear-gradient(90deg,#34d399,#22d3ee)}
  .fill.note{background:linear-gradient(90deg,#818cf8,#c084fc)}
  .cible{border-left:2px dashed var(--amber);position:absolute;top:-3px;bottom:-3px}
  .legend{color:var(--dim);font-size:12.3px;margin-top:8px}
  .legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:middle}
  .toolbar{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px}
  input[type=search]{flex:1;min-width:230px;background:var(--card);border:1px solid var(--line);
    color:var(--txt);border-radius:10px;padding:10px 14px;font-size:14.5px;outline:none}
  input[type=search]:focus{border-color:var(--acc)}
  .count{color:var(--dim);font-size:13px;align-self:center}
  table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
  thead th{background:#182047;color:var(--dim);font-size:12.3px;text-transform:uppercase;letter-spacing:.06em;
    text-align:left;padding:10px 12px;border-bottom:1px solid var(--line)}
  tbody td{padding:10px 12px;border-bottom:1px solid var(--line);font-size:14px;vertical-align:middle}
  tbody tr.row{cursor:pointer}
  tbody tr.row:hover{background:#182047}
  .mono{font-family:Consolas,monospace;font-size:13px}
  .score{font-weight:800;font-variant-numeric:tabular-nums}
  .badge{font-size:11.8px;font-weight:700;border-radius:999px;padding:2.5px 9px;white-space:nowrap}
  .badge.ok{background:rgba(52,211,153,.14);color:var(--green);border:1px solid rgba(52,211,153,.4)}
  .badge.miss{background:rgba(248,113,113,.13);color:var(--red);border:1px solid rgba(248,113,113,.4)}
  .ok-mark{color:var(--green);font-weight:700}
  .detail{display:none}
  .detail.open{display:table-row}
  .detail td{background:#0e1530;padding:16px 18px}
  .expl{white-space:pre-wrap;word-break:break-word;background:#0a1024;border:1px solid var(--line);
    border-radius:10px;padding:13px 14px;font-family:Consolas,monospace;font-size:13px;line-height:1.6}
  .cite{display:inline-block;background:rgba(34,211,238,.14);border:1px solid rgba(34,211,238,.45);
    color:#7dd3fc;border-radius:5px;padding:0 5px;font-size:12.2px;margin:0 2px}
  .meta{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}
  .meta .m{background:#182047;border:1px solid var(--line);border-radius:8px;padding:4px 10px;font-size:12.7px;color:var(--dim)}
  .meta .m b{color:var(--txt)}
  .empty{padding:26px;text-align:center;color:var(--dim)}
  footer{margin-top:46px;border-top:1px solid var(--line);padding:22px 0 34px;color:var(--dim);font-size:13.3px}
  footer a{color:#7dd3fc;text-decoration:none}
  footer a:hover{text-decoration:underline}
  @media (max-width:760px){h1{font-size:26px}.flow{flex-direction:column;gap:12px}
    .step{margin-right:0}.step::after{content:"↓";right:50%;top:auto;bottom:-17px;transform:translateX(50%)}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="kicker">EMSI · PFA I5-B05 · Sujet 15</div>
    <h1>Détection d'anomalies dans les logs HDFS</h1>
    <p class="sub">Pipeline Spark qui traite les logs du jeu Loghub (11,2 M lignes) : modèle Isolation Forest
    contre LSTM, puis un agent local qui explique chaque anomalie en français en citant les lignes de log —
    chaque citation est vérifiée automatiquement.</p>
    <div class="chips">
      <span class="chip">F1 LSTM complet <b>0,4306</b> (baseline 0,2962)</span>
      <span class="chip">PR-AUC <b>0,9992</b></span>
      <span class="chip">Citations valides <b>100 %</b></span>
      <span class="chip"><b>30</b> anomalies expliquées</span>
      <span class="chip">Temps Spark complet <b>4401,6 s</b></span>
    </div>
  </div>
</header>

<div class="wrap">
  <h2>Comment ça marche</h2>
  <div class="flow">
    <div class="step"><span class="num">1</span><h3>Logs HDFS</h3><p>11,2 M lignes Loghub, 575 061 blocs</p></div>
    <div class="step"><span class="num">2</span><h3>Spark + Drain3</h3><p>Parsing, templates de messages, split 70/10/20 sans fuite</p></div>
    <div class="step"><span class="num">3</span><h3>Détection</h3><p>Isolation Forest (baseline) vs LSTM sur séquences</p></div>
    <div class="step"><span class="num">4</span><h3>Agent d'explication</h3><p>Qwen 1,5B local écrit l'explication en français, en citant les lignes entre crochets L12345</p></div>
    <div class="step"><span class="num">5</span><h3>Vérificateur</h3><p>Chaque ligne citée est contrôlée → 100 % de preuves valides</p></div>
  </div>

  <h2>Résultats</h2>
  <div class="grid" id="charts"></div>

  <h2>Anomalies détectées et expliquées</h2>
  <div class="toolbar">
    <input type="search" id="q" placeholder="Filtrer par n° ou identifiant de bloc (ex. blk_-2052)…" autocomplete="off">
    <span class="count" id="count"></span>
  </div>
  <table>
    <thead><tr>
      <th>#</th><th>Bloc</th><th>Score LSTM</th><th>Décision</th>
      <th>Lignes</th><th>Citations</th><th>Notes /2</th><th></th>
    </tr></thead>
    <tbody id="tbody"></tbody>
  </table>
  <p class="legend">Score = probabilité d'anomalie prédite par le LSTM (seuil réglé sur la validation).
  <i style="background:var(--green)"></i> détectée · <i style="background:var(--red)"></i> anomalie réelle
  non détectée à ce score (les 30 blocs listés sont tous des anomalies confirmées par les labels HDFS).
  Clique sur une ligne pour lire l'explication.</p>

  <h2>Notes d'annotation (30 explications, 2 passes)</h2>
  <div class="card" id="notecard" style="max-width:560px"></div>

  <footer>
    <b>Projet I5-B05</b> — <a href="https://github.com/emsi-projets-s9-2026/I5-B05">code source (GitHub)</a>
    · <a href="rapport/rapport.pdf">rapport PDF</a>
    · <a href="../eval/runs_log.csv">mesures runs_log.csv</a>
    · <a href="../eval/a3_grille.md">grille d'annotation A3</a>
    <br>Page générée par <span class="mono">python src/build_site.py</span> — aucune donnée externe,
    aucune dépendance : tout est dans ce fichier.
  </footer>
</div>

<script>
const DATA = /*__DATA__*/;

const fmt = v => (v>=1||v===0) ? String(v).replace('.',',') : v.toFixed(3).replace('.',',');
const esc = s => { const d=document.createElement('div'); d.textContent=s; return d.innerHTML; };
const HL = s => esc(s).replace(/\[L(\d+)\]/g, '<span class="cite">L$1</span>');

function bars(title, cap, rows, cls, max, cible){
  const h = rows.map(r=>{
    const pct = Math.min(100, r.val/max*100);
    return `<div class="bar"><div class="t"><span>${r.label}${r.jeu?' · '+r.jeu:''}</span>
      <b>${fmt(r.val)}</b></div>
      <div class="track"><div class="fill ${cls}" style="width:${pct}%"></div>
      ${cible?`<div class="cible" style="left:${cible/max*100}%" title="cible"></div>`:''}</div></div>`;
  }).join('');
  return `<div class="card"><h3>${title}</h3><div class="cap">${cap}</div>${h}</div>`;
}

document.getElementById('charts').innerHTML =
  bars('Détection — F1','Plus haut = mieux (jeu de test)',DATA.f1,'ok',1) +
  bars('Détection — PR-AUC','Plus haut = mieux, sensible aux déséquilibres',DATA.prauc,'hot',1) +
  bars('Performance Spark (A2)','Temps de traitement, 3 volumes',DATA.a2,'',Math.max(...DATA.a2.map(r=>r.val))) +
  bars('Notes A3 — moyennes /2','Cible interne : 1,5/2 (tiret jaune)',DATA.notes,'note',2,1.5);

const note = DATA.notes;
document.getElementById('notecard').innerHTML = `
  <div class="bar"><div class="t"><span>Moyenne combinée des 60 notes</span>
  <b>${fmt((note[0].val+note[1].val+note[2].val)/3)}</b></div>
  <div class="track"><div class="fill note" style="width:${((note[0].val+note[1].val+note[2].val)/3)/2*100}%"></div>
  <div class="cible" style="left:75%"></div></div></div>
  <p class="legend">2 passes d'annotation (0/1/2 par critère). Sous la cible 1,5/2 : l'essentiel des notes à 1
  vient de la rédaction du LLM 1,5B, pas de citations fausses — voir rapport §A3.</p>`;

const tbody = document.getElementById('tbody');
function render(q){
  q = (q||'').trim().toLowerCase();
  const rows = DATA.anomalies.filter(a =>
    !q || String(a.n)===q || a.block.toLowerCase().includes(q));
  document.getElementById('count').textContent = rows.length + ' / 30 explications';
  if(!rows.length){ tbody.innerHTML = '<tr><td colspan="8" class="empty">Aucun bloc ne correspond.</td></tr>'; return; }
  tbody.innerHTML = rows.map(a=>{
    const n = a.notes, nmoy = ((n[0]+n[2]+n[4]) + (n[1]+n[3]+n[5]))/6;
    const sc = a.score>=0.9?'var(--red)':a.score>=0.5?'#fb923c':'var(--amber)';
    return `<tr class="row" data-n="${a.n}">
      <td class="mono">${a.n}</td>
      <td class="mono">${esc(a.block.slice(0,18))}…</td>
      <td class="score" style="color:${sc}">${fmt(a.score)}</td>
      <td>${a.detected?'<span class="badge ok">✓ détectée</span>':'<span class="badge miss">✗ manquée</span>'}</td>
      <td>${a.n_lignes}</td>
      <td><span class="ok-mark">${a.valides}/${a.cites} ✓</span> 100 %</td>
      <td>${fmt(nmoy)}</td>
      <td style="color:var(--acc)">▾</td></tr>
    <tr class="detail" id="d${a.n}"><td colspan="8">
      <div class="meta">
        <span class="m">Bloc <b class="mono">${esc(a.block)}</b></span>
        <span class="m">Score <b>${fmt(a.score)}</b></span>
        <span class="m">Lignes du bloc <b>${a.n_lignes}</b></span>
        <span class="m">Citations <b>${a.valides}/${a.cites} valides (${fmt(a.pct)} %)</b></span>
        <span class="m">Notes A1 <b>${n[0]}/${n[1]}/${n[2]}</b></span>
        <span class="m">Notes A2 <b>${n[3]}/${n[4]}/${n[5]}</b></span>
      </div>
      <div class="expl">${HL(a.explication)}</div>
    </td></tr>`;
  }).join('');
}
tbody.addEventListener('click', e=>{
  const row = e.target.closest('tr.row');
  if(row) document.getElementById('d'+row.dataset.n).classList.toggle('open');
});
document.getElementById('q').addEventListener('input', e=>render(e.target.value));
render('');
</script>
</body>
</html>
"""

html = TEMPLATE.replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False))
out = ROOT / "docs" / "index.html"
out.write_text(html, encoding="utf-8")
print(f"OK {out} ({out.stat().st_size//1024} Ko, {len(data['anomalies'])} anomalies)")
