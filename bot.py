"""
Помагатор — особистий ШІ у Telegram + власний міні-застосунок.
Чат, «Рада ШІ» (кілька моделей сперечаються й дають спільну відповідь),
картинки, тарифи за Telegram Stars.
"""

import asyncio
import base64
import datetime as dt
import json
import logging
import os
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import aiohttp
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (
    BotCommand, BufferedInputFile, InlineKeyboardButton, InlineKeyboardMarkup,
    LabeledPrice, MenuButtonWebApp, Message, PreCheckoutQuery, WebAppInfo,
)
from aiogram.utils.web_app import safe_parse_webapp_init_data
from google import genai
from google.genai import types

env = os.getenv
BOT_TOKEN = env("BOT_TOKEN", "")
GEMINI_API_KEY = env("GEMINI_API_KEY", "")
GROQ_API_KEY = env("GROQ_API_KEY", "")
ANTHROPIC_API_KEY = env("ANTHROPIC_API_KEY", "")
OWNER_ID = int(env("OWNER_ID", "0") or 0)

BOT_NAME = env("BOT_NAME", "Помагатор")
TEXT_MODEL = env("TEXT_MODEL", "gemini-3.8-flash")
IMAGE_MODEL = env("IMAGE_MODEL", "gemini-3.1-flash-image")
GROQ_MODEL = env("GROQ_MODEL", "llama-3.3-70b-versatile")
CLAUDE_MODEL = env("CLAUDE_MODEL", "claude-haiku-5-5")

PORT = int(env("PORT", "8080"))
PUBLIC_URL = env("PUBLIC_URL", "")
if not PUBLIC_URL and env("RAILWAY_PUBLIC_DOMAIN"):
    PUBLIC_URL = "https://" + env("RAILWAY_PUBLIC_DOMAIN")
DB_PATH = env("DB_PATH", "/data/pomagator.db" if Path("/data").is_dir() else "pomagator.db")

PERSONA = env("PERSONA",
    f"Тебе звати {BOT_NAME} — особистий розумний асистент. "
    "Ти дружній, кмітливий і допомагаєш з будь-яким питанням. "
    "Відповідай мовою користувача, стисло й по суті.")

# ---------- Тарифи ----------
COSTS = {"chat": 1, "image": 3, "council": 4}
FREE_START = 15       # подарунок новому користувачу
DAILY_FREE = 5        # щодня баланс доповнюється до цього числа
PACKS = {
    "p100":  {"title": "100 кредитів",  "credits": 100,  "stars": 50},
    "p300":  {"title": "300 кредитів",  "credits": 300,  "stars": 125},
    "p1000": {"title": "1000 кредитів", "credits": 1000, "stars": 350},
}

logging.basicConfig(level=logging.INFO)
gclient = genai.Client(api_key=GEMINI_API_KEY)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
history: dict[int, list[dict]] = {}
http: aiohttp.ClientSession | None = None
LOGINS: dict[str, tuple[int, float]] = {}   # nonce -> (user_id, час)
BOT_USERNAME = ""
ICON: bytes | None = None


# ================= База =================
def db():
    return closing(sqlite3.connect(DB_PATH))


def db_init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, name TEXT,"
                  " credits INTEGER, last_daily TEXT, msgs INTEGER DEFAULT 0, created TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER, created TEXT)")
        c.commit()


def new_session(uid: int) -> str:
    tok = secrets.token_urlsafe(32)
    with db() as c:
        c.execute("INSERT INTO sessions VALUES (?,?,?)", (tok, uid, dt.datetime.now().isoformat()))
        c.commit()
    return tok


def session_user(tok: str) -> int | None:
    with db() as c:
        row = c.execute("SELECT user_id FROM sessions WHERE token=?", (tok,)).fetchone()
    return row[0] if row else None


def get_credits(uid: int, name: str = "") -> int:
    today = dt.date.today().isoformat()
    with db() as c:
        row = c.execute("SELECT credits, last_daily FROM users WHERE user_id=?", (uid,)).fetchone()
        if row is None:
            c.execute("INSERT INTO users VALUES (?,?,?,?,0,?)", (uid, name, FREE_START, today, today))
            c.commit()
            return FREE_START
        credits, last = row
        if last != today:
            credits = max(credits, DAILY_FREE)
            c.execute("UPDATE users SET credits=?, last_daily=? WHERE user_id=?", (credits, today, uid))
            c.commit()
        return credits


def charge(uid: int, cost: int) -> bool:
    if uid == OWNER_ID:
        return True
    get_credits(uid)
    with db() as c:
        cur = c.execute("UPDATE users SET credits=credits-?, msgs=msgs+1 WHERE user_id=? AND credits>=?",
                        (cost, uid, cost))
        c.commit()
        return cur.rowcount == 1


def add_credits(uid: int, n: int):
    get_credits(uid)
    with db() as c:
        c.execute("UPDATE users SET credits=credits+? WHERE user_id=?", (n, uid))
        c.commit()


def refund(uid: int, cost: int):
    if uid != OWNER_ID:
        add_credits(uid, cost)


def balance_text(uid: int) -> str:
    return "♾ безліміт" if uid == OWNER_ID else f"{get_credits(uid)} кредитів"


# ================= Моделі ШІ =================
async def ask_gemini(messages: list[dict], system: str) -> str:
    contents = [{"role": "model" if m["role"] == "assistant" else "user",
                 "parts": [{"text": m["content"]}]} for m in messages]
    r = await gclient.aio.models.generate_content(
        model=TEXT_MODEL, contents=contents,
        config=types.GenerateContentConfig(system_instruction=system))
    return r.text or ""


async def ask_groq(messages: list[dict], system: str) -> str:
    async with http.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        json={"model": GROQ_MODEL, "temperature": 0.7,
              "messages": [{"role": "system", "content": system}, *messages]},
        timeout=aiohttp.ClientTimeout(total=90),
    ) as r:
        data = await r.json()
        if r.status != 200:
            raise RuntimeError(str(data)[:300])
        return data["choices"][0]["message"]["content"]


async def ask_claude(messages: list[dict], system: str) -> str:
    async with http.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01"},
        json={"model": CLAUDE_MODEL, "max_tokens": 1500, "system": system, "messages": messages},
        timeout=aiohttp.ClientTimeout(total=90),
    ) as r:
        data = await r.json()
        if r.status != 200:
            raise RuntimeError(str(data)[:300])
        return "".join(b.get("text", "") for b in data["content"])


def council_members():
    m = [("Gemini", ask_gemini)]
    if GROQ_API_KEY:
        m.append(("Llama", ask_groq))
    if ANTHROPIC_API_KEY:
        m.append(("Claude", ask_claude))
    return m


async def safe(fn, *a):
    try:
        return await fn(*a)
    except Exception as e:
        logging.exception("model error")
        return f"⚠️ не відповів ({e.__class__.__name__})"


COUNCIL_SYS = ("Ти — один з експертів у раді ШІ. Відповідай по суті, точно й чесно. "
               "Мова відповіді — мова питання.")


async def council(question: str) -> dict:
    members = council_members()
    first = await asyncio.gather(*[safe(fn, [{"role": "user", "content": question}], COUNCIL_SYS)
                                   for _, fn in members])
    revised = list(first)
    if len(members) > 1:
        async def rethink(i, fn):
            others = "\n\n".join(f"[{members[j][0]}]: {first[j]}" for j in range(len(members)) if j != i)
            prompt = (f"Питання: {question}\n\nТвоя перша відповідь:\n{first[i]}\n\n"
                      f"Відповіді інших експертів:\n{others}\n\n"
                      "Критично оціни їхні відповіді: з чим згоден, де вони помиляються, "
                      "що пропустив ти. Потім дай свою покращену відповідь.")
            return await safe(fn, [{"role": "user", "content": prompt}], COUNCIL_SYS)
        revised = await asyncio.gather(*[rethink(i, fn) for i, (_, fn) in enumerate(members)])
    debate = "\n\n".join(f"[{n}] перша думка:\n{f}\n\n[{n}] після обговорення:\n{r}"
                         for (n, _), f, r in zip(members, first, revised))
    final = await safe(ask_gemini, [{"role": "user", "content":
        f"Питання: {question}\n\nОбговорення експертів:\n{debate}\n\n"
        "Склади ОДНУ спільну остаточну відповідь, з якою погодилися б усі. "
        "Бери те, що найточніше. Якщо лишились важливі розбіжності — коротко вкажи їх наприкінці."}],
        PERSONA)
    return {"members": [{"name": n, "first": f, "revised": r}
                        for (n, _), f, r in zip(members, first, revised)],
            "final": final}


async def make_image(prompt: str) -> bytes | None:
    r = await gclient.aio.models.generate_content(
        model=IMAGE_MODEL, contents=prompt,
        config=types.GenerateContentConfig(response_modalities=["TEXT", "IMAGE"]))
    for part in r.candidates[0].content.parts:
        if getattr(part, "inline_data", None) and part.inline_data.data:
            return part.inline_data.data
    return None


# ================= Бот =================
def app_button() -> InlineKeyboardMarkup | None:
    if not PUBLIC_URL:
        return None
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=f"🚀 Відкрити {BOT_NAME}", web_app=WebAppInfo(url=PUBLIC_URL))]])


def buy_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{p['title']} — ⭐{p['stars']}", callback_data="buy:" + k)]
        for k, p in PACKS.items()])


async def need_more(msg: Message, kind: str):
    await msg.answer(f"Не вистачає кредитів (потрібно {COSTS[kind]}). Поповніть за ⭐:",
                     reply_markup=buy_keyboard())


@dp.message(CommandStart())
async def start(msg: Message, command: CommandObject | None = None):
    get_credits(msg.from_user.id, msg.from_user.full_name)
    arg = (command.args or "") if command else ""
    if arg.startswith("login_"):
        LOGINS[arg[6:]] = (msg.from_user.id, time.time())
        return await msg.answer(f"✅ Вхід у застосунок {BOT_NAME} підтверджено!\nПовертайся в застосунок — усе вже готово.")
    await msg.answer(
        f"Привіт! Я {BOT_NAME} 🛠\n\n"
        "💬 Пиши будь-яке питання — відповім.\n"
        "🧠 /council питання — рада ШІ: кілька моделей сперечаються й дають спільну відповідь.\n"
        "🎨 /image опис — намалюю картинку.\n"
        "💎 /buy — тарифи, /balance — баланс.\n\n"
        f"Баланс: {balance_text(msg.from_user.id)}. Щодня — {DAILY_FREE} безкоштовних кредитів.",
        reply_markup=app_button())


@dp.message(Command("help"))
async def help_(msg: Message):
    await start(msg)


@dp.message(Command("myid"))
async def myid(msg: Message):
    await msg.answer(f"Ваш Telegram ID: {msg.from_user.id}")


@dp.message(Command("balance"))
async def balance(msg: Message):
    await msg.answer(f"Баланс: {balance_text(msg.from_user.id)}\n"
                     f"Ціни: чат — {COSTS['chat']}, картинка — {COSTS['image']}, рада ШІ — {COSTS['council']}.",
                     reply_markup=buy_keyboard())


@dp.message(Command("buy"))
async def buy(msg: Message):
    await msg.answer("Оберіть пакет:", reply_markup=buy_keyboard())


@dp.message(Command("stats"))
async def stats(msg: Message):
    if msg.from_user.id != OWNER_ID:
        return
    with db() as c:
        users, msgs = c.execute("SELECT COUNT(*), COALESCE(SUM(msgs),0) FROM users").fetchone()
    await msg.answer(f"👥 Користувачів: {users}\n💬 Запитів: {msgs}\n"
                     f"🧠 У раді: {', '.join(n for n, _ in council_members())}")


@dp.callback_query(F.data.startswith("buy:"))
async def buy_cb(cb):
    key = cb.data.split(":", 1)[1]
    p = PACKS[key]
    await bot.send_invoice(cb.from_user.id, title=p["title"],
                           description=f"{p['credits']} кредитів для {BOT_NAME}",
                           payload=key, currency="XTR", provider_token="",
                           prices=[LabeledPrice(label=p["title"], amount=p["stars"])])
    await cb.answer()


@dp.pre_checkout_query()
async def precheck(q: PreCheckoutQuery):
    await q.answer(ok=q.invoice_payload in PACKS)


@dp.message(F.successful_payment)
async def paid(msg: Message):
    p = PACKS.get(msg.successful_payment.invoice_payload)
    if p:
        add_credits(msg.from_user.id, p["credits"])
        await msg.answer(f"Оплату отримано ✅ +{p['credits']} кредитів. Баланс: {balance_text(msg.from_user.id)}")


@dp.message(Command("image"))
async def image_cmd(msg: Message):
    prompt = msg.text.partition(" ")[2].strip()
    if not prompt:
        return await msg.answer("Напишіть опис: /image кіт-космонавт над Києвом")
    uid = msg.from_user.id
    if not charge(uid, COSTS["image"]):
        return await need_more(msg, "image")
    await bot.send_chat_action(msg.chat.id, "upload_photo")
    try:
        data = await make_image(prompt)
        if not data:
            raise RuntimeError("порожня відповідь")
        await msg.answer_photo(BufferedInputFile(data, "image.png"), caption=prompt[:1000])
    except Exception as e:
        logging.exception("image")
        refund(uid, COSTS["image"])
        await msg.answer(f"Не вдалося намалювати: {e}")


@dp.message(Command("council"))
async def council_cmd(msg: Message):
    q = msg.text.partition(" ")[2].strip()
    if not q:
        return await msg.answer("Напишіть питання: /council що краще — оренда чи іпотека?")
    uid = msg.from_user.id
    if not charge(uid, COSTS["council"]):
        return await need_more(msg, "council")
    await msg.answer("🧠 Рада ШІ обговорює... (до хвилини)")
    await bot.send_chat_action(msg.chat.id, "typing")
    res = await council(q)
    names = ", ".join(m["name"] for m in res["members"])
    text = f"🧠 Спільна відповідь ({names}):\n\n{res['final']}"
    for i in range(0, len(text), 4000):
        await msg.answer(text[i:i + 4000])


@dp.message(F.text & ~F.text.startswith("/"))
async def chat(msg: Message):
    uid = msg.from_user.id
    if not charge(uid, COSTS["chat"]):
        return await need_more(msg, "chat")
    hist = history.setdefault(uid, [])
    hist.append({"role": "user", "content": msg.text})
    hist[:] = hist[-16:]
    await bot.send_chat_action(msg.chat.id, "typing")
    try:
        answer = await ask_gemini(hist, PERSONA) or "…"
    except Exception as e:
        logging.exception("chat")
        hist.pop()
        refund(uid, COSTS["chat"])
        return await msg.answer(f"Помилка: {e}")
    hist.append({"role": "assistant", "content": answer})
    for i in range(0, len(answer), 4000):
        await msg.answer(answer[i:i + 4000])


# ================= API для міні-застосунку =================
from webapp import ICON_SVG, INDEX, MANIFEST, SW


async def auth(request) -> tuple[dict, int, str]:
    body = await request.json()
    tok = body.get("token")
    if tok:
        uid = session_user(tok)
        if not uid:
            raise web.HTTPUnauthorized(text="bad token")
        return body, uid, ""
    try:
        data = safe_parse_webapp_init_data(BOT_TOKEN, body.get("initData", ""))
    except Exception:
        raise web.HTTPUnauthorized(text="bad initData")
    u = data.user
    return body, u.id, (u.first_name or "")


def jres(**kw):
    return web.json_response(kw)


async def h_index(request):
    return web.Response(text=INDEX, content_type="text/html")


async def h_me(request):
    body, uid, name = await auth(request)
    get_credits(uid, name)
    return jres(name=name, owner=uid == OWNER_ID, credits=balance_text(uid),
                costs=COSTS, daily=DAILY_FREE,
                packs=[{"id": k, **p} for k, p in PACKS.items()],
                council=[n for n, _ in council_members()])


async def h_chat(request):
    body, uid, _ = await auth(request)
    msgs = [m for m in body.get("messages", []) if m.get("role") in ("user", "assistant")][-16:]
    if not msgs:
        return jres(error="порожнє повідомлення")
    if not charge(uid, COSTS["chat"]):
        return jres(error="no_credits")
    try:
        return jres(answer=await ask_gemini(msgs, PERSONA), credits=balance_text(uid))
    except Exception as e:
        refund(uid, COSTS["chat"])
        return jres(error=str(e)[:300])


async def h_council(request):
    body, uid, _ = await auth(request)
    q = (body.get("question") or "").strip()
    if not q:
        return jres(error="порожнє питання")
    if not charge(uid, COSTS["council"]):
        return jres(error="no_credits")
    res = await council(q)
    return jres(**res, credits=balance_text(uid))


async def h_image(request):
    body, uid, _ = await auth(request)
    prompt = (body.get("prompt") or "").strip()
    if not prompt:
        return jres(error="порожній опис")
    if not charge(uid, COSTS["image"]):
        return jres(error="no_credits")
    try:
        data = await make_image(prompt)
        if not data:
            raise RuntimeError("модель не повернула картинку")
        return jres(image=base64.b64encode(data).decode(), credits=balance_text(uid))
    except Exception as e:
        refund(uid, COSTS["image"])
        return jres(error=str(e)[:300])


async def h_invoice(request):
    body, uid, _ = await auth(request)
    p = PACKS.get(body.get("pack"))
    if not p:
        return jres(error="невідомий пакет")
    link = await bot.create_invoice_link(
        title=p["title"], description=f"{p['credits']} кредитів для {BOT_NAME}",
        payload=body["pack"], currency="XTR", provider_token="",
        prices=[LabeledPrice(label=p["title"], amount=p["stars"])])
    return jres(link=link)


async def h_login_start(request):
    nonce = secrets.token_urlsafe(12)
    return jres(nonce=nonce, link=f"https://t.me/{BOT_USERNAME}?start=login_{nonce}")


async def h_login_check(request):
    body = await request.json()
    hit = LOGINS.get(body.get("nonce", ""))
    if not hit or time.time() - hit[1] > 600:
        return jres(wait=True)
    LOGINS.pop(body["nonce"], None)
    return jres(token=new_session(hit[0]))


async def h_manifest(request):
    return web.Response(text=MANIFEST, content_type="application/manifest+json")


async def h_sw(request):
    return web.Response(text=SW, content_type="application/javascript")


async def h_icon(request):
    if ICON:
        return web.Response(body=ICON, content_type="image/jpeg",
                            headers={"Cache-Control": "public, max-age=86400"})
    return web.Response(text=ICON_SVG, content_type="image/svg+xml")


async def load_bot_info():
    global BOT_USERNAME, ICON
    me = await bot.get_me()
    BOT_USERNAME = me.username
    try:
        photos = await bot.get_user_profile_photos(me.id, limit=1)
        if photos.total_count:
            f = await bot.get_file(photos.photos[0][-1].file_id)
            ICON = (await bot.download_file(f.file_path)).read()
    except Exception:
        logging.exception("icon")


async def start_web():
    app = web.Application(client_max_size=2 * 1024 * 1024)
    app.add_routes([
        web.get("/", h_index),
        web.post("/api/me", h_me),
        web.post("/api/chat", h_chat),
        web.post("/api/council", h_council),
        web.post("/api/image", h_image),
        web.post("/api/invoice", h_invoice),
        web.post("/api/login_start", h_login_start),
        web.post("/api/login_check", h_login_check),
        web.get("/manifest.webmanifest", h_manifest),
        web.get("/sw.js", h_sw),
        web.get("/icon.png", h_icon),
    ])
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()
    logging.info("Web on port %s, public %s", PORT, PUBLIC_URL or "(none)")


async def setup_profile():
    try:
        await bot.set_my_name(BOT_NAME)
        await bot.set_my_short_description(f"{BOT_NAME} — твій особистий ШІ на всі випадки.")
        await bot.set_my_description(
            f"Привіт! Я {BOT_NAME} 🛠\n"
            "Відповідаю на будь-які питання, малюю картинки, а в «Раді ШІ» кілька моделей "
            "сперечаються й дають тобі одну спільну відповідь.\nНатисни «Почати»!")
        await bot.set_my_commands([
            BotCommand(command="start", description="Почати"),
            BotCommand(command="council", description="Рада ШІ"),
            BotCommand(command="image", description="Намалювати картинку"),
            BotCommand(command="balance", description="Баланс і ціни"),
            BotCommand(command="buy", description="Поповнити"),
        ])
        if PUBLIC_URL:
            await bot.set_chat_menu_button(
                menu_button=MenuButtonWebApp(text=BOT_NAME, web_app=WebAppInfo(url=PUBLIC_URL)))
    except Exception:
        logging.exception("profile setup")


async def main():
    global http
    db_init()
    http = aiohttp.ClientSession()
    await load_bot_info()
    await start_web()
    await setup_profile()
    logging.info("Bot started: %s | DB %s | council: %s", BOT_NAME, DB_PATH,
                 [n for n, _ in council_members()])
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
