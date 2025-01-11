from io import BytesIO
from PIL import Image


def generate_tarot_image(card_paths, **kwargs):
    # Создаем пустое изображение для трех карт
    width, height = 300, 600  # Размер одной карты
    total_width = width * 3
    image = Image.new('RGB', (total_width, height), (255, 255, 255))  # Белый фон

    # Загружаем изображение перевернутой карты
    back_image = Image.open('back.jpg')  # Укажите путь к изображению перевернутой карты
    back_image = back_image.resize((width, height))

    for i in range(3):
        if i < len(card_paths):
            # Если путь к карте передан, загружаем изображение карты
            front_image = Image.open(f"./cards/{card_paths[i]}")
            front_image = front_image.resize((width, height))
            image.paste(front_image, (i * width, 0))  # Вставляем открытую карту
        else:
            # Если пути нет, вставляем перевернутую карту
            image.paste(back_image, (i * width, 0))  # Вставляем закрытую карту

    bio = BytesIO()
    bio.name = 'tarot_cards.jpg'
    image.save(bio, 'JPEG')
    bio.seek(0)

    return bio.read()
