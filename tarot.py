import json

import g4f
from random import randint, random

from translate import translate_text


def tarot_deck():
    with open('tarot-cards.json', encoding='utf-8') as f:
        data = json.load(f)
    deck = data['cards']
    return deck


def get_random_card():
    deck = tarot_deck()
    card_id = randint(0, len(deck) - 1)
    rand = random() < 0.9
    card_obj = {
        "id": card_id,
        "card": deck[card_id],
        "position": rand,
        "position_name": 'Straight position' if rand else 'Inverted position'
    }
    return card_obj


# Collects a spread of three random non-repeating cards
def get_card_layout():
    card_layout = []
    while len(card_layout) < 3:
        card = get_random_card()
        if card not in card_layout:  # Check to ensure the card is not repeated
            card_layout.append(card)

    # print(rasklad)  # Log the spread
    return card_layout


async def chatgpt(ask, card_layout):
    temp = 1
    top_p = 1

    # Подготовка текста промта с описаниями карт и вопросом пользователя
    cards_descriptions = [(f"{i + 1} card: '{card['card']['name']}'"
                           f"({card['position_name']})")
                          for i, card in enumerate(card_layout)]
    cards_text = ";\n".join(cards_descriptions)
    print(cards_descriptions)

    prompt = (
        f"A visitor has come to you for a tarot reading regarding the question: '{translate_text(ask, 'en')}'.\n\n"
        f"The reading consists of three cards with the following names:\n\n"
        f"{cards_text}\n\n"
        f"Please make a complete interpretation of the tarot card layout in accordance with the"
        f" context and topic of the user's question, since you are a fortune teller."
        "Don't forget to keep track of the position of the card, as it has a different meaning for inverted cards."
        f"Respond directly to the visitor without speaking in the third person."
        f"Do not ask questions or engage in dialogue; provide a clear and concise answer only."
        f"Be careful with the names of the cards,"
        f" better put them in quotation marks and write them in the nominative case."
    )

    # Получение финального ответа от модели
    final_answer = await g4f.ChatCompletion.create_async(
        model='gpt-3.5-turbo',  # Убедитесь, что используете правильную модель
        messages=[{"role": "user", "content": prompt}],  # Отправляем только один промт
        temperature=temp,
        top_p=top_p
    )

    # Форматирование финального ответа для Telegram
    formatted_reply = (
        f"*Таро Расклад*\n\n"
        f"*Вопрос:* {ask}\n\n"
        f"*Интерпретация:*\n{translate_text(final_answer, 'ru')}"
    )
    # translate_text(final_answer, "ru")

    # Возвращаем финальный ответ
    return {
        'reply': formatted_reply
    }
