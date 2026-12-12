# -*- coding: utf-8 -*-
"""把 emw_ip_latest.txt (姓名--班级--ip) 生成为单文件可查询网页 index.html"""
import json, os, html

SRC = r"C:\Users\mll12\Documents\deepseek-harness\default-workspace\runs\emw_ip_latest.txt"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")

rows = []
with open(SRC, "r", encoding="utf-8") as f:
    for ln in f:
        ln = ln.strip()
        if not ln:
            continue
        parts = ln.split("--", 2)
        if len(parts) != 3:
            continue
        name, cls, ip = [p.strip() for p in parts]
        rows.append({"n": name, "c": cls, "i": ip})

classes = sorted({r["c"] for r in rows})
data_js = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
class_opts = "".join(f'<option value="{html.escape(c)}">{html.escape(c)}</option>' for c in classes)

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EMW 学生 IP 查询表 · 2026</title>
<style>
:root{--bg:#0f172a;--panel:#16213b;--panel2:#1e2c50;--txt:#e8eefc;--sub:#9fb0d0;--acc:#5eead4;--acc2:#818cf8;--line:#2b3a63;--danger:#f87171}
*{box-sizing:border-box}
body{margin:0;background:linear-gradient(160deg,#0b1224,#0f172a 40%,#111a33);color:var(--txt);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;min-height:100vh}
.wrap{max-width:960px;margin:0 auto;padding:28px 16px 60px}
h1{font-size:24px;margin:0 0 4px;letter-spacing:.5px}
h1 .em{color:var(--acc)}
.sub{color:var(--sub);font-size:13px;margin-bottom:22px}
.controls{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}
input,select{background:var(--panel2);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:11px 14px;font-size:15px;outline:none}
input{flex:1;min-width:220px}
input:focus,select:focus{border-color:var(--acc)}
.stats{display:flex;gap:18px;color:var(--sub);font-size:13px;margin:6px 0 14px}
.stats b{color:var(--acc)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden}
table{width:100%;border-collapse:collapse}
th,td{padding:11px 14px;text-align:left;border-bottom:1px solid var(--line)}
th{background:var(--panel2);color:var(--sub);font-weight:600;cursor:pointer;user-select:none;white-space:nowrap}
th:hover{color:var(--acc)}
tr:last-child td{border-bottom:none}
tr:hover td{background:#1a2747}
td.ip{font-family:ui-monospace,Menlo,Consolas,monospace;color:var(--acc)}
td.cls{color:var(--acc2);font-size:13px}
.empty{text-align:center;color:var(--sub);padding:40px}
.bar{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-top:14px}
button{background:var(--panel2);color:var(--txt);border:1px solid var(--line);border-radius:8px;padding:8px 14px;cursor:pointer;font-size:13px}
button:hover{border-color:var(--acc);color:var(--acc)}
.copy{background:none;border:none;color:var(--sub);cursor:pointer;padding:2px 6px;font-size:12px}
.copy:hover{color:var(--acc)}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:var(--acc);color:#06201c;padding:10px 20px;border-radius:20px;font-weight:600;opacity:0;pointer-events:none;transition:.25s}
.toast.show{opacity:1}
@media(max-width:600px){th,td{padding:9px 8px;font-size:13px}h1{font-size:20px}}
</style>
</head>
<body>
<div class="wrap">
  <h1><span class="em">EMW</span> 学生 IP 查询表 <span style="font-size:14px;color:var(--sub)">· 2026</span></h1>
  <div class="sub">每人仅保留 2026 年最新一条记录 · 支持按姓名 / 班级 / IP 实时查询</div>
  <div class="controls">
    <input id="q" type="text" placeholder="输入姓名、班级或 IP 搜索…" autocomplete="off">
    <select id="cls"><option value="">全部班级</option>__CLASS_OPTS__</select>
  </div>
  <div class="stats"><span>共 <b id="total">0</b> 人</span><span>当前显示 <b id="shown">0</b> 条</span><span id="hint"></span></div>
  <div class="card">
    <table>
      <thead><tr>
        <th data-k="n">姓名 <span class="ar">↕</span></th>
        <th data-k="c">班级 <span class="ar">↕</span></th>
        <th data-k="i">IP <span class="ar">↕</span></th>
      </tr></thead>
      <tbody id="tb"></tbody>
    </table>
    <div class="empty" id="empty" style="display:none">没有匹配的记录</div>
  </div>
  <div class="bar">
    <span style="color:var(--sub);font-size:12px">点击表头可排序 · 点 IP 可复制</span>
    <button id="copyall">复制当前结果（姓名--班级--IP）</button>
  </div>
</div>
<div class="toast" id="toast">已复制</div>
<script>
const DATA = __DATA__;
const q=document.getElementById('q'),cls=document.getElementById('cls'),tb=document.getElementById('tb');
const total=document.getElementById('total'),shown=document.getElementById('shown'),empty=document.getElementById('empty'),hint=document.getElementById('hint');
total.textContent=DATA.length;
let sortK='n',sortDir=1;
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function render(){
  const kw=q.value.trim().toLowerCase(),cv=cls.value;
  let list=DATA.filter(r=>(!cv||r.c===cv)&&(!kw||r.n.toLowerCase().includes(kw)||r.c.toLowerCase().includes(kw)||r.i.includes(kw)));
  list.sort((a,b)=>{const x=a[sortK].toLowerCase(),y=b[sortK].toLowerCase();return x<y?-sortDir:x>y?sortDir:0});
  shown.textContent=list.length;
  empty.style.display=list.length?'none':'block';
  hint.textContent=kw||cv?'（已筛选）':'';
  tb.innerHTML=list.map((r,idx)=>`<tr><td>${esc(r.n)}</td><td class="cls">${esc(r.c)}</td><td class="ip" title="点击复制" onclick="cp('${esc(r.i)}',this)">${esc(r.i)} <button class="copy">复制</button></td></tr>`).join('');
  window._cur=list;
}
function cp(t){navigator.clipboard.writeText(t).then(()=>toast())}
document.querySelectorAll('th').forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(sortK===k)sortDir=-sortDir;else{sortK=k;sortDir=1}render()});
q.oninput=render;cls.onchange=render;
document.getElementById('copyall').onclick=()=>{const t=(window._cur||[]).map(r=>`${r.n}--${r.c}--${r.i}`).join('\n');navigator.clipboard.writeText(t).then(()=>toast())};
let tt;function toast(){const e=document.getElementById('toast');e.classList.add('show');clearTimeout(tt);tt=setTimeout(()=>e.classList.remove('show'),1400)}
render();
</script>
</body>
</html>
'''

HTML = HTML.replace("__DATA__", data_js).replace("__CLASS_OPTS__", class_opts)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML)
print("WROTE", OUT, "rows=", len(rows), "classes=", len(classes), "bytes=", len(HTML.encode("utf-8")))
