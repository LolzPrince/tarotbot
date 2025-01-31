def add_themes(posts_themes: list[str]):
    with open("themes.txt", "a", encoding="utf-8") as file:  # Открываем файл в режиме добавления
        for theme in posts_themes:
            file.write(theme + "\n")


def read_themes() -> list[str]:
    with open("themes.txt", "r", encoding="utf-8") as file:  # Открываем файл в режиме чтения
        themes = file.readlines()  # Читаем все строки
    return [theme.strip() for theme in themes]  # Убираем символы новой строки и возвращаем список


