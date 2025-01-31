import asyncio
import datetime
import logging
import time
from multiprocessing import Process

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
from tarot import get_card_layout, chatgpt, get_random_card, day_card
from functions import clear_chat_messages
from horoscope import get_horoscope
from compatibility import calculate_compatibility, validate_input
from messages import *
from admin import add_user, users_list, get_static, ADMINS, CHATS, reset_limit, CHANNELS, delite_user
from filters import IsAdmin, tarot_limit
import os
from dotenv import load_dotenv


# Загружаем переменные окружения из файла .env
load_dotenv()

# Получаем режим работы из переменных окружения
DEBUG = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')
if DEBUG:
    BOT_TOKEN = os.getenv('BOT_TOKEN_DEBUG')
else:
    BOT_TOKEN = os.getenv('BOT_TOKEN_PRODUCTION')

bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.message.filter(F.chat.type == "private")

horoscope_call_count = 0
tarot_call_count = 0
quick_solution_call_count = 0
compatibility_call_count = 0


def clear_stat():
    global horoscope_call_count, tarot_call_count, quick_solution_call_count, compatibility_call_count
    horoscope_call_count = 0
    tarot_call_count = 0
    quick_solution_call_count = 0
    compatibility_call_count = 0


async def reset_limits():
    reset_limit()
    await bot.send_message(ADMINS[0], "Сброс лимитов выполнен.")
    clear_stat()


async def scheduler():
    posting_time = ['09:00']

    while True:
        if datetime.datetime.now().strftime('%H:%M') in posting_time:
            post = day_card()
            await bot.send_photo(chat_id=CHANNELS[0], photo=FSInputFile("./cards/" + post['card']['card']['img']),
                                 caption=post['reply'] + bot_piar_text, parse_mode="Markdown")
        elif datetime.datetime.now().strftime('%H:%M') == '00:00':
            await reset_limits()
        await asyncio.sleep(60)


def worker():
    asyncio.run((scheduler()))


class QuestionTarot(StatesGroup):
    question = State()
    cards_opened = State()
    interpretation = State()


class Horoscope(StatesGroup):
    zodiak_sign = State()
    date = State()


class Compatibility(StatesGroup):
    man = State()
    female = State()


# Состояния для рассылки
class MailingStates(StatesGroup):
    waiting_for_message = State()


class FeedbackStates(StatesGroup):
    waiting_for_feedback = State()


class PostsThemeStates(StatesGroup):
    waiting_for_theme = State()


@dp.message(Command("static"), IsAdmin())
async def static(message: Message):
    await message.answer(get_static({"horoscope_call_count": horoscope_call_count,
                                     "tarot_call_count": tarot_call_count,
                                     "quick_solution_call_count": quick_solution_call_count,
                                     "compatibility_call_count": compatibility_call_count}))


@dp.callback_query(F.data == "feedback")
async def feedback(callback_query, state: FSMContext):
    await state.set_state(FeedbackStates.waiting_for_feedback)
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(feedback_text, reply_markup=stoper_keyboard)


@dp.message(FeedbackStates.waiting_for_feedback)
async def send_mailing(message: Message, state: FSMContext):
    await state.clear()
    await bot.send_message(CHATS[0], f"Отзыв от {message.from_user.full_name}(@{message.from_user.username})")
    await message.forward(CHATS[0])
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


@dp.message(Command("clear_static"), IsAdmin())
async def clear_static(message: Message):
    clear_stat()
    await message.answer("Статистика очищена.")


@dp.callback_query(F.data == "stoper", IsAdmin())
async def stop_mailing(callback_query, state: FSMContext):
    await state.clear()  # Завершить состояние
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot, 2)
    await callback_query.answer("Действие отменено.")


@dp.message(Command("/add_posts"), IsAdmin())
async def posts_theme(message: Message, state: FSMContext):
    await state.set_state(PostsThemeStates.waiting_for_theme)
    await message.answer("Введите темы постов:", reply_markup=stoper_keyboard)


@dp.message(PostsThemeStates.waiting_for_theme, IsAdmin())
async def posts_theme(message: Message, state: FSMContext):
    posts_themes = message.text.split("\n")

    await message.answer("Посты добавлены", reply_markup=start_keyboard)
    await state.clear()  # Завершить состояние


@dp.message(MailingStates.waiting_for_message, IsAdmin())
async def send_mailing(message: Message, state: FSMContext):
    await state.clear()  # Завершить состояние

    # Получаем список всех пользователей
    users = users_list()
    errors = 0
    # Отправляем сообщения с учетом лимитов
    for user in users:
        try:
            await message.copy_to(user[0], reply_markup=message.reply_markup)
            await asyncio.sleep(0.2)  # Пауза между сообщениями (5 сообщений в секунду)
        except Exception as e:
            print(f"Ошибка при отправке сообщения пользователю {user[0]}: {e}")
            delite_user(user[0])
            errors += 1

    await message.reply(f"Рассылка завершена. Сообщение не дошло до {errors} пользователей.")


@dp.message(Command("help"), IsAdmin())
async def help_admin(message: Message):
    await message.answer(help_text, parse_mode="Markdown")


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(menu_text, reply_markup=start_keyboard)
    if add_user(message.from_user.id, message.from_user.username, message.from_user.full_name):
        await bot.send_message(ADMINS[0],
    f"🎉 Пользователь {message.from_user.full_name} (@{message.from_user.username}) присоединился к боту."
         f"📎 Параметр: {'Неизвестный источник' if message.text.split()[-1] == '/start' else message.text.split()[-1]}")


@dp.callback_query(F.data == "back_menu")
async def start(callback_query):
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(menu_text, reply_markup=start_keyboard)


@dp.callback_query(F.data == "taro")
async def tarot(callback_query, state: FSMContext):
    global tarot_call_count
    member = await bot.get_chat_member(chat_id=CHANNELS[0], user_id=callback_query.message.chat.id)
    print(member)
    limit = await tarot_limit(callback_query.message.chat.id, member.status != 'left')
    tarot_call_count += 1
    if limit == 1:
        await state.set_state(QuestionTarot.question)
        # Используем функцию очистки чата
        await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
        await callback_query.message.answer(question_text, reply_markup=ReplyKeyboardRemove())
    elif limit == 0:
        await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
        await callback_query.message.answer(limit_text, reply_markup=back_keyboard)
    else:
        await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
        await callback_query.message.answer(channel_text, reply_markup=back_keyboard)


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
    await callback_query.message.answer(expectation_text)
    data = await state.get_data()
    deck = data.get('deck', [])
    reply = await chatgpt(data.get('question', ''), deck)
    await bot.delete_message(callback_query.message.chat.id, callback_query.message.message_id + 1)
    await callback_query.message.answer(reply["reply"], parse_mode="Markdown")
    await callback_query.message.answer(menu_text, reply_markup=start_keyboard)
    await bot.send_message(CHATS[1], f"{'*DEBUG MODE*' if DEBUG else 'PRODUCTION MODE'}\n"
                                     f"Пользователь {callback_query.from_user.full_name}"
                                     f" (@{callback_query.from_user.username}) задал вопрос:"
                                     f" {data.get('question', '')}\nОтвет: {reply['reply']}", parse_mode="Markdown")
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


@dp.callback_query(F.data == "compatibility")
async def compatibility(callback_query, state: FSMContext):
    global compatibility_call_count
    compatibility_call_count += 1
    await clear_chat_messages(callback_query.message.chat.id, callback_query.message.message_id, bot)
    await callback_query.message.answer(compatibility_1_text, reply_markup=stoper_keyboard)
    await state.set_state(Compatibility.man)


@dp.message(StateFilter(Compatibility.man))
async def compatibility_name_1(message, state: FSMContext):
    if validate_input(message.text):
        await state.update_data(man=message.text)
        await clear_chat_messages(message.chat.id, message.message_id, bot, 2)
        await message.answer(compatibility_2_text, reply_markup=stoper_keyboard)
        await state.set_state(Compatibility.female)
    else:
        await clear_chat_messages(message.chat.id, message.message_id, bot, 2)
        await message.answer(invalid_input_1_text, reply_markup=stoper_keyboard)
        return


@dp.message(StateFilter(Compatibility.female))
async def compatibility_name_2(message, state: FSMContext):
    if validate_input(message.text):
        await state.update_data(female=message.text)
        await clear_chat_messages(message.chat.id, message.message_id, bot, 2)
        data = await state.get_data()
        man = data.get("man").split()
        female = data.get("female").split()
        await message.answer_photo(
            photo=FSInputFile("compatibility.jpg"),
            caption=calculate_compatibility(man[0], man[1], female[0], female[1]),
            parse_mode="Markdown")
        await message.answer(menu_text, reply_markup=start_keyboard)
        await state.clear()
    else:
        await clear_chat_messages(message.chat.id, message.message_id, bot, 2)
        await message.answer(invalid_input_2_text, reply_markup=stoper_keyboard)
        return


async def main():
    process = Process(target=worker)
    process.start()
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)
    process.join()


if __name__ == "__main__":
    asyncio.run(main())
