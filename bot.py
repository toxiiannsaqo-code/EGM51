import asyncio
import logging
from typing import Dict, Set
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums.parse_mode import ParseMode
import os

BOT_TOKEN = os.getenv("8719372234:AAFr7b7d81JLiAUog7Y7iPsCg0rsVZ0tJEQ")

if not BOT_TOKEN:
    print("❌ ОШИБКА: BOT_TOKEN не найден!")
    exit(1)

logging.basicConfig(level=logging.INFO)

STUDENTS_LIST = [
    "Петросян Арам",
    "Степанян Нарек",
    "Тохян Саргис",
    "Григорян Тарон",
    "Мелконян Зограб",
    "Бадалян Арман",
    "Мкртчян Тигран",
    "Адамян Слава",
    "Петросян Артур",
    "Арутюнян Сейран",
    "Ованисян Овик",
    "Согомонян Гагик",
    "Хачатрян Эдик",
    "Геворгян Артём",
    "Арутюнян Грант"
]

attendance_data: Dict[int, set] = {}

def get_keyboard():
    buttons = []
    row = []
    for i, s in enumerate(STUDENTS_LIST, 1):
        row.append(KeyboardButton(text=s))
        if i % 2 == 0:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([KeyboardButton(text="✅ ГОТОВО")])
    buttons.append([KeyboardButton(text="🔄 СБРОС")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(msg: types.Message):
    attendance_data[msg.chat.id] = set()
    await msg.answer(
        "📋 *БАРИ ГАЛУСТ!*\n\n"
        "👇 Нажимай на имена учеников\n"
        "Когда закончишь — нажми *✅ ГОТОВО*\n\n"
        f"👥 *Всего учеников:* {len(STUDENTS_LIST)}",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=get_keyboard()
    )

@dp.message(F.text.in_(STUDENTS_LIST))
async def click(msg: types.Message):
    cid = msg.chat.id
    name = msg.text
    if cid not in attendance_data:
        attendance_data[cid] = set()
    if name in attendance_data[cid]:
        attendance_data[cid].remove(name)
    else:
        attendance_data[cid].add(name)

@dp.message(F.text == "✅ ГОТОВО")
async def done(msg: types.Message):
    cid = msg.chat.id
    present = attendance_data.get(cid, set())
    
    present_list = [f"✅ {s}" for s in STUDENTS_LIST if s in present]
    absent_list = [f"❌ {s}" for s in STUDENTS_LIST if s not in present]
    
    text = "📊 *ԱՐԴՅՈՒՆՔ* 📊\n━━━━━━━━━━━━━━━━━━\n\n"
    
    if present_list:
        text += f"✅ *ՆԵՐԿԱՆԵՐ* ({len(present_list)}):\n" + "\n".join(present_list)
    else:
        text += "✅ *ՆԵՐԿԱՆԵՐ* (0):\nՈչ ոք\n"
    
    if absent_list:
        text += f"\n\n❌ *ԲԱՑԱԿԱՅՈՂՆԵՐ* ({len(absent_list)}):\n" + "\n".join(absent_list)
    else:
        text += f"\n\n❌ *ԲԱՑԱԿԱՅՈՂՆԵՐ* (0):\nԲՈԼՈՐԸ ՆԵՐԿԱ 🎉\n"
    
    await msg.answer(text, parse_mode=ParseMode.MARKDOWN, reply_markup=get_keyboard())

@dp.message(F.text == "🔄 СБРОС")
async def reset(msg: types.Message):
    attendance_data[msg.chat.id] = set()
    await msg.answer("🔄 *ВСЕ СБРОШЕНО!*", parse_mode=ParseMode.MARKDOWN, reply_markup=get_keyboard())

@dp.message(Command("help"))
async def cmd_help(msg: types.Message):
    await msg.answer(
        "📚 *КОМАНДЫ:*\n/start - начать\n/help - помощь\n/stats - статистика",
        parse_mode=ParseMode.MARKDOWN
    )

@dp.message(Command("stats"))
async def cmd_stats(msg: types.Message):
    cid = msg.chat.id
    count = len(attendance_data.get(cid, set()))
    await msg.answer(
        f"📊 *СТАТИСТИКА:*\n✅ Присутствуют: {count}\n❌ Отсутствуют: {len(STUDENTS_LIST)-count}",
        parse_mode=ParseMode.MARKDOWN
    )

async def main():
    print("🚀 Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
