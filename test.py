import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram import F
from aiogram.types import Message, BufferedInputFile, ReplyKeyboardRemove, InputMediaPhoto
from keyboard import *
from aiogram.filters.state import State, StatesGroup, StateFilter
from aiogram.fsm.context import FSMContext
from image_generator import generate_tarot_image
from tarot import get_card_layout, chatgpt
from functions import clear_chat_messages
from horoscope import get_horoscope
from messages import *
from admin import add_user, get_static, scheduler, ADMINS
from filters import IsAdmin, tarot_limit
from middleware import MessageCounterMiddleware

bot = Bot("7964631138:AAHwGIQ5Fy7ajr1nvFmZLfmnUP1pLNSh-7Y", default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.message.middleware(MessageCounterMiddleware())


class QuestionTarot(StatesGroup):
    question = State()
    cards_opened = State()
    interpretation = State()


class Horoscope(StatesGroup):
    zodiak_sign = State()
    date = State()


@dp.message(Command("static"), IsAdmin())
async def static(message: Message, data):
    message_count = data.get("message_count", 0)
    await message.answer(get_static(message_count=message_count))


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(menu_text, reply_markup=start_keyboard)
    add_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    await bot.send_message(ADMINS[0],
    f"🎉 Пользователь {message.from_user.username} ({message.from_user.full_name}) присоединился к боту")


@dp.callback_query(F.data == "taro")
async def tarot(callback_query, state: FSMContext):
    limit = await tarot_limit(callback_query.message.chat.id)
    if limit:
        await state.set_state(QuestionTarot.question)
        # Используем функцию очистки чата
        await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
        await callback_query.message.answer(question_text, reply_markup=ReplyKeyboardRemove())
    else:
        await callback_query.message.answer(limit_text)


@dp.message(QuestionTarot.question)
async def question(message: Message, state: FSMContext):
    deck = get_card_layout()
    await state.update_data(deck=deck)
    await state.update_data(question=message.text)

    # Используем функцию очистки чата
    await clear_chat_messages(message.chat.id, message.message_id, bot, 2)

    await message.answer_photo(BufferedInputFile(generate_tarot_image([]), filename="tarot_cards.jpg"),
                               reply_markup=open_card_keyboard(1))
    await state.set_state(QuestionTarot.cards_opened)


@dp.callback_query(StateFilter(QuestionTarot.cards_opened), F.data.startswith("open_card"))
async def open_card(callback_query, state: FSMContext):
    data = await state.get_data()
    deck = data.get('deck', [])

    # Получаем номер карты из callback_query.data
    card_number = int(callback_query.data[-1])  # Преобразуем символ в число
    selected_cards = [deck[i]["card"]["img"] for i in range(card_number)]  # Формируем список изображений

    # Генерируем изображение из выбранных карт
    media = BufferedInputFile(generate_tarot_image(selected_cards), filename="tarot_cards.jpg")

    # Определяем клавиатуру в зависимости от количества открытых карт
    reply_markup = open_card_keyboard(card_number + 1) if card_number < 3 else interpretation_tarot

    await callback_query.message.edit_media(InputMediaPhoto(media=media), reply_markup=reply_markup)

    # Выдаем кнопку "Трактование", если открыли все карты
    if card_number == 3:
        await state.set_state(QuestionTarot.interpretation)


@dp.callback_query(StateFilter(QuestionTarot.interpretation), F.data == "interpretation")
async def interpretation(callback_query, state: FSMContext):
    await callback_query.message.edit_caption(reply_markup=None)
    print(123123123)
    await callback_query.message.answer(expectation_text)
    data = await state.get_data()
    deck = data.get('deck', [])
    reply = await chatgpt(data.get('question', ''), deck)
    await bot.delete_message(callback_query.message.chat.id, callback_query.message.message_id + 1)
    await callback_query.message.answer(reply["reply"], parse_mode="Markdown")
    await callback_query.message.answer(menu_text, reply_markup=start_keyboard)
    await state.clear()


@dp.callback_query(F.data == "horoscope")
async def horoscope(callback_query, state: FSMContext):
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(zodiac_text, reply_markup=horoscope_sign_keyboard)
    await state.set_state(Horoscope.zodiak_sign)


@dp.callback_query(StateFilter(Horoscope.zodiak_sign), F.data.startswith("zodiac_sign"))
async def horoscope_sign(callback_query, state: FSMContext):
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(horoscope_date_text, reply_markup=horoscope_date_keyboard)
    data = callback_query.data.split("_")
    await state.update_data(zodiac_sign=data[-1])
    await state.set_state(Horoscope.date)


@dp.callback_query(StateFilter(Horoscope.date), F.data.startswith("horoscope_date"))
async def horoscope_date(callback_query, state: FSMContext):
    date = callback_query.data.split("_")[-1]
    data = await state.get_data()
    zodiac_sign = data.get("zodiac_sign", "")
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(get_horoscope(date, int(zodiac_sign)),
                                        parse_mode="Markdown")
    await callback_query.message.answer(menu_text, reply_markup=start_keyboard)
    await state.clear()


async def on_startup():
    # Запускаем планировщик
    await asyncio.create_task(scheduler())


async def main():

    await dp.start_polling(bot, on_startup=on_startup)


if __name__ == "__main__":
    asyncio.run(main())
