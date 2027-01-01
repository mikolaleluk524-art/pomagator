# Сторінки й файли застосунку Помагатор
INDEX = r"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">
<title>Помагатор</title>
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/icon.png">
<link rel="apple-touch-icon" href="/icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Помагатор">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#0f1420">
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
:root{--bg:var(--tg-theme-bg-color,#0f1420);--bg2:var(--tg-theme-secondary-bg-color,#171e2e);
 --tx:var(--tg-theme-text-color,#eef2f8);--hint:var(--tg-theme-hint-color,#8a94a8);
 --acc:#ffb02e;--acc2:#3ec6ff;--card:rgba(127,140,170,.12)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.45 -apple-system,system-ui,Segoe UI,Roboto,sans-serif}
header{display:flex;align-items:center;gap:10px;padding:calc(12px + env(safe-area-inset-top)) 14px 8px}
.logo{width:36px;height:36px;border-radius:10px;overflow:hidden;background:linear-gradient(135deg,var(--acc),#ff7a1c);display:grid;place-items:center}
.logo img{width:100%;height:100%;object-fit:cover}
header h1{font-size:18px;margin:0;flex:1}
.pill{background:var(--card);border-radius:20px;padding:6px 11px;font-size:13px;font-weight:600;cursor:pointer}
nav{display:flex;gap:6px;padding:4px 12px 10px;overflow-x:auto}
nav button{border:0;background:var(--card);color:var(--tx);padding:9px 12px;border-radius:12px;font-size:13.5px;white-space:nowrap}
nav button.on{background:var(--acc);color:#1b1300;font-weight:700}
main{padding:0 12px 120px}
.tab{display:none}.tab.on{display:block}
.row{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 10px}
.chip{background:var(--card);border-radius:16px;padding:7px 11px;font-size:13px;cursor:pointer;color:var(--tx);border:0}
.chip.on{background:var(--acc2);color:#00131c;font-weight:700}
.msg{max-width:88%;padding:9px 12px;border-radius:14px;margin:6px 0;white-space:pre-wrap;word-wrap:break-word}
.me{margin-left:auto;background:var(--acc2);color:#00131c;border-bottom-right-radius:4px}
.ai{background:var(--bg2);border-bottom-left-radius:4px}
.empty{color:var(--hint);text-align:center;padding:34px 16px}
.bar{position:fixed;left:0;right:0;bottom:0;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:var(--bg);display:flex;gap:8px;align-items:flex-end;border-top:1px solid var(--card)}
textarea,input,select{resize:none;border:0;border-radius:14px;background:var(--bg2);color:var(--tx);padding:11px 12px;font:inherit;outline:none;width:100%}
.bar textarea{flex:1}
.iconbtn{border:0;border-radius:14px;background:var(--bg2);color:var(--tx);width:44px;height:44px;font-size:18px;flex:none}
.iconbtn.rec{background:#ff4d6d;color:#fff}
.send{border:0;border-radius:14px;background:var(--acc);color:#1b1300;font-weight:700;padding:0 16px;font-size:16px;height:44px;flex:none}
.send:disabled{opacity:.5}
.big{border:0;border-radius:14px;background:var(--acc);color:#1b1300;font-weight:700;padding:13px;font-size:16px;width:100%;margin-top:10px}
.card{background:var(--bg2);border-radius:16px;padding:14px;margin:10px 0}
.card h3{margin:0 0 6px;font-size:15px}
.final{border:1.5px solid var(--acc)}
details{background:var(--card);border-radius:12px;padding:9px 12px;margin:6px 0}
summary{font-weight:600;cursor:pointer}
details p{white-space:pre-wrap;margin:8px 0 0;font-size:14px}
.lbl{color:var(--hint);font-size:12px;text-transform:uppercase;letter-spacing:.04em;margin-top:8px}
.who span{background:var(--card);border-radius:10px;padding:4px 9px;font-size:12.5px;margin-right:6px}
.pack{display:flex;align-items:center;justify-content:space-between;background:var(--bg2);border-radius:16px;padding:14px;margin:8px 0}
.pack b{font-size:16px}.pack small{color:var(--hint)}
.buy,.ghost{border:0;border-radius:12px;font-weight:700;padding:9px 14px;font-size:14px}
.buy{background:var(--acc);color:#1b1300}
.ghost{background:var(--card);color:var(--tx);margin-top:8px}
img.gen{width:100%;border-radius:14px;margin-top:10px}
.spin{display:inline-block;width:14px;height:14px;border:2px solid var(--hint);border-top-color:transparent;border-radius:50%;animation:s .8s linear infinite;vertical-align:-2px;margin-right:6px}
@keyframes s{to{transform:rotate(360deg)}}
.err{color:#ff6b6b}
.out{white-space:pre-wrap}
#login{position:fixed;inset:0;background:var(--bg);display:none;flex-direction:column;align-items:center;justify-content:center;padding:24px;text-align:center;z-index:9}
#login img{width:120px;height:120px;border-radius:30px;box-shadow:0 10px 40px rgba(62,198,255,.25)}
#login h2{margin:18px 0 6px;font-size:24px}#login p{color:var(--hint);margin:4px 0;max-width:320px}
#inst{display:none;background:linear-gradient(135deg,rgba(255,176,46,.18),rgba(62,198,255,.15));border-radius:16px;padding:12px 14px;margin:0 12px 10px;font-size:14px}
#inst b{display:block;margin-bottom:4px}#inst .x{float:right;cursor:pointer;color:var(--hint);padding-left:8px}
</style>
</head>
<body>
<div id="login">
  <img src="/icon.png" alt="">
  <h2>Помагатор</h2>
  <p>Твій особистий ШІ: відповіді, тексти, переклад, картинки й «Рада ШІ».</p>
  <button class="big" id="loginBtn" style="max-width:320px">✈️ Увійти через Telegram</button>
  <p id="loginState" style="margin-top:14px"></p>
</div>

<header>
  <div class="logo"><img src="/icon.png" alt="" onerror="this.remove()"></div>
  <h1>Помагатор</h1>
  <div class="pill" id="bal" onclick="go('plans')">…</div>
</header>
<div id="inst"><span class="x" onclick="hideInst()">✕</span><b>📲 Встанови Помагатор на телефон</b><span id="instText"></span></div>
<nav>
  <button data-t="chat" class="on">💬 Чат</button>
  <button data-t="text">✍️ Текст</button>
  <button data-t="tr">🌐 Переклад</button>
  <button data-t="image">🎨 Картинки</button>
  <button data-t="council">🧠 Рада</button>
  <button data-t="plans">💎 Тарифи</button>
</nav>
<main>
  <section class="tab on" id="t-chat">
    <div class="row" id="roles"></div>
    <div id="msgs"><div class="empty" id="hello">Привіт! Я Помагатор 🛠<br>Запитай що завгодно, надішли фото, документ чи голосове.</div></div>
  </section>

  <section class="tab" id="t-text">
    <div class="card"><h3>✍️ Створення тексту</h3>Обери, що зробити, і введи тему або текст.
      <div class="row" id="textModes"></div>
      <textarea id="textIn" rows="4" placeholder="Тема або текст…"></textarea>
      <button class="big" id="textBtn">Створити</button>
    </div>
    <div id="textOut"></div>
  </section>

  <section class="tab" id="t-tr">
    <div class="card"><h3>🌐 Переклад</h3>
      <div class="lbl">Перекласти на</div>
      <select id="trLang">
        <option>англійську</option><option>українську</option><option>польську</option>
        <option>німецьку</option><option>іспанську</option><option>французьку</option>
        <option>італійську</option><option>турецьку</option>
      </select>
      <textarea id="trIn" rows="4" placeholder="Текст для перекладу…" style="margin-top:8px"></textarea>
      <button class="big" id="trBtn">Перекласти</button>
    </div>
    <div id="trOut"></div>
  </section>

  <section class="tab" id="t-image">
    <div class="card"><h3>🎨 Картинки</h3>Опиши, що намалювати. Обери стиль:
      <div class="row" id="styles"></div></div>
    <div id="ires"></div>
  </section>

  <section class="tab" id="t-council">
    <div class="card"><h3>🧠 Рада ШІ</h3>Кілька порадників дивляться на питання з різних боків, і ти отримуєш один спільний висновок.<div class="who" id="members" style="margin-top:6px"></div></div>
    <div id="cres"></div>
  </section>

  <section class="tab" id="t-plans">
    <div class="card"><h3>💎 Тарифи</h3><div id="costs"></div></div>
    <div id="packs"></div>
    <div class="card"><h3>🎁 Запроси друга</h3><div id="refBox"></div></div>
    <div class="card"><h3>📲 Застосунок на телефон</h3><div id="appInfo"></div></div>
  </section>
</main>

<div class="bar" id="bar">
  <button class="iconbtn" id="attach" title="Фото або файл">📎</button>
  <button class="iconbtn" id="mic" title="Голосом">🎙</button>
  <textarea id="inp" rows="1" placeholder="Напиши повідомлення…"></textarea>
  <button class="send" id="btn">➤</button>
</div>
<input type="file" id="file" accept="image/*,application/pdf,text/plain" style="display:none">

<script>
const tg = window.Telegram && Telegram.WebApp;
const inTg = !!(tg && tg.initData);
if (inTg) { tg.ready(); tg.expand(); }
const initData = inTg ? tg.initData : "";
const store = {get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(e){}}};
let token = inTg ? null : store.get("pg_token");
let tab = "chat", busy = false, chat = [], me = null, role = "", style = "", textMode = "post";
const standalone = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
const isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent);
let installEvt = null, rec = null, recChunks = [];

const $ = s => document.querySelector(s);
const esc = s => (s || "").replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
const fmt = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/^#+\s*(.+)$/gm, "<b>$1</b>");
if ("serviceWorker" in navigator && !inTg) navigator.serviceWorker.register("/sw.js").catch(() => {});

async function post(path, data = {}) {
  return fetch("/api/" + path, {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(data)});
}
async function api(path, data = {}) {
  const r = await post(path, {initData, token, ...data});
  if (r.status === 401) { if (!inTg){ logout(); throw new Error("Потрібно увійти"); } throw new Error("Відкрийте через Telegram"); }
  return r.json();
}
function setBal(c){ if(c) $("#bal").textContent = "💎 " + c; }
function alertMsg(t){ if(inTg && tg.showAlert) tg.showAlert(t); else alert(t); }
function noCredits(){ if(inTg) tg.HapticFeedback?.notificationOccurred("warning"); go("plans"); alertMsg("Не вистачає кредитів — оберіть пакет 💎"); }

const ROLE_LIST = [["","Звичайний"],["lawyer","⚖️ Юрист"],["doctor","🩺 Лікар"],["cook","🍳 Кухар"],["tutor","📚 Репетитор"],["biz","💡 Бізнес"]];
const TEXT_LIST = [["post","Пост"],["letter","Лист"],["congrats","Привітання"],["resume","Резюме"],["rewrite","Переписати"],["shorten","Скоротити"],["fix","Виправити помилки"],["article","🔗 Переказати статтю"]];
const STYLE_LIST = [["","Авто"],["photo","Фото"],["anime","Аніме"],["art","Арт"],["3d","3D"],["logo","Лого"]];

function buildChips(host, list, cur, pick){
  $(host).innerHTML = "";
  list.forEach(([v,label])=>{
    const b=document.createElement("button"); b.className="chip"+(v===cur?" on":""); b.textContent=label;
    b.onclick=()=>{ pick(v); [...$(host).children].forEach(c=>c.classList.remove("on")); b.classList.add("on"); };
    $(host).appendChild(b);
  });
}

const barTabs = {chat:1,image:1,council:1};
const placeholders = {chat:"Напиши повідомлення…", image:"Опиши картинку…", council:"Питання для ради ШІ…"};
function go(t){
  tab=t;
  document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("on", b.dataset.t===t));
  document.querySelectorAll(".tab").forEach(s=>s.classList.toggle("on", s.id==="t-"+t));
  $("#bar").style.display = barTabs[t] ? "flex" : "none";
  $("#attach").style.display = t==="chat" ? "flex" : "none";
  $("#mic").style.display = t==="chat" ? "flex" : "none";
  $("#inp").placeholder = placeholders[t] || "";
  window.scrollTo(0,0);
}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>go(b.dataset.t));

/* ---------- Вхід ---------- */
function showLogin(){ $("#login").style.display="flex"; }
function logout(){ token=null; store.set("pg_token",null); showLogin(); }
$("#loginBtn").onclick = async () => {
  $("#loginState").innerHTML='<span class="spin"></span>Відкриваю Telegram…';
  const r = await (await post("login_start")).json();
  window.open(r.link,"_blank") || (location.href=r.link);
  $("#loginState").innerHTML='<span class="spin"></span>Натисни «Почати» у боті й повернись сюди';
  for(let i=0;i<90;i++){ await new Promise(s=>setTimeout(s,2000));
    const c=await (await post("login_check",{nonce:r.nonce})).json();
    if(c.token){ token=c.token; store.set("pg_token",token); $("#login").style.display="none"; return load(); } }
  $("#loginState").textContent="Не вдалося. Спробуй ще раз.";
};

/* ---------- Встановлення ---------- */
window.addEventListener("beforeinstallprompt", e=>{ e.preventDefault(); installEvt=e; renderInstall(); });
function installText(){
  if(standalone) return "✅ Застосунок уже встановлено.";
  if(inTg) return 'Відкрий у браузері й додай на головний екран.<br><button class="ghost" onclick="openBrowser()">🌐 Відкрити в браузері</button>';
  if(installEvt) return 'Встанови одним натиском:<br><button class="ghost" onclick="doInstall()">⬇️ Встановити</button>';
  if(isIOS) return "У Safari: «Поділитися» ⬆️ → <b>«На початковий екран»</b> → «Додати».";
  return "Меню браузера ⋮ → <b>«Встановити застосунок»</b>.";
}
function renderInstall(){ $("#appInfo").innerHTML=installText();
  if(!standalone && !inTg && !store.get("pg_inst_hide")){ $("#instText").innerHTML=installText(); $("#inst").style.display="block"; } }
function hideInst(){ $("#inst").style.display="none"; store.set("pg_inst_hide","1"); }
function openBrowser(){ tg.openLink(location.origin+"/"); }
async function doInstall(){ if(!installEvt) return; installEvt.prompt(); await installEvt.userChoice; installEvt=null; renderInstall(); }

/* ---------- Чат ---------- */
function addMsg(r,text){ $("#hello")?.remove(); const d=document.createElement("div");
  d.className="msg "+(r==="user"?"me":"ai"); d.innerHTML=r==="user"?esc(text):fmt(text);
  $("#msgs").appendChild(d); window.scrollTo(0,document.body.scrollHeight); return d; }

$("#btn").onclick = send;
$("#inp").addEventListener("keydown",e=>{ if(e.key==="Enter"&&!e.shiftKey){ e.preventDefault(); send(); }});
async function send(){
  const text=$("#inp").value.trim(); if(!text||busy) return;
  busy=true; $("#btn").disabled=true; $("#inp").value="";
  try{ if(tab==="chat") await doChat(text); else if(tab==="image") await doImage(text); else if(tab==="council") await doCouncil(text); }
  catch(e){ alertMsg(e.message); }
  busy=false; $("#btn").disabled=false;
}
async function doChat(text){
  addMsg("user",text); chat.push({role:"user",content:text});
  const w=addMsg("assistant",""); w.innerHTML='<span class="spin"></span>думаю…';
  const r=await api("chat",{messages:chat.slice(-16), role});
  if(r.error==="no_credits"){ w.remove(); chat.pop(); return noCredits(); }
  if(r.error){ w.innerHTML='<span class="err">'+esc(r.error)+'</span>'; chat.pop(); return; }
  w.innerHTML=fmt(r.answer); chat.push({role:"assistant",content:r.answer}); setBal(r.credits);
  window.scrollTo(0,document.body.scrollHeight);
}

/* ---------- Фото / файл ---------- */
$("#attach").onclick=()=>$("#file").click();
$("#file").onchange=e=>{ const f=e.target.files[0]; if(f) sendMedia(f); e.target.value=""; };
function toB64(blob){ return new Promise(res=>{ const r=new FileReader(); r.onload=()=>res(r.result.split(",")[1]); r.readAsDataURL(blob); }); }
async function sendMedia(file, label){
  if(busy) return; busy=true;
  go("chat");
  addMsg("user", label || ("📎 "+(file.name||"файл")));
  const w=addMsg("assistant",""); w.innerHTML='<span class="spin"></span>дивлюсь…';
  try{
    const data=await toB64(file);
    const r=await api("media",{data, mime:file.type||"application/octet-stream"});
    if(r.error==="no_credits"){ w.remove(); busy=false; return noCredits(); }
    if(r.error){ w.innerHTML='<span class="err">'+esc(r.error)+'</span>'; }
    else { w.innerHTML=fmt(r.answer); setBal(r.credits); }
  }catch(e){ w.innerHTML='<span class="err">'+esc(e.message)+'</span>'; }
  busy=false; window.scrollTo(0,document.body.scrollHeight);
}

/* ---------- Голос ---------- */
$("#mic").onclick=async()=>{
  if(rec && rec.state==="recording"){ rec.stop(); return; }
  try{
    const stream=await navigator.mediaDevices.getUserMedia({audio:true});
    recChunks=[]; rec=new MediaRecorder(stream);
    rec.ondataavailable=e=>recChunks.push(e.data);
    rec.onstop=async()=>{ stream.getTracks().forEach(t=>t.stop()); $("#mic").classList.remove("rec"); $("#mic").textContent="🎙";
      const blob=new Blob(recChunks,{type:rec.mimeType||"audio/webm"});
      await sendMedia(new File([blob],"voice",{type:blob.type}), "🎙 голосове"); };
    rec.start(); $("#mic").classList.add("rec"); $("#mic").textContent="⏹";
  }catch(e){ alertMsg("Немає доступу до мікрофона"); }
};

/* ---------- Текст ---------- */
$("#textBtn").onclick=async()=>{
  const inp=$("#textIn").value.trim(); if(!inp||busy) return;
  busy=true; const out=$("#textOut"); out.innerHTML='<div class="card"><span class="spin"></span>Пишу…</div>';
  try{
    const r = textMode==="article" ? await api("article",{url:inp}) : await api("text",{mode:textMode, input:inp});
    if(r.error==="no_credits"){ out.innerHTML=""; busy=false; return noCredits(); }
    out.innerHTML = r.error ? '<div class="card err">'+esc(r.error)+'</div>'
      : '<div class="card"><button class="ghost" style="float:right;margin:0" onclick="copyText(this)">Копіювати</button><div class="out">'+fmt(r.answer)+'</div></div>';
    setBal(r.credits);
  }catch(e){ out.innerHTML='<div class="card err">'+esc(e.message)+'</div>'; }
  busy=false;
};
function copyText(b){ const t=b.parentElement.querySelector(".out").innerText; navigator.clipboard?.writeText(t); b.textContent="Скопійовано ✓"; }

/* ---------- Переклад ---------- */
$("#trBtn").onclick=async()=>{
  const text=$("#trIn").value.trim(); if(!text||busy) return;
  busy=true; const out=$("#trOut"); out.innerHTML='<div class="card"><span class="spin"></span>Перекладаю…</div>';
  try{ const r=await api("translate",{text, lang:$("#trLang").value});
    if(r.error==="no_credits"){ out.innerHTML=""; busy=false; return noCredits(); }
    out.innerHTML = r.error ? '<div class="card err">'+esc(r.error)+'</div>'
      : '<div class="card"><button class="ghost" style="float:right;margin:0" onclick="copyText(this)">Копіювати</button><div class="out">'+fmt(r.answer)+'</div></div>';
    setBal(r.credits);
  }catch(e){ out.innerHTML='<div class="card err">'+esc(e.message)+'</div>'; }
  busy=false;
};

/* ---------- Картинки ---------- */
async function doImage(p){
  const box=document.createElement("div");
  box.innerHTML='<div class="card"><b>'+esc(p)+'</b><div style="margin-top:8px"><span class="spin"></span>Малюю…</div></div>';
  $("#ires").prepend(box);
  const r=await api("image",{prompt:p, style});
  if(r.error==="no_credits"){ box.remove(); return noCredits(); }
  if(r.error){ box.innerHTML='<div class="card err">Не вийшло: '+esc(r.error)+'</div>'; return; }
  box.innerHTML='<div class="card"><b>'+esc(p)+'</b><img class="gen" src="data:image/png;base64,'+r.image+'"></div>';
  setBal(r.credits);
}

/* ---------- Рада ---------- */
async function doCouncil(q){
  const box=document.createElement("div");
  box.innerHTML='<div class="card"><b>❓ '+esc(q)+'</b><div style="margin-top:8px"><span class="spin"></span>Рада обговорює… (до хвилини)</div></div>';
  $("#cres").prepend(box);
  const r=await api("council",{question:q});
  if(r.error==="no_credits"){ box.remove(); return noCredits(); }
  if(r.error){ box.innerHTML='<div class="card err">'+esc(r.error)+'</div>'; return; }
  let h='<div class="card final"><div class="lbl">❓ '+esc(q)+'</div><h3>✅ Спільна відповідь</h3>'+fmt(r.final)+'</div><div class="lbl">Як вони сперечались</div>';
  for(const m of r.members) h+="<details><summary>"+esc(m.name)+"</summary><div class='lbl'>Перша думка</div><p>"+fmt(m.first)+"</p><div class='lbl'>Після обговорення</div><p>"+fmt(m.revised)+"</p></details>";
  box.innerHTML=h; setBal(r.credits); if(inTg) tg.HapticFeedback?.notificationOccurred("success");
}

/* ---------- Оплата / реферал ---------- */
async function buy(id){
  const r=await api("invoice",{pack:id}); if(r.error) return alertMsg(r.error);
  if(inTg && tg.openInvoice) tg.openInvoice(r.link, s=>{ if(s==="paid"){ alertMsg("Дякуємо! Кредити зараховано ✅"); setTimeout(load,1500); }});
  else { window.open(r.link,"_blank")||(location.href=r.link); setTimeout(load,20000); }
}
function copyRef(){ const l=document.getElementById("refLink").textContent; navigator.clipboard?.writeText(l);
  if(inTg && tg.switchInlineQuery){} alertMsg("Посилання скопійовано ✓"); }

async function load(){
  renderInstall();
  if(!inTg && !token) return showLogin();
  buildChips("#roles", ROLE_LIST, role, v=>role=v);
  buildChips("#textModes", TEXT_LIST, textMode, v=>textMode=v);
  buildChips("#styles", STYLE_LIST, style, v=>style=v);
  try{
    me=await api("me"); setBal(me.credits);
    if(me.pictures===false) document.querySelectorAll('[data-t="image"]').forEach(b=>b.style.display="none");
    $("#members").innerHTML=me.council.map(n=>"<span>🤖 "+esc(n)+"</span>").join("");
    const c=me.costs;
    $("#costs").innerHTML=(me.owner?"<p>👑 Ви власник — безліміт.</p>":"")+
      `<p>🎁 Щодня — <b>${me.daily}</b> безкоштовних кредитів.</p>`+
      `<p>💬 Чат/текст/переклад — ${c.chat} кр.<br>🎙 Голос — ${c.voice} кр.<br>📄 Фото/документ — ${c.vision} кр.<br>🔗 Стаття — ${c.article} кр.<br>🎨 Картинка — ${c.image} кр.<br>🧠 Рада ШІ — ${c.council} кр.</p>`+
      (inTg?"":'<button class="ghost" onclick="logout()">Вийти</button>');
    $("#packs").innerHTML=me.packs.map(p=>`<div class="pack"><div><b>${esc(p.title)}</b><br><small>${(p.stars/p.credits*100).toFixed(0)} ⭐ за 100 кр.</small></div><button class="buy" onclick="buy('${p.id}')">⭐ ${p.stars}</button></div>`).join("");
    const link=`https://t.me/${me.bot}?start=ref_${me.uid}`;
    $("#refBox").innerHTML=`За кожного друга — <b>+${me.ref_bonus} кредитів</b> вам і йому.<br><br><div id="refLink" style="word-break:break-all;background:var(--card);padding:8px;border-radius:10px">${esc(link)}</div><button class="ghost" onclick="copyRef()">Скопіювати посилання</button>`;
  }catch(e){ $("#bal").textContent="—"; if(inTg) $("#msgs").innerHTML='<div class="empty">'+esc(e.message)+'</div>'; }
}
document.addEventListener("visibilitychange",()=>{ if(!document.hidden && (inTg||token)) load(); });
go("chat"); load();
</script>
</body>
</html>
"""

MANIFEST = r"""{
 "name": "Помагатор",
 "short_name": "Помагатор",
 "description": "Твій особистий ШІ",
 "start_url": "/",
 "scope": "/",
 "display": "standalone",
 "background_color": "#0f1420",
 "theme_color": "#0f1420",
 "icons": [
  {
   "src": "/icon.png",
   "sizes": "640x640",
   "purpose": "any"
  }
 ]
}"""

SW = r"""self.addEventListener("install", e => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {});
"""

ICON_SVG = r"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 640" width="640" height="640">
  <defs>
    <radialGradient id="bg" cx="50%" cy="40%" r="70%">
      <stop offset="0%" stop-color="#3ec6ff"/>
      <stop offset="100%" stop-color="#1557c9"/>
    </radialGradient>
    <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffd54a"/>
      <stop offset="100%" stop-color="#ff9f1c"/>
    </linearGradient>
  </defs>
  <rect width="640" height="640" fill="url(#bg)"/>
  <circle cx="320" cy="340" r="230" fill="#ffffff" opacity="0.08"/>
  <line x1="320" y1="150" x2="320" y2="105" stroke="#263238" stroke-width="12" stroke-linecap="round"/>
  <circle cx="320" cy="95" r="22" fill="#ff4d6d"/>
  <circle cx="313" cy="88" r="7" fill="#fff" opacity="0.7"/>
  <rect x="175" y="150" width="290" height="230" rx="70" fill="url(#body)" stroke="#263238" stroke-width="12"/>
  <rect x="215" y="195" width="210" height="140" rx="45" fill="#1e2a38"/>
  <ellipse cx="275" cy="255" rx="24" ry="30" fill="#5ef2ff"/>
  <ellipse cx="365" cy="255" rx="24" ry="30" fill="#5ef2ff"/>
  <circle cx="283" cy="245" r="8" fill="#fff"/>
  <circle cx="373" cy="245" r="8" fill="#fff"/>
  <path d="M280 300 Q320 330 360 300" fill="none" stroke="#5ef2ff" stroke-width="10" stroke-linecap="round"/>
  <circle cx="170" cy="265" r="26" fill="#90a4ae" stroke="#263238" stroke-width="10"/>
  <circle cx="470" cy="265" r="26" fill="#90a4ae" stroke="#263238" stroke-width="10"/>
  <rect x="225" y="390" width="190" height="150" rx="40" fill="url(#body)" stroke="#263238" stroke-width="12"/>
  <rect x="275" y="425" width="90" height="60" rx="16" fill="#1e2a38"/>
  <path d="M300 455 l15 15 l28 -30" fill="none" stroke="#7CFF8A" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M225 430 Q170 420 150 360" fill="none" stroke="#263238" stroke-width="22" stroke-linecap="round"/>
  <path d="M225 430 Q170 420 150 360" fill="none" stroke="#ffb02e" stroke-width="10" stroke-linecap="round"/>
  <circle cx="148" cy="350" r="22" fill="#ffd54a" stroke="#263238" stroke-width="10"/>
  <path d="M415 430 Q470 440 490 390" fill="none" stroke="#263238" stroke-width="22" stroke-linecap="round"/>
  <path d="M415 430 Q470 440 490 390" fill="none" stroke="#ffb02e" stroke-width="10" stroke-linecap="round"/>
  <g transform="translate(492 372) rotate(-35)">
    <rect x="-9" y="-95" width="18" height="100" rx="8" fill="#cfd8dc" stroke="#263238" stroke-width="8"/>
    <path d="M-28 -95 a28 28 0 1 1 56 0 l-14 0 l0 -18 l-28 0 l0 18 z" fill="#cfd8dc" stroke="#263238" stroke-width="8" stroke-linejoin="round"/>
  </g>
  <circle cx="492" cy="378" r="22" fill="#ffd54a" stroke="#263238" stroke-width="10"/>
  <path d="M110 150 l8 20 l20 8 l-20 8 l-8 20 l-8 -20 l-20 -8 l20 -8 z" fill="#fff" opacity="0.9"/>
  <path d="M540 170 l6 15 l15 6 l-15 6 l-6 15 l-6 -15 l-15 -6 l15 -6 z" fill="#fff" opacity="0.8"/>
  <path d="M520 520 l5 12 l12 5 l-12 5 l-5 12 l-5 -12 l-12 -5 l12 -5 z" fill="#fff" opacity="0.7"/>
</svg>
"""
