from aiogram.filters import Filter
from aiogram.types import Message
from admin import get_limit, set_limit, ADMINS


class IsAdmin(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in ADMINS


async def tarot_limit(user_id: int) -> bool:
    limit = get_limit(user_id)
    if limit < 10:
        await set_limit(user_id, limit + 1)
        return True
    return False
