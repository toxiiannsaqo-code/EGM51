import asyncio
import logging
from typing import Dict, Set

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums.parse_mode import ParseMode

# ================== ԿԱՐԳԱՎՈՐՈՒՄ ==================
BOT_TOKEN = "8719372234:AAFr7b7d81JLiAUog7Y7iPsCg0rsVZ0tJEQ"  # Փոխարինել ձեր token-ով

logging.basicConfig(level=logging.INFO)

# ================== ԱՇԱԿԵՐՏՆԵՐԻ ՑՈՒՑԱԿ ==================
STUDENTS_LIST = [
    "Պետրոսյան Արամ",
    "Ստեփանյան Նարեկ",
    "Թոխյան Սարգիս",
    "Գրիգորյան Տարոն",
    "Մելքոնյան Զոհրաբ",
    "Բադալյան Արման",
    "Մկրտչյան Տիգրան",
    "Ադամյան Սլավա",
    "Պետրոսյան Արթուր",
    "Հարությունյան Սեյրան",
    "Հովհաննիսյան Հովիկ",
    "Սողոմոնյան Գագիկ",
    "Խաչատրյան Էդիկ",
    "Գևորգյան Արտյոմ",
    "Հարությունյան Հրանտ"
]

# ================== ՏՎՅԱԼՆԵՐԻ ՊԱՀԵՍՏ ==================
attendance_data: Dict[int, Set[str]] = {}


# ================== ՍՏՈՒԳԱՆՇԱՆՆԵՐ ==================
def get_students_keyboard() -> ReplyKeyboardMarkup:
    """Ստեղծում է ստեղնաշար աշակերտների ցուցակով (3-ական շարքում)"""
    buttons = []
    row = []

    for i, student in enumerate(STUDENTS_LIST, 1):
        row.append(KeyboardButton(text=student))
        if i % 3 == 0:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    buttons.append([KeyboardButton(text="✅ ԱՎԱՐՏ")])
    buttons.append([KeyboardButton(text="🔄 ՋՆՋԵԼ ԱՄԵՆ ԻՆՉ")])

    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=False
    )


# ================== ԲՈՏԻ ՄԻՋԱԴՐՈՒՄՆԵՐ ==================
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """/start հրամանի մշակիչ"""
    chat_id = message.chat.id
    attendance_data[chat_id] = set()

    await message.answer(
        "📋 *ԲԱՐԻ ԳԱԼՈՒՍՏ ՀԱՋՈԽՈՒԹՅԱՆ ՀԱՄԱԿԱՐԳ!*\n\n"
        "👇 *Սեղմեք աշակերտների անունների վրա՝ ներկաները նշելու համար:*\n"
        "Ավարտելուց հետո սեղմեք *«✅ ԱՎԱՐՏ»* կոճակը։\n\n"
        f"📊 *Ընդամենը աշակերտների քանակը:* {len(STUDENTS_LIST)}",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=get_students_keyboard()
    )


@dp.message(F.text.in_(STUDENTS_LIST))
async def handle_student_selection(message: types.Message):
    """Աշակերտի անվան վրա սեղմելու մշակիչ - առանց հաղորդագրության"""
    chat_id = message.chat.id
    student_name = message.text

    if chat_id not in attendance_data:
        attendance_data[chat_id] = set()

    if student_name in attendance_data[chat_id]:
        attendance_data[chat_id].remove(student_name)
    else:
        attendance_data[chat_id].add(student_name)

    # Ոչ մի հաղորդագրություն չենք ուղարկում, միայն թարմացնում ենք տվյալները


@dp.message(F.text == "✅ ԱՎԱՐՏ")
async def handle_done(message: types.Message):
    """Ավարտի կոճակի մշակիչ - ցույց է տալիս ներկաներին և բացակայողներին"""
    chat_id = message.chat.id
    present_students = attendance_data.get(chat_id, set())

    present_count = len(present_students)
    absent_count = len(STUDENTS_LIST) - present_count
    attendance_percent = (present_count / len(STUDENTS_LIST)) * 100 if STUDENTS_LIST else 0

    present_list = []
    absent_list = []

    for student in STUDENTS_LIST:
        if student in present_students:
            present_list.append(f"✅ {student}")
        else:
            absent_list.append(f"❌ {student}")

    result_message = (
        "📊 *ՀԱՋՈԽՈՒԹՅԱՆ ԱՐԴՅՈՒՆՔՆԵՐ* 📊\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    if present_list:
        result_message += f"✅ *ՆԵՐԿԱՆԵՐ* ({present_count}):\n"
        result_message += "\n".join(present_list)
    else:
        result_message += "✅ *ՆԵՐԿԱՆԵՐ* (0):\n┈ Ոչ ոք չկա\n"

    if absent_list:
        result_message += f"\n\n❌ *ԲԱՑԱԿԱՅՈՂՆԵՐ* ({absent_count}):\n"
        result_message += "\n".join(absent_list)
    else:
        result_message += f"\n\n❌ *ԲԱՑԱԿԱՅՈՂՆԵՐ* (0):\n┈ Բոլորը ներկա են! 🎉\n"

    result_message += (
        f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📈 *Հաճախելիություն:* {attendance_percent:.1f}%\n"
        f"👥 *Ընդամենը աշակերտներ:* {len(STUDENTS_LIST)}"
    )

    await message.answer(
        result_message,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=get_students_keyboard()
    )


@dp.message(F.text == "🔄 ՋՆՋԵԼ ԱՄԵՆ ԻՆՉ")
async def handle_reset(message: types.Message):
    """Ջնջել ամեն ինչ կոճակի մշակիչ"""
    chat_id = message.chat.id
    attendance_data[chat_id] = set()

    await message.answer(
        "🔄 *ԲՈԼՈՐ ՆՇՈՒՄՆԵՐԸ ՋՆՋՎԵԼ ԵՆ!*\n\n"
        "Այժմ կարող եք նորից նշել ներկա աշակերտներին։",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=get_students_keyboard()
    )


@dp.message(Command("stats"))
async def cmd_stats(message: types.Message):
    """/stats հրամանի մշակիչ"""
    chat_id = message.chat.id
    present_students = attendance_data.get(chat_id, set())

    present_count = len(present_students)
    absent_count = len(STUDENTS_LIST) - present_count

    await message.answer(
        f"📊 *ԸՆԹԱՑԻԿ ՎԻՃԱԿԱԳՐՈՒԹՅՈՒՆ:*\n\n"
        f"✅ Ներկաներ: {present_count}\n"
        f"❌ Բացակայողներ: {absent_count}\n"
        f"📈 Հաճախելիություն: {(present_count / len(STUDENTS_LIST)) * 100:.1f}%",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=get_students_keyboard()
    )


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """/help հրամանի մշակիչ"""
    help_text = (
        "📚 *ՕԳՏԱԳՈՐԾՄԱՆ ՀՐԱՀԱՆԳՆԵՐ*\n\n"
        "🔹 */start* — սկսել հաճախելիության նշումը\n"
        "🔹 *Աշակերտի անվան վրա սեղմել* — նշել/հանել նշումը (առանց հաղորդագրության)\n"
        "🔹 *✅ ԱՎԱՐՏ* — ցույց տալ ներկաների և բացակայողների ցուցակը\n"
        "🔹 *🔄 ՋՆՋԵԼ ԱՄԵՆ ԻՆՉ* — ջնջել բոլոր նշումները\n"
        "🔹 */stats* — ցույց տալ ընթացիկ վիճակագրությունը\n"
        "🔹 */help* — ցույց տալ այս օգնությունը\n\n"
        f"👥 *Ընդամենը աշակերտներ:* {len(STUDENTS_LIST)}"
    )

    await message.answer(help_text, parse_mode=ParseMode.MARKDOWN)


# ================== ԲՈՏԻ ԳՈՐԾԱՐԿՈՒՄ ==================
async def main():
    """Բոտի գործարկման հիմնական ֆունկցիա"""
    print("🚀 Բոտը գործարկվում է...")
    print(f"📋 Բեռնված աշակերտներ: {len(STUDENTS_LIST)}")
    print("✅ Բոտը պատրաստ է աշխատելու:")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
