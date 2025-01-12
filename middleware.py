import asyncio
from datetime import datetime, timedelta

from aiogram import BaseMiddleware


class MessageCounterMiddleware(BaseMiddleware):
    def __init__(self):
        super().__init__()
        self.message_count = 0
        self.loop = asyncio.get_event_loop()
        self.loop.create_task(self.reset_counter())

    async def __call__(self, handler, event, data):
        data['message_count'] = self.message_count
        self.message_count += 1  # Увеличиваем счетчик сообщений
        return await handler(event, {"data": data})

    async def reset_counter(self):
        while True:
            now = datetime.now()
            # Вычисляем время до следующей полуночи
            next_midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
            wait_time = (next_midnight - now).total_seconds()
            await asyncio.sleep(wait_time)  # Ждем до полуночи
            self.message_count = 0  # Сбрасываем счетчик
            print("Message count has been reset to zero.")
