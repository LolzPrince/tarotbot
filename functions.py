from aiogram import Bot
import json


async def clear_chat_messages(chat_id: int, message_id: int, bot: Bot, count: int = 1):
    try:
        for i in range(count):
            await bot.delete_message(chat_id, message_id - i)
    except Exception as e:
        print(f"Ошибка при удалении сообщения: {e}")


def log_error(error_message, e=None):

    # Проверяем, существует ли файл и содержит ли он данные
    try:
        with open('error_log.json', 'r') as file:
            # Загружаем существующие ошибки, если файл не пустой
            errors = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        # Если файл не существует или пуст, создаем новый список ошибок
        errors = []

    # Добавляем новое сообщение об ошибке в список
    errors.append(f"{e}: {error_message}")

    # Записываем обновленный список обратно в файл
    with open('error_log.json', 'w') as file:
        json.dump(errors, file, ensure_ascii=False, indent=4)