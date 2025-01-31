import json
from random import randint, random

import requests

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
    # Подготовка текста промта с описаниями карт и вопросом пользователя
    cards_descriptions = [(f"{i + 1} card: '{card['card']['name']}'"
                           f"({card['position_name']})")
                          for i, card in enumerate(card_layout)]
    cards_text = ";\n".join(cards_descriptions)
    print(cards_descriptions)

    prompt = (
        f"""Посетитель пришел к вам за гаданием на Таро по вопросу: '{translate_text(ask, 'en')}'. 

Гадание состоит из трех карт со следующими названиями:

{cards_text}

Пожалуйста, сделайте полную интерпретацию расклада карт Таро в соответствии с контекстом и темой вопроса пользователя, так как вы являетесь гадалкой. Не забудьте учитывать позицию карты, так как она имеет другое значение для перевернутых карт. Ответьте прямо посетителю, не говоря от третьего лица. Не задавайте вопросов и не вступайте в диалог; предоставьте четкий и лаконичный ответ. Будьте внимательны к названиям карт, лучше поместите их в кавычки и напишите в именительном падеже.
Названия карт и их положения должны быть на русском языке.
"""
    )
    url = "https://api.blackbox.ai/api/chat"
    payload = json.dumps({
        "messages": [
            {
                "content": prompt,
                "role": "user"
            }
        ],
        "model": "deepseek-ai/DeepSeek-V3",
        "max_tokens": "1024"
    })
    headers = {
        'Content-Type': 'application/json'
    }

    try:
        # Получение финального ответа от модели
        final_answer = requests.request("POST", url, headers=headers, data=payload)
    except Exception as e:
        print(f"Ошибка при получении ответа от ChatGPT: {e}")
        return {'reply': "Произошла ошибка при получении ответа, приносим свои извинения."
                         " Мы уже работаем над проблемой."}

    # Форматирование финального ответа для Telegram
    formatted_reply = (
        f"*Таро Расклад*\n\n"
        f"*Вопрос:* {ask}\n\n"
        f"*Интерпретация:*\n{final_answer.text}"
    )
    # translate_text(final_answer, "ru")

    # Возвращаем финальный ответ
    return {
        'reply': formatted_reply
    }


def day_card():
    card = get_random_card()
    prompt = f"Сегодняшняя карта дня: **{card['card']['name']}**.\n\n" \
             f"Пожалуйста, напиши вдохновляющий и ободряющий текст для нашего телеграм-канала. " \
             f"Опиши значение карты, её влияние на текущий день и дай напутствие пользователям. " \
             f"Постарайся сделать текст эмоциональным и мотивирующим! Но текст должен быть не более 500 символов"
    url = "https://api.blackbox.ai/api/chat"
    payload = json.dumps({
        "messages": [
            {
                "content": prompt,
                "role": "user"
            }
        ],
        "model": "deepseek-ai/DeepSeek-V3",
        "max_tokens": "1024"
    })
    headers = {
        'Content-Type': 'application/json'
    }

    try:
        # Получение финального ответа от модели
        final_answer = requests.request("POST", url, headers=headers, data=payload)
    except Exception as e:
        print(f"Ошибка при получении ответа от ChatGPT: {e}")
        return {'reply': None}
    return {'reply': final_answer.text, 'card': card}
