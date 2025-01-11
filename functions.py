from aiogram import Bot


async def clear_chat_messages(chat_id: int, message_id: int, bot: Bot, count: int = 1):
    try:
        for i in range(count):
            await bot.delete_message(chat_id, message_id - i)
    except Exception as e:
        print(f"Ошибка при удалении сообщения: {e}")
