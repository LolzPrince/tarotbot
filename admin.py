import asyncio
import schedule
from user import User


users = User("data.db")
ADMINS = [1448735524]
CHATS = [-1002330363980]


def add_user(user_id: int, link: str, full_name: str):
    user = users.get_user(user_id)
    if user is None:
        users.add_user(user_id, link, full_name)
        return True
    return False


def users_list():
    return users.all_users()


def get_static(data=dict):
    return (f"📈 Статистика\n\n"
            f"👤 Количество пользователей: {len(users.all_users())}"
            f"\n🃏 Запросов на таро: {data['tarot_call_count']}"
            f"\n⭐️ Запросов на гороскоп: {data['horoscope_call_count']}"
            f"\n🤞 Запросов да/нет: {data["quick_solution_call_count"]}")


def get_limit(user_id: int):
    return users.get_user(user_id)[-1]


async def set_limit(user_id: int, limit: int):
    users.update_limit(user_id, limit)


async def reset_limits():
    while True:
        users.reset_limit()
        # Здесь добавьте вашу логику для сброса лимитов
        print("Сброс лимитов выполнен.")

        # Ожидание 24 часа (86400 секунд)
        await asyncio.sleep(86400)


async def scheduler():
    # Запланируем выполнение функции reset_limits каждые 24 часа
    schedule.every(24).hours.do(reset_limits)

    while True:
        schedule.run_pending()
        await asyncio.sleep(1)  # Проверяем расписание каждую секунду