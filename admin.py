from user import User


users = User("data.db")
ADMINS = [1448735524]
CHATS = [-1002330363980, -4626528153]
CHANNELS = [-1002321443000]


def add_user(user_id: int, link: str, full_name: str):
    user = users.get_user(user_id)
    if user is None:
        users.add_user(user_id, link, full_name)
        return True
    return False


def delite_user(user_id: int):
    users.delete_user(user_id)


def reset_limit():
    users.reset_limit()


def users_list():
    return users.all_users()


def get_static(data=dict):
    return (f"📈 Статистика на сегодня\n\n"
            f"👤 Количество пользователей: {len(users.all_users())}"
            f"\n🃏 Запросов на таро: {data['tarot_call_count']}"
            f"\n⭐️ Запросов на гороскоп: {data['horoscope_call_count']}"
            f"\n🤞 Запросов да/нет: {data['quick_solution_call_count']}"
            f"\n❤️ Запросов на совместимость: {data['compatibility_call_count']}")


def get_limit(user_id: int):
    return users.get_user(user_id)[-1]


async def set_limit(user_id: int, limit: int):
    users.update_limit(user_id, limit)