from aiogram.filters import Filter
from aiogram.types import Message
from admin import get_limit, set_limit, ADMINS


class IsAdmin(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in ADMINS


async def tarot_limit(user_id: int, member: bool) -> int:
    limit = get_limit(user_id)

    if member:
        # Для подписчиков (member=True)
        if limit < 20:
            await set_limit(user_id, limit + 1)
            return 1  # Успешно увеличен лимит
        else:
            return 0  # Лимит превышен для подписчика
    else:
        # Для неподписчиков (member=False)
        if limit < 10:
            await set_limit(user_id, limit + 1)
            return 1  # Успешно увеличен лимит
        else:
            return -1  # Лимит превышен для неподписчика

