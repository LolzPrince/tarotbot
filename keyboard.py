from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

start_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="🃏 Расклад Таро 🃏", callback_data="taro"),
            InlineKeyboardButton(text="⭐️ Гороскоп ⭐️", callback_data="horoscope")
        ],
        [
            InlineKeyboardButton(text="👍 Да/Нет 👎", callback_data="quick_solution"),
            InlineKeyboardButton(text="❤️ Совместимость 💔", callback_data="compatibility")
        ],
        [InlineKeyboardButton(text="💬 Оставить отзыв 💬️", callback_data="feedback")]
    ])


def open_card_keyboard(number: int):
    text_dict = {1: "прошлого", 2: "настоящего", 3: "будущего"}
    kb = InlineKeyboardBuilder()
    kb.button(text=f"👉 Открыть карту {text_dict[number]}", callback_data=f"open_card_{number}")
    return kb.adjust(1).as_markup(resize_keyboard=True)


interpretation_tarot = InlineKeyboardMarkup(
    inline_keyboard=[[InlineKeyboardButton(text="🔮 Финальное трактование 🔮", callback_data="interpretation")]]
)

horoscope_sign_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="♈️ Овен", callback_data="zodiac_sign_1")],
        [InlineKeyboardButton(text="♉️ Телец", callback_data="zodiac_sign_2")],
        [InlineKeyboardButton(text="♊️ Близнецы", callback_data="zodiac_sign_3")],
        [InlineKeyboardButton(text="♋️ Рак", callback_data="zodiac_sign_4")],
        [InlineKeyboardButton(text="♌️ Лев", callback_data="zodiac_sign_5")],
        [InlineKeyboardButton(text="♍️ Дева", callback_data="zodiac_sign_6")],
        [InlineKeyboardButton(text="♎️ Весы", callback_data="zodiac_sign_7")],
        [InlineKeyboardButton(text="♏️ Скорпион", callback_data="zodiac_sign_8")],
        [InlineKeyboardButton(text="♐️ Стрелец", callback_data="zodiac_sign_9")],
        [InlineKeyboardButton(text="♑️ Козерог", callback_data="zodiac_sign_10")],
        [InlineKeyboardButton(text="♒️ Водолей", callback_data="zodiac_sign_11")],
        [InlineKeyboardButton(text="♓️ Рыбы", callback_data="zodiac_sign_12")]
    ]
)

horoscope_date_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="На Сегодня", callback_data="horoscope_date_today"),
            InlineKeyboardButton(text="На Завтра", callback_data="horoscope_date_tomorrow"),
            InlineKeyboardButton(text="На Вчера", callback_data="horoscope_date_yesterday"),
        ],
        [
            InlineKeyboardButton(text="На неделю", callback_data="horoscope_date_week"),
            InlineKeyboardButton(text="На месяц", callback_data="horoscope_date_month")
        ]
    ]
)

stoper_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="🛑 Отменить", callback_data="stoper")
        ]
    ]
)
back_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="🔙 Вернутся в меню", callback_data="back_menu")
        ]
    ]
)
