from sqsnip import DataBase as db


class User:
    def __init__(self, db_name: str):
        self.database = db(db_name, "users", """
            id INTEGER,
            link TEXT,
            full_name TEXT,
            limit_count INTEGER
        """)

    def all_users(self):
        return self.database.select("*", {1: 1}, True)

    def add_user(self, user_id: int, link: str, full_name: str):
        self.database.insert([user_id, link, full_name, 0])

    def get_user(self, user_id: int):
        return self.database.select("*", {"id": user_id})

    def update_limit(self, user_id: int, limit: int):
        self.database.update({"limit_count": limit}, {"id": user_id})

    def delete_user(self, user_id: int):
        self.database.delete({"id": user_id})

    def reset_limit(self):
        self.database.update({"limit_count": 0}, {1: 1})
