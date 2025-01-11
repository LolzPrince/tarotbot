from user import User

users = User("data.db")


def add_user(user_id: int, link: str, full_name: str):
    user = users.get_user(user_id)
    if user is None:
        users.add_user(user_id, link, full_name)


def get_static():
    return f"📈 Статистика\n\n👤 Количество пользователей: {len(users.all_users())}"


def get_limit(user_id: int):
    return users.get_user(user_id)[-1]


def set_limit(user_id: int, limit: int):
    users.update_limit(user_id, limit)
