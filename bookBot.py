from aiogram import Bot, Dispatcher, types
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
import asyncio

TOKEN = "8521576931:AAENvvdUTVe9wP614il03VN4aqjS4bUAQSk"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- Questions and answer options ---
QUESTIONS = [
    ("1️⃣ Скільки тобі років?", ["6-8", "9-11", "12-14", "15+"]),
    ("2️⃣ Які книги тобі найбільше подобаються?", ["Загадкові", "Смішні", "Пригоди", "Магія", "Фантастичні", "Про дружбу", "Реалістичні"]),
    ("3️⃣ Який настрій книги ти хочеш?", ["Веселий", "Таємничий", "Напружений", "Фантастичний", "Спокійний"]),
    ("4️⃣ Хочеш, щоб у книзі було багато пригод?", ["Так", "Трохи", "Ні"]),
    ("5️⃣ Подобаються історії з магією?", ["Так", "Іноді", "Ні"]),
    ("6️⃣ Хто тобі більше подобається серед героїв?", ["Звичайна дитина", "Чарівник", "Детектив", "Кумедний герой", "Супергерой"]),
    ("7️⃣ Хто твій улюблений тип персонажів?", ["Команда друзів", "Один герой", "Тварини-герої", "Чарівні істоти"]),
    ("8️⃣ Де має відбуватися історія?", ["Реальний світ", "Магічний світ", "Школа", "Майбутнє", "Подорожі"]),
    ("9️⃣ Більше подобається багато дії чи описів?", ["Багато дії", "І те й те", "Більше описів"]),
    ("🔟 Від чийого імені хочеш, щоб велася історія?", ["Від автора", "Від героя"])
]

# --- Recommendations ---
RECOMMENDATIONS = {
    "фентезі": [
        ("Летючий корабель", "https://book-ye.com.ua/catalog/dytyacha-proza/letuchyj-korabel-vydavnytstvo-kyyiv/"),
        ("Часодії", "https://www.yakaboo.ua/chasodiji.html")
    ],
    "пригоди": [
        ("Джури козака Швайки", "https://book-ye.com.ua/catalog/prygody/dzhury-kozaka-shvajky/"),
        ("Таємниця козацького скарбу", "https://www.yakaboo.ua/tajemnicja-kozac-kogo-skarbu.html")
    ],
    "детектив": [
        ("Русалонька із 7-В", "https://book-ye.com.ua/catalog/dytyachi-detektivy/rusalonka-iz-7-v/"),
        ("Детективи в Арт-школі", "https://www.yakaboo.ua/detektivi-v-art-shkoli.html")
    ],
    "гумор": [
        ("36 і 6 котів", "https://yakaboo.ua/36-i-6-kotiv.html"),
        ("Мій тато — пахан", "https://book-ye.com.ua/catalog/dytyachi-gumorysty/maj-tato-pahan/")
    ],
    "фантастика": [
        ("Кіборги. Початок", "https://book-ye.com.ua/catalog/suchasna-proza/kiborgy-pochatok/"),
        ("Мандрівка часу", "https://www.yakaboo.ua/mandrivka-chasu.html")
    ],
    "дружба": [
        ("Школа чарівних звірят", "https://yakaboo.ua/shkola-charivnih-zvirjat.html"),
        ("Крута компанія", "https://book-ye.com.ua/catalog/tvory-dlya-ditej/kruta-kompaniya/")
    ],
    "реалізм": [
        ("Не такий", "https://book-ye.com.ua/catalog/suchasna-ukrainska/dytyacha-literatura/ne-takyj/"),
        ("Свинка Чарлі", "https://yakaboo.ua/svinka-charli.html")
    ]
}

# --- User state ---
user_data = {}


def make_keyboard(options):
    """Generate reply keyboard for given options."""
    kb = [[KeyboardButton(text=opt)] for opt in options]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True, one_time_keyboard=True)


def detect_genre(ans):
    score = {"фентезі": 0, "пригоди": 0, "детектив": 0, "гумор": 0, "фантастика": 0, "дружба": 0, "реалізм": 0}
    if "Магія" in ans[1]: score["фентезі"] += 3
    if "Пригоди" in ans[1]: score["пригоди"] += 3
    if "Загадкові" in ans[1]: score["детектив"] += 3
    if "Смішні" in ans[1]: score["гумор"] += 3
    if "Фантастичні" in ans[1]: score["фантастика"] += 3
    if "Про дружбу" in ans[1]: score["дружба"] += 3
    if "Реалістичні" in ans[1]: score["реалізм"] += 3
    if ans[3] == "Так": score["пригоди"] += 2
    if ans[4] == "Так": score["фентезі"] += 2
    if ans[5] == "Детектив": score["детектив"] += 2
    if ans[7] == "Магічний світ": score["фентезі"] += 2
    if ans[7] == "Майбутнє": score["фантастика"] += 2
    if ans[2] == "Веселий": score["гумор"] += 1
    return max(score, key=score.get)


@dp.message(Command("start"))
async def start(message: Message):
    chat_id = message.chat.id
    user_data[chat_id] = {"step": 0, "answers": []}
    await message.answer("Привіт! 👋 Давай оберемо ідеальну книгу для тебе 😊📚")
    question, options = QUESTIONS[0]
    await message.answer(question, reply_markup=make_keyboard(options))


@dp.message()
async def quiz(message: Message):
    chat_id = message.chat.id

    if chat_id not in user_data:
        await message.answer("Натисни /start, щоб почати знову 🙂")
        return

    step = user_data[chat_id]["step"]
    user_data[chat_id]["answers"].append(message.text)
    user_data[chat_id]["step"] += 1

    if user_data[chat_id]["step"] == len(QUESTIONS):
        ans = user_data[chat_id]["answers"]
        genre = detect_genre(ans)
        recs = RECOMMENDATIONS[genre]
        text = f"🔍 Тобі підійде жанр: *{genre.upper()}*\n\n📚 Рекомендую ці українські книги:\n"
        for title, link in recs:
            text += f"— [{title}]({link})\n"
        await message.answer(text, parse_mode=ParseMode.MARKDOWN, reply_markup=types.ReplyKeyboardRemove())
        user_data.pop(chat_id)
    else:
        q, options = QUESTIONS[user_data[chat_id]["step"]]
        await message.answer(q, reply_markup=make_keyboard(options))


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
