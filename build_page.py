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

data_js = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EMW 学生 IP 查询表 · 2026</title>
<style>
:root{--bg:#0f172a;--panel:#16213b;--panel2:#1e2c50;--txt:#e8eefc;--sub:#9fb0d0;--acc:#5eead4;--acc2:#818cf8;--line:#2b3a63}
*{box-sizing:border-box}
body{margin:0;background:linear-gradient(160deg,#0b1224,#0f172a 40%,#111a33);color:var(--txt);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;min-height:100vh}
.wrap{max-width:960px;margin:0 auto;padding:28px 16px 60px}
h1{font-size:24px;margin:0 0 4px;letter-spacing:.5px}
h1 .em{color:var(--acc)}
.sub{color:var(--sub);font-size:13px;margin-bottom:22px}
.controls{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}
input{background:var(--panel2);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:12px 16px;font-size:16px;outline:none;width:100%}
input:focus{border-color:var(--acc)}
input::placeholder{color:#6d7fa5}
.stats{display:flex;gap:18px;color:var(--sub);font-size:13px;margin:6px 0 14px;flex-wrap:wrap}
.stats b{color:var(--acc)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:none}
.card.on{display:block}
table{width:100%;border-collapse:collapse}
th,td{padding:11px 14px;text-align:left;border-bottom:1px solid var(--line)}
th{background:var(--panel2);color:var(--sub);font-weight:600;cursor:pointer;user-select:none;white-space:nowrap}
th:hover{color:var(--acc)}
tr:last-child td{border-bottom:none}
tr:hover td{background:#1a2747}
td.ip{font-family:ui-monospace,Menlo,Consolas,monospace;color:var(--acc)}
td.cls{color:var(--acc2);font-size:13px}
.empty{text-align:center;color:var(--sub);padding:48px 16px;font-size:15px}
.empty .big{font-size:17px;color:var(--txt);margin-bottom:6px}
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
  <div class="sub">每人仅保留 2026 年最新一条记录 · 输入姓名查询（不区分大小写），如 Ryan</div>
  <div class="controls">
    <input id="q" type="text" placeholder="输入姓名，如 Ryan / ryan / RYAN…" autocomplete="off">
  </div>
  <div class="stats"><span>数据共 <b id="total">0</b> 人</span><span>匹配 <b id="shown">0</b> 条</span><span id="hint"></span></div>
  <div class="empty" id="empty"><div class="big">请输入姓名进行查询</div><div>例如输入 <b style="color:var(--acc)">Ryan</b>，会列出所有叫 Ryan 的学生（不区分大小写）</div></div>
  <div class="card" id="card">
    <table>
      <thead><tr>
        <th data-k="n">姓名 <span class="ar">↕</span></th>
        <th data-k="c">班级 <span class="ar">↕</span></th>
        <th data-k="i">IP <span class="ar">↕</span></th>
      </tr></thead>
      <tbody id="tb"></tbody>
    </table>
  </div>
  <div class="bar" id="bar" style="display:none">
    <span style="color:var(--sub);font-size:12px">点击表头可排序 · 点 IP 可复制</span>
    <button id="copyall">复制当前结果（姓名--班级--IP）</button>
  </div>
</div>
<div class="toast" id="toast">已复制</div>
<script>
const DATA = __DATA__;
const q=document.getElementById('q'),tb=document.getElementById('tb'),card=document.getElementById('card'),bar=document.getElementById('bar');
const total=document.getElementById('total'),shown=document.getElementById('shown'),empty=document.getElementById('empty'),hint=document.getElementById('hint');
total.textContent=DATA.length;
let sortK='n',sortDir=1;
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function render(){
  const kw=q.value.trim().toLowerCase();
  let list = kw ? DATA.filter(r=>r.n.toLowerCase().includes(kw)) : [];
  list.sort((a,b)=>{const x=a[sortK].toLowerCase(),y=b[sortK].toLowerCase();return x<y?-sortDir:x>y?sortDir:0});
  shown.textContent=list.length;
  if(!kw){
    card.classList.remove('on');bar.style.display='none';empty.style.display='block';
    empty.innerHTML='<div class="big">请输入姓名进行查询</div><div>例如输入 <b style="color:var(--acc)">Ryan</b>，会列出所有叫 Ryan 的学生（不区分大小写）</div>';
    hint.textContent='';
  }else{
    empty.style.display='none';
    if(!list.length){
      card.classList.remove('on');bar.style.display='none';
      empty.style.display='block';
      empty.innerHTML='<div class="big">没有找到叫 “'+esc(q.value.trim())+'” 的人</div><div>可试试名字的一部分，如 Ryan /eva/li</div>';
      hint.textContent='';
    }else{
      card.classList.add('on');bar.style.display='flex';
      hint.textContent='（姓名包含 “'+esc(q.value.trim())+'”）';
      tb.innerHTML=list.map(r=>`<tr><td>${esc(r.n)}</td><td class="cls">${esc(r.c)}</td><td class="ip" title="点击复制" onclick="cp('${esc(r.i)}')">${esc(r.i)} <button class="copy">复制</button></td></tr>`).join('');
    }
  }
  window._cur=list;
}
function cp(t){navigator.clipboard.writeText(t).then(()=>toast())}
document.querySelectorAll('th').forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(sortK===k)sortDir=-sortDir;else{sortK=k;sortDir=1}render()});
q.oninput=render;
document.getElementById('copyall').onclick=()=>{const t=(window._cur||[]).map(r=>`${r.n}--${r.c}--${r.i}`).join('\n');navigator.clipboard.writeText(t).then(()=>toast())};
let tt;function toast(){const e=document.getElementById('toast');e.classList.add('show');clearTimeout(tt);tt=setTimeout(()=>e.classList.remove('show'),1400)}
render();
</script>
</body>
</html>
'''

HTML = HTML.replace("__DATA__", data_js)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML)
print("WROTE", OUT, "rows=", len(rows), "bytes=", len(HTML.encode("utf-8")))
