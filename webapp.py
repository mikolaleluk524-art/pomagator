# Сторінка міні-застосунку Помагатор
INDEX = r"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
<title>Помагатор</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
:root{
  --bg:var(--tg-theme-bg-color,#0f1420);--bg2:var(--tg-theme-secondary-bg-color,#171e2e);
  --tx:var(--tg-theme-text-color,#eef2f8);--hint:var(--tg-theme-hint-color,#8a94a8);
  --acc:#ffb02e;--acc2:#3ec6ff;--card:rgba(127,140,170,.12);
}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.45 -apple-system,system-ui,Segoe UI,Roboto,sans-serif}
header{display:flex;align-items:center;gap:10px;padding:12px 14px 8px}
.logo{width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,var(--acc),#ff7a1c);display:grid;place-items:center;font-size:20px}
header h1{font-size:18px;margin:0;flex:1}
.pill{background:var(--card);border-radius:20px;padding:6px 11px;font-size:13px;font-weight:600;cursor:pointer}
nav{display:flex;gap:6px;padding:4px 12px 10px;overflow-x:auto}
nav button{flex:1;border:0;background:var(--card);color:var(--tx);padding:9px 8px;border-radius:12px;font-size:13.5px;white-space:nowrap}
nav button.on{background:var(--acc);color:#1b1300;font-weight:700}
main{padding:0 12px 110px}
.tab{display:none}.tab.on{display:block}
.msg{max-width:88%;padding:9px 12px;border-radius:14px;margin:6px 0;white-space:pre-wrap;word-wrap:break-word}
.me{margin-left:auto;background:var(--acc2);color:#00131c;border-bottom-right-radius:4px}
.ai{background:var(--bg2);border-bottom-left-radius:4px}
.empty{color:var(--hint);text-align:center;padding:40px 16px}
.chips{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-top:12px}
.chip{background:var(--card);border-radius:16px;padding:7px 11px;font-size:13px;cursor:pointer}
.bar{position:fixed;left:0;right:0;bottom:0;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:var(--bg);display:flex;gap:8px;border-top:1px solid var(--card)}
textarea,input{flex:1;resize:none;border:0;border-radius:14px;background:var(--bg2);color:var(--tx);padding:11px 12px;font:inherit;outline:none}
.send{border:0;border-radius:14px;background:var(--acc);color:#1b1300;font-weight:700;padding:0 16px;font-size:15px}
.send:disabled{opacity:.5}
.card{background:var(--bg2);border-radius:16px;padding:14px;margin:10px 0}
.card h3{margin:0 0 6px;font-size:15px}
.final{border:1.5px solid var(--acc)}
details{background:var(--card);border-radius:12px;padding:9px 12px;margin:6px 0}
summary{font-weight:600;cursor:pointer}
details p{white-space:pre-wrap;margin:8px 0 0;font-size:14px}
.lbl{color:var(--hint);font-size:12px;text-transform:uppercase;letter-spacing:.04em;margin-top:8px}
.who{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}
.who span{background:var(--card);border-radius:10px;padding:4px 9px;font-size:12.5px}
.pack{display:flex;align-items:center;justify-content:space-between;background:var(--bg2);border-radius:16px;padding:14px;margin:8px 0}
.pack b{font-size:16px}.pack small{color:var(--hint)}
.buy{border:0;border-radius:12px;background:var(--acc);color:#1b1300;font-weight:700;padding:9px 14px}
img.gen{width:100%;border-radius:14px;margin-top:10px}
.spin{display:inline-block;width:14px;height:14px;border:2px solid var(--hint);border-top-color:transparent;border-radius:50%;animation:s .8s linear infinite;vertical-align:-2px;margin-right:6px}
@keyframes s{to{transform:rotate(360deg)}}
.err{color:#ff6b6b}
</style>
</head>
<body>
<header>
  <div class="logo">🛠</div>
  <h1>Помагатор</h1>
  <div class="pill" id="bal" onclick="go('plans')">…</div>
</header>
<nav>
  <button data-t="chat" class="on">💬 Чат</button>
  <button data-t="council">🧠 Рада ШІ</button>
  <button data-t="image">🎨 Картинки</button>
  <button data-t="plans">💎 Тарифи</button>
</nav>
<main>
  <section class="tab on" id="t-chat">
    <div id="msgs"><div class="empty" id="hello">Привіт! Я Помагатор 🛠<br>Запитай що завгодно.
      <div class="chips">
        <div class="chip">Склади план тренувань на тиждень</div>
        <div class="chip">Поясни простими словами, як працює кредит</div>
        <div class="chip">Напиши привітання з днем народження</div>
      </div></div></div>
  </section>

  <section class="tab" id="t-council">
    <div class="card"><h3>🧠 Рада ШІ</h3>
      Кілька моделей окремо відповідають на твоє питання, читають відповіді одна одної,
      сперечаються — і дають одну спільну відповідь.
      <div class="who" id="members"></div></div>
    <div id="cres"></div>
  </section>

  <section class="tab" id="t-image">
    <div class="card"><h3>🎨 Картинки</h3>Опиши, що намалювати — чим детальніше, тим краще.</div>
    <div id="ires"></div>
  </section>

  <section class="tab" id="t-plans">
    <div class="card"><h3>💎 Тарифи</h3>
      <div id="costs"></div></div>
    <div id="packs"></div>
  </section>
</main>

<div class="bar" id="bar">
  <textarea id="inp" rows="1" placeholder="Напиши повідомлення…"></textarea>
  <button class="send" id="btn">➤</button>
</div>

<script>
const tg = window.Telegram && Telegram.WebApp;
if (tg) { tg.ready(); tg.expand(); }
const initData = tg ? tg.initData : "";
let tab = "chat", busy = false, chat = [], me = null;

const $ = s => document.querySelector(s);
const esc = s => (s || "").replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
const fmt = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/^#+\s*(.+)$/gm, "<b>$1</b>");

async function api(path, data = {}) {
  const r = await fetch("/api/" + path, {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({initData, ...data})});
  if (r.status === 401) throw new Error("Відкрийте застосунок через Telegram");
  return r.json();
}

function setBal(c) { if (c) $("#bal").textContent = "💎 " + c; }

const placeholders = {chat: "Напиши повідомлення…", council: "Питання для ради ШІ…", image: "Що намалювати?"};
function go(t) {
  tab = t;
  document.querySelectorAll("nav button").forEach(b => b.classList.toggle("on", b.dataset.t === t));
  document.querySelectorAll(".tab").forEach(s => s.classList.toggle("on", s.id === "t-" + t));
  $("#bar").style.display = t === "plans" ? "none" : "flex";
  $("#inp").placeholder = placeholders[t] || "";
  window.scrollTo(0, 0);
}
document.querySelectorAll("nav button").forEach(b => b.onclick = () => go(b.dataset.t));
document.querySelectorAll(".chip").forEach(c => c.onclick = () => { $("#inp").value = c.textContent; send(); });

function noCredits() {
  if (tg) tg.HapticFeedback?.notificationOccurred("warning");
  go("plans");
  alertMsg("Не вистачає кредитів — оберіть пакет 💎");
}
function alertMsg(t) { if (tg?.showAlert) tg.showAlert(t); else alert(t); }

function addMsg(role, text) {
  $("#hello")?.remove();
  const d = document.createElement("div");
  d.className = "msg " + (role === "user" ? "me" : "ai");
  d.innerHTML = role === "user" ? esc(text) : fmt(text);
  $("#msgs").appendChild(d);
  window.scrollTo(0, document.body.scrollHeight);
  return d;
}

async function send() {
  const text = $("#inp").value.trim();
  if (!text || busy) return;
  busy = true; $("#btn").disabled = true; $("#inp").value = "";
  try {
    if (tab === "chat") await doChat(text);
    else if (tab === "council") await doCouncil(text);
    else if (tab === "image") await doImage(text);
  } catch (e) { alertMsg(e.message); }
  busy = false; $("#btn").disabled = false;
}
$("#btn").onclick = send;
$("#inp").addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } });

async function doChat(text) {
  addMsg("user", text);
  chat.push({role: "user", content: text});
  const w = addMsg("assistant", ""); w.innerHTML = '<span class="spin"></span>думаю…';
  const r = await api("chat", {messages: chat.slice(-16)});
  if (r.error === "no_credits") { w.remove(); chat.pop(); return noCredits(); }
  if (r.error) { w.innerHTML = '<span class="err">Помилка: ' + esc(r.error) + "</span>"; chat.pop(); return; }
  w.innerHTML = fmt(r.answer); chat.push({role: "assistant", content: r.answer}); setBal(r.credits);
  window.scrollTo(0, document.body.scrollHeight);
}

async function doCouncil(q) {
  const box = document.createElement("div");
  box.innerHTML = '<div class="card"><b>❓ ' + esc(q) + '</b><div style="margin-top:8px"><span class="spin"></span>Рада обговорює… (до хвилини)</div></div>';
  $("#cres").prepend(box);
  const r = await api("council", {question: q});
  if (r.error === "no_credits") { box.remove(); return noCredits(); }
  if (r.error) { box.innerHTML = '<div class="card err">Помилка: ' + esc(r.error) + "</div>"; return; }
  let h = '<div class="card final"><div class="lbl">❓ ' + esc(q) + '</div><h3>✅ Спільна відповідь</h3>' + fmt(r.final) + "</div>";
  h += '<div class="lbl">Як вони сперечались</div>';
  for (const m of r.members)
    h += "<details><summary>" + esc(m.name) + "</summary><div class='lbl'>Перша думка</div><p>" + fmt(m.first) +
         "</p><div class='lbl'>Після обговорення</div><p>" + fmt(m.revised) + "</p></details>";
  box.innerHTML = h; setBal(r.credits);
  tg?.HapticFeedback?.notificationOccurred("success");
}

async function doImage(p) {
  const box = document.createElement("div");
  box.innerHTML = '<div class="card"><b>' + esc(p) + '</b><div style="margin-top:8px"><span class="spin"></span>Малюю…</div></div>';
  $("#ires").prepend(box);
  const r = await api("image", {prompt: p});
  if (r.error === "no_credits") { box.remove(); return noCredits(); }
  if (r.error) { box.innerHTML = '<div class="card err">Не вийшло: ' + esc(r.error) + "</div>"; return; }
  box.innerHTML = '<div class="card"><b>' + esc(p) + '</b><img class="gen" src="data:image/png;base64,' + r.image + '"></div>';
  setBal(r.credits);
}

async function buy(id) {
  const r = await api("invoice", {pack: id});
  if (r.error) return alertMsg(r.error);
  if (tg?.openInvoice) tg.openInvoice(r.link, s => { if (s === "paid") { alertMsg("Дякуємо! Кредити зараховано ✅"); setTimeout(load, 1500); } });
  else location.href = r.link;
}

async function load() {
  try {
    me = await api("me");
    setBal(me.credits);
    $("#members").innerHTML = me.council.map(n => "<span>🤖 " + esc(n) + "</span>").join("");
    $("#costs").innerHTML = (me.owner ? "<p>👑 Ви власник — у вас безліміт.</p>" : "") +
      `<p>🎁 Щодня — <b>${me.daily}</b> безкоштовних кредитів.</p>` +
      `<p>💬 Повідомлення — ${me.costs.chat} кр.<br>🎨 Картинка — ${me.costs.image} кр.<br>🧠 Рада ШІ — ${me.costs.council} кр.</p>`;
    $("#packs").innerHTML = me.packs.map(p =>
      `<div class="pack"><div><b>${esc(p.title)}</b><br><small>${(p.stars / p.credits * 100).toFixed(0)} ⭐ за 100 кр.</small></div>` +
      `<button class="buy" onclick="buy('${p.id}')">⭐ ${p.stars}</button></div>`).join("");
  } catch (e) {
    $("#bal").textContent = "—";
    $("#msgs").innerHTML = '<div class="empty">' + esc(e.message) + "</div>";
  }
}
load();
</script>
</body>
</html>
"""
