from aiogram.filters import Filter
from aiogram.types import Message
from admin import get_limit, set_limit


class IsAdmin(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in [1448735524]


async def tarot_limit(user_id: int) -> bool:
    limit = get_limit(user_id)
    if limit < 10:
        set_limit(user_id, limit + 1)
        return True
    return False
