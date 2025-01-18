import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram import F
from aiogram.types import Message, BufferedInputFile, ReplyKeyboardRemove, InputMediaPhoto, FSInputFile
from keyboard import *
from aiogram.filters.state import State, StatesGroup, StateFilter
from aiogram.fsm.context import FSMContext
from image_generator import generate_tarot_image, rotate_image_180
from tarot import get_card_layout, chatgpt, get_random_card
from functions import clear_chat_messages
from horoscope import get_horoscope
from messages import *
from admin import add_user, users_list, get_static, scheduler, ADMINS, CHATS
from filters import IsAdmin, tarot_limit

bot = Bot("7964631138:AAHwGIQ5Fy7ajr1nvFmZLfmnUP1pLNSh-7Y", default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.message.filter(F.chat.type == "private")

horoscope_call_count = 0
tarot_call_count = 0
quick_solution_call_count = 0


class QuestionTarot(StatesGroup):
    question = State()
    cards_opened = State()
    interpretation = State()


class Horoscope(StatesGroup):
    zodiak_sign = State()
    date = State()


# Состояния для рассылки
class MailingStates(StatesGroup):
    waiting_for_message = State()


class FeedbackStates(StatesGroup):
    waiting_for_feedback = State()


@dp.message(Command("static"), IsAdmin())
async def static(message: Message):
    await message.answer(get_static({"horoscope_call_count": horoscope_call_count, "tarot_call_count": tarot_call_count,
                                     "quick_solution_call_count": quick_solution_call_count}))


@dp.callback_query(F.data == "feedback")
async def feedback(callback_query, state: FSMContext):
    await state.set_state(FeedbackStates.waiting_for_feedback)
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(feedback_text, reply_markup=stoper_keyboard)


@dp.message(FeedbackStates.waiting_for_feedback)
async def send_mailing(message: Message, state: FSMContext):
    await state.clear()
    await bot.send_message(CHATS[0], f"Отзыв от {message.from_user.full_name}(@{message.from_user.username})")
    await message.copy_to(CHATS[0])
    await clear_chat_messages(message.chat.id, message.message_id, bot, 2)
    await message.answer("Благодарим за ваш отзыв ☺️")
    await message.answer(menu_text, reply_markup=start_keyboard)


@dp.callback_query(F.data == "stoper")
async def stop(callback_query, state: FSMContext):
    await state.clear()  # Завершить состояние
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(menu_text, reply_markup=start_keyboard)


@dp.message(Command("mailing"), IsAdmin())
async def start_mailing(message: Message, state: FSMContext):
    await state.set_state(MailingStates.waiting_for_message)
    await message.answer("Введите сообщение для рассылки:", reply_markup=stoper_keyboard)


@dp.callback_query(F.data == "stoper", IsAdmin())
async def stop_mailing(callback_query, state: FSMContext):
    await state.clear()  # Завершить состояние
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot, 2)
    await callback_query.answer("Рассылка отменена.")


@dp.message(MailingStates.waiting_for_message, IsAdmin())
async def send_mailing(message: Message, state: FSMContext):
    await state.clear()  # Завершить состояние

    # Получаем список всех пользователей
    users = users_list()

    # Отправляем сообщения с учетом лимитов
    for user in users:
        try:
            await message.copy_to(user[0], reply_markup=message.reply_markup)
            await asyncio.sleep(0.2)  # Пауза между сообщениями (5 сообщений в секунду)
        except Exception as e:
            print(f"Ошибка при отправке сообщения пользователю {user['chat_id']}: {e}")

    await message.reply("Рассылка завершена.")


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(menu_text, reply_markup=start_keyboard)
    if add_user(message.from_user.id, message.from_user.username, message.from_user.full_name):
        await bot.send_message(ADMINS[0],
    f"🎉 Пользователь {message.from_user.username} ({message.from_user.full_name}) присоединился к боту")


@dp.callback_query(F.data == "taro")
async def tarot(callback_query, state: FSMContext):
    global tarot_call_count
    limit = await tarot_limit(callback_query.message.chat.id)
    tarot_call_count += 1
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
    selected_cards = [deck[i] for i in range(card_number)]  # Формируем список изображений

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
    global horoscope_call_count
    horoscope_call_count += 1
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


@dp.callback_query(F.data == "quick_solution")
async def quick_solution(callback_query):
    global quick_solution_call_count
    quick_solution_call_count += 1
    card = get_random_card()
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    if card["position"]:
        await callback_query.message.answer_photo(FSInputFile(f"./cards/{card['card']['img']}"),
                                                  caption=card["card"]["straight_quick_solution"])
    else:
        await callback_query.message.answer_photo(
            BufferedInputFile(rotate_image_180(f"./cards/{card['card']['img']}"), filename="tarot_card.jpg"),
            caption=card["card"]["inverted_quick_solution"])
    await callback_query.message.answer(menu_text, reply_markup=start_keyboard)


async def on_startup():
    # Запускаем планировщик
    await asyncio.create_task(scheduler())


async def main():

    await dp.start_polling(bot, on_startup=on_startup)


if __name__ == "__main__":
    asyncio.run(main())
