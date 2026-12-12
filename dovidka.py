"""Довідник — перевірка за відкритими джерелами."""
import asyncio
import datetime as dt
import json
import logging
import os
import re
import time
from dataclasses import dataclass, field
from html import escape

from aiogram.filters import Command, CommandObject
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

log = logging.getLogger("dovidka")
UA = "Mozilla/5.0 (X11; Linux x86_64) Pomagator/1.0"

TTL = 7 * 86400
LIMIT = int(os.getenv("DOV_IDKA_LIMIT", "20"))
MIN_TSINA = 2
TSINA = {"kanal": 1, "zlyvy": 1, "reiestratsii": 1, "nik": 1, "kod": 1, "tablichka": 2}
TYPY = {"phone": "номер телефону", "email": "email", "plate": "номер авто",
        "edrpou": "ЄДРПОУ", "username": "нікнейм"}

_z: dict = {}


class BrakuieKredytiv(Exception):
    def __init__(self, tsina: int):
        self.tsina = tsina


def pidkliuchyty(dp, *, db, charge, refund, owner_id, packs, http) -> None:
    _z.update(db=db, charge=charge, refund=refund, owner=owner_id, packs=packs, http=http)
    _skhema()
    dp.message.register(cmd_dovidka, Command("dovidka"))
    dp.message.register(cmd_vymknuty, Command("dzherela_off"))
    dp.message.register(cmd_uvimknuty, Command("dzherela_on"))
    dp.message.register(cmd_tsyfry, Command("dovidka_stats"))


def _skhema() -> None:
    with _z["db"]() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS dovidka_cache (
            typ TEXT NOT NULL, zapyt TEXT NOT NULL, dani TEXT NOT NULL,
            at TEXT NOT NULL DEFAULT (datetime('now')),
            PRIMARY KEY (typ, zapyt));
        CREATE TABLE IF NOT EXISTS dovidka_log (
            uid INTEGER NOT NULL, at TEXT NOT NULL DEFAULT (datetime('now')));
        CREATE INDEX IF NOT EXISTS idx_dovidka_log ON dovidka_log(uid, at);
        CREATE TABLE IF NOT EXISTS dovidka_off (dzherelo TEXT PRIMARY KEY);
        """)
        c.commit()


def _zkachuvaty(typ: str, zapyt: str):
    with _z["db"]() as c:
        row = c.execute("SELECT dani, at FROM dovidka_cache WHERE typ=? AND zapyt=?",
                        (typ, zapyt)).fetchone()
    if not row:
        return None
    stamp = dt.datetime.strptime(row[1], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    if time.time() - stamp.timestamp() > TTL:
        return None
    return [Zapys(**r) for r in json.loads(row[0])]


def _zberehty(typ: str, zapyt: str, rez) -> None:
    with _z["db"]() as c:
        c.execute("INSERT OR REPLACE INTO dovidka_cache (typ,zapyt,dani) VALUES (?,?,?)",
                  (typ, zapyt, json.dumps([r.__dict__ for r in rez])))
        c.commit()


def _za_dobu(uid: int) -> int:
    with _z["db"]() as c:
        return c.execute(
            "SELECT count(*) FROM dovidka_log WHERE uid=? AND at > datetime('now','-1 day')",
            (uid,)).fetchone()[0]


def _vidmitka(uid: int) -> None:
    with _z["db"]() as c:
        c.execute("INSERT INTO dovidka_log (uid) VALUES (?)", (uid,))
        c.commit()


def _vymkneni() -> set:
    with _z["db"]() as c:
        return {r[0] for r in c.execute("SELECT dzherelo FROM dovidka_off")}


@dataclass
class Zapys:
    dzherelo: str
    nazva: str
    polia: dict = field(default_factory=dict)
    posylannia: str = ""


class Dzherelo:
    imia = ""
    typy: set = set()

    async def vziaty(self, zapyt: str):
        raise NotImplementedError


DZHERELLA: dict = {}


def _reiestr(d: Dzherelo) -> Dzherelo:
    for t in d.typy:
        DZHERELLA.setdefault(t, []).append(d)
    return d


def rozpiznaty(zapyt: str):
    zapyt = zapyt.strip()
    tsyfry = re.sub(r"[\s\-()]", "", zapyt)
    if re.fullmatch(r"\+?\d{10,15}", tsyfry):
        return "phone"
    if re.fullmatch(r"[\w.+-]+@[\w-]+\.[\w.]{2,}", zapyt):
        return "email"
    if re.fullmatch(r"[A-ZА-ЯІЇЄ]{2}\d{4}[A-ZА-ЯІЇЄ]{2}", zapyt.upper()):
        return "plate"
    if re.fullmatch(r"\d{8,10}", zapyt):
        return "edrpou"
    if re.fullmatch(r"@?\w{5,32}", zapyt):
        return "username"
    return None


class Kanal(Dzherelo):
    imia, typy = "kanal", {"phone"}

    async def vziaty(self, zapyt):
        k = os.getenv("NUMVERIFY_KEY", "")
        if not k:
            return []
        async with _z["http"].get("http://apilayer.net/api/validate",
                                  params={"access_key": k, "number": zapyt}, timeout=12) as r:
            if r.status != 200:
                return []
            d = await r.json(content_type=None)
        if not d.get("valid"):
            return []
        return [Zapys(self.imia, "Довідка по номеру", {
            "Країна": d.get("country_name") or "—",
            "Оператор": d.get("carrier") or "—",
            "Тип лінії": d.get("line_type") or "—"})]


class Zlyvy(Dzherelo):
    imia, typy = "zlyvy", {"email"}

    async def vziaty(self, zapyt):
        k = os.getenv("HIBP_KEY", "")
        if not k:
            return []
        async with _z["http"].get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{zapyt}",
                                  params={"truncateResponse": "false"},
                                  headers={"hibp-api-key": k, "user-agent": UA}, timeout=12) as r:
            if r.status == 404:
                return [Zapys(self.imia, "Злитів не знайдено")]
            if r.status != 200:
                return []
            d = await r.json(content_type=None)
        return [Zapys(self.imia, f"Злиті бази: {len(d)}", {
            str(i): f"{b['Name']} · {b['BreachDate']}" for i, b in enumerate(d[:10], 1)})]


class Reiestratsii(Dzherelo):
    imia, typy = "reiestratsii", {"email"}

    async def vziaty(self, zapyt):
        try:
            p = await asyncio.create_subprocess_exec(
                "holehe", "--only-used", "--no-color", zapyt,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        except FileNotFoundError:
            log.warning("holehe відсутній")
            return []
        try:
            out, _ = await asyncio.wait_for(p.communicate(), timeout=25)
        except asyncio.TimeoutError:
            p.kill()
            return []
        hity = [l.split("[+]", 1)[1].strip()
                for l in out.decode(errors="ignore").splitlines() if "[+]" in l]
        if not hity:
            return []
        return [Zapys(self.imia, f"Реєстрації: {len(hity)}", {"Сервіси": ", ".join(hity[:25])})]


class Nik(Dzherelo):
    imia, typy = "nik", {"username"}

    async def vziaty(self, zapyt):
        u = zapyt.lstrip("@")
        async with _z["http"].get(f"https://t.me/{u}", headers={"user-agent": UA}, timeout=12) as r:
            if r.status != 200:
                return []
            html = await r.text()
        t = re.search(r'<meta property="og:title" content="([^"]*)"', html)
        if not t:
            return []
        e = re.search(r'tgme_page_extra">([^<]*)<', html)
        o = re.search(r'<meta property="og:description" content="([^"]*)"', html)
        return [Zapys(self.imia, "Публічний профіль Telegram", {
            "Назва": escape(t.group(1)),
            "Підписники": escape(e.group(1)) if e else "—",
            "Опис": escape(o.group(1))[:200] if o else "—"}, f"https://t.me/{u}")]


class Kod(Dzherelo):
    imia, typy = "kod", {"edrpou"}

    async def vziaty(self, zapyt):
        k = os.getenv("OPENDATABOT_KEY", "")
        if not k:
            return []
        async with _z["http"].get(f"https://opendatabot.com/api/v3/company/{zapyt}",
                                  params={"apiKey": k}, timeout=12) as r:
            if r.status != 200:
                return []
            d = await r.json(content_type=None)
        c = (d or {}).get("data") or {}
        if not c:
            return []
        return [Zapys(self.imia, "Реєстраційні дані", {
            "Назва": escape(c.get("name") or "—"),
            "Код": escape(c.get("code") or zapyt),
            "Стан": escape(c.get("status") or "—"),
            "Адреса": escape(c.get("location") or "—")},
            f"https://opendatabot.com/company/{zapyt}")]


class Tablichka(Dzherelo):
    imia, typy = "tablichka", {"plate"}

    async def vziaty(self, zapyt):
        k = os.getenv("BAZAGAI_KEY", "")
        if not k:
            return []
        async with _z["http"].get(f"https://baza-gai.com.ua/nomer/{zapyt.upper()}",
                                  params={"apikey": k}, timeout=12) as r:
            if r.status != 200:
                return []
            d = await r.json(content_type=None)
        if not d.get("vendor"):
            return []
        return [Zapys(self.imia, "Дані по авто", {
            "Марка": escape(str(d.get("vendor"))),
            "Модель": escape(str(d.get("model") or "—")),
            "Рік": escape(str(d.get("model_year") or "—")),
            "Колір": escape(str(d.get("color") or "—"))})]


for _d in (Kanal(), Zlyvy(), Reiestratsii(), Nik(), Kod(), Tablichka()):
    _reiestr(_d)


async def perevirka(uid: int, zapyt: str):
    zapyt = zapyt.strip()
    typ = rozpiznaty(zapyt)
    if not typ:
        raise ValueError("Не розпізнав тип. Дай телефон, email, нік, номер авто або ЄДРПОУ.")

    if (hotove := _zkachuvaty(typ, zapyt)) is not None:
        return hotove, 0, True

    if uid != _z["owner"] and _za_dobu(uid) >= LIMIT:
        raise PermissionError(f"Добовий ліміт {LIMIT} запитів вичерпано.")

    aktyvni = [d for d in DZHERELLA.get(typ, []) if d.imia not in _vymkneni()]
    if not aktyvni:
        raise LookupError("Для цього типу джерела не налаштовані.")

    tsina = max(MIN_TSINA, sum(TSINA.get(d.imia, 1) for d in aktyvni))
    if not _z["charge"](uid, tsina):
        raise BrakuieKredytiv(tsina)

    rez = []
    for d in aktyvni:
        try:
            rez += await asyncio.wait_for(d.vziaty(zapyt), timeout=30)
        except Exception:
            log.exception("dzherelo %s", d.imia)

    if not rez:
        _z["refund"](uid, tsina)
        return [], tsina, False

    _zberehty(typ, zapyt, rez)
    _vidmitka(uid)
    return rez, tsina, False


def zvit_html(zapyt: str, rez, tsina: int, zkeshu: bool) -> str:
    out = [f"🔎 <b>{escape(zapyt)}</b> — {TYPY.get(rozpiznaty(zapyt), '')}"]
    if zkeshu:
        out.append("<i>з кешу, безкоштовно</i>")
    for r in rez:
        blok = [f"\n<b>{escape(r.nazva)}</b>  <i>[{escape(r.dzherelo)}]</i>"]
        blok += [f"{escape(k)}: {escape(v)}" for k, v in r.polia.items()]
        if r.posylannia:
            blok.append(f'<a href="{escape(r.posylannia)}">відкрити</a>')
        out.append("\n".join(blok))
    out.append("\n<i>Дані з відкритих джерел, можуть бути застарілі.</i>")
    if tsina:
        out.append(f"<i>Списано {tsina} кредитів.</i>")
    return "\n".join(out)


def zvit_text(zapyt: str, rez) -> str:
    lines = [f"{zapyt} — {TYPY.get(rozpiznaty(zapyt), '')}"]
    for r in rez:
        lines.append(f"\n{r.nazva} [{r.dzherelo}]")
        lines += [f"{k}: {v}" for k, v in r.polia.items()]
        if r.posylannia:
            lines.append(r.posylannia)
    lines.append("\nДані з відкритих джерел, можуть бути застарілі.")
    return "\n".join(lines)


def _kvitis() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{p['title']} — ⭐{p['stars']}", callback_data="buy:" + k)]
        for k, p in _z["packs"].items()])


async def obrobyty(msg: Message, zapyt: str) -> None:
    uid = msg.from_user.id
    try:
        rez, tsina, zkeshu = await perevirka(uid, zapyt)
    except BrakuieKredytiv as e:
        return await msg.answer(f"Треба {e.tsina} кредитів. Поповніть за ⭐:", reply_markup=_kvitis())
    except (ValueError, PermissionError, LookupError) as e:
        return await msg.answer(str(e))

    if not rez:
        return await msg.answer("Нічого не знайдено в доступних джерелах.")

    await msg.bot.send_chat_action(msg.chat.id, "typing")
    text = zvit_html(zapyt, rez, tsina, zkeshu)
    for i in range(0, len(text), 4000):
        await msg.answer(text[i:i + 4000], parse_mode="HTML", disable_web_page_preview=True)


async def cmd_dovidka(msg: Message, command: CommandObject) -> None:
    zapyt = (command.args or "").strip()
    if not zapyt:
        return await msg.answer(
            "Формат: <code>/dovidka +380...</code>\n"
            "Приймаю телефон, email, нік, номер авто, ЄДРПОУ.", parse_mode="HTML")
    await obrobyty(msg, zapyt)


async def cmd_vymknuty(msg: Message, command: CommandObject) -> None:
    if msg.from_user.id != _z["owner"]:
        return
    n = (command.args or "").strip()
    if not n:
        return await msg.answer("Джерела: " + ", ".join(TSINA))
    with _z["db"]() as c:
        c.execute("INSERT OR IGNORE INTO dovidka_off VALUES (?)", (n,))
        c.commit()
    await msg.answer(f"Вимкнено: {n}")


async def cmd_uvimknuty(msg: Message, command: CommandObject) -> None:
    if msg.from_user.id != _z["owner"]:
        return
    n = (command.args or "").strip()
    with _z["db"]() as c:
        c.execute("DELETE FROM dovidka_off WHERE dzherelo=?", (n,))
        c.commit()
    await msg.answer(f"Увімкнено: {n}")


async def cmd_tsyfry(msg: Message) -> None:
    if msg.from_user.id != _z["owner"]:
        return
    with _z["db"]() as c:
        za_dobu = c.execute("SELECT count(*) FROM dovidka_log "
                            "WHERE at > datetime('now','-1 day')").fetchone()[0]
        v_cache = c.execute("SELECT count(*) FROM dovidka_cache").fetchone()[0]
    await msg.answer(f"Запитів за добу: {za_dobu}\nУ кеші: {v_cache}\n"
                     f"Вимкнено: {', '.join(_vymkneni()) or '—'}")
