"""
Помагатор — особистий ШІ-асистент у Telegram.
Працює на Google Gemini. Чат + картинки.
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, BufferedInputFile, BotCommand
from google import genai
from google.genai import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

BOT_NAME = os.getenv("BOT_NAME", "Помагатор")
PERSONA = os.getenv("PERSONA",
    f"Тебе звати {BOT_NAME} — особистий розумний асистент. "
    "Ти дружній, кмітливий і допомагаєш з будь-яким питанням. "
    "Відповідай мовою користувача, стисло й по суті.")

TEXT_MODEL = os.getenv("TEXT_MODEL", "gemini-3.8-flash")
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gemini-3.1-flash-image")
MAX_HISTORY = 16

logging.basicConfig(level=logging.INFO)
client = genai.Client(api_key=GEMINI_API_KEY)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
history: dict[int, list[dict]] = {}


@dp.message(CommandStart())
async def start(msg: Message):
    await msg.answer(
        f"Привіт! Я {BOT_NAME} 🛠\n\n"
        "💬 Просто напиши мені — відповім на будь-що.\n"
        "🖼 /image опис — намалюю картинку.\n\n"
        "Запитуй що завгодно!"
    )


@dp.message(Command("help"))
async def help_(msg: Message):
    await msg.answer(f"Я {BOT_NAME}. Пиши текст — відповім. /image опис — намалюю картинку.")


@dp.message(Command("image"))
async def image(msg: Message):
    prompt = msg.text.partition(" ")[2].strip()
    if not prompt:
        return await msg.answer("Напишіть опис: /image кіт-космонавт над Києвом")
    await bot.send_chat_action(msg.chat.id, "upload_photo")
    try:
        resp = await client.aio.models.generate_content(
            model=IMAGE_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(response_modalities=["TEXT", "IMAGE"]),
        )
        sent = False
        for part in resp.candidates[0].content.parts:
            if getattr(part, "inline_data", None) and part.inline_data.data:
                await msg.answer_photo(
                    BufferedInputFile(part.inline_data.data, "image.png"),
                    caption=prompt[:1000])
                sent = True
        if not sent:
            await msg.answer("Не вдалося згенерувати картинку (можливо, ліміт безкоштовного тарифу).")
    except Exception as e:
        logging.exception("image")
        await msg.answer(f"Помилка генерації картинки: {e}")


@dp.message(F.text)
async def chat(msg: Message):
    uid = msg.from_user.id
    hist = history.setdefault(uid, [])
    hist.append({"role": "user", "parts": [{"text": msg.text}]})
    hist[:] = hist[-MAX_HISTORY:]

    await bot.send_chat_action(msg.chat.id, "typing")
    try:
        resp = await client.aio.models.generate_content(
            model=TEXT_MODEL,
            contents=hist,
            config=types.GenerateContentConfig(system_instruction=PERSONA),
        )
        answer = resp.text or "…"
    except Exception as e:
        logging.exception("chat")
        hist.pop()
        return await msg.answer(f"Помилка: {e}")

    hist.append({"role": "model", "parts": [{"text": answer}]})
    for i in range(0, len(answer), 4000):
        await msg.answer(answer[i:i + 4000])


async def setup_profile():
    try:
        await bot.set_my_name(BOT_NAME)
        await bot.set_my_short_description(f"{BOT_NAME} — твій особистий помічник на всі випадки.")
        await bot.set_my_description(
            f"Привіт! Я {BOT_NAME} 🛠\n"
            "Відповім на будь-яке питання, підкажу, поясню й намалюю картинку.\n"
            "Натисни «Почати» і пиши!")
        await bot.set_my_commands([
            BotCommand(command="start", description="Почати"),
            BotCommand(command="image", description="Намалювати картинку"),
            BotCommand(command="help", description="Допомога"),
        ])
    except Exception:
        logging.exception("profile setup")


async def main():
    logging.info("Bot started: %s", BOT_NAME)
    await setup_profile()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
