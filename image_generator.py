from io import BytesIO
from PIL import Image


from PIL import Image
from io import BytesIO


def generate_tarot_image(card_objs, **kwargs):
    # Создаем пустое изображение для трех карт
    width, height = 300, 600  # Размер одной карты
    total_width = width * 3
    image = Image.new('RGB', (total_width, height), (255, 255, 255))  # Белый фон

    # Загружаем изображение перевернутой карты
    back_image = Image.open('back.jpg')  # Укажите путь к изображению перевернутой карты
    back_image = back_image.resize((width, height))

    for i in range(3):
        if i < len(card_objs):
            card_obj = card_objs[i]
            card_image_path = card_obj["card"]["img"]

            # Загружаем изображение карты
            front_image = Image.open(f"./cards/{card_image_path}")
            front_image = front_image.resize((width, height))

            if not card_obj["position"]:  # Если карта перевернута
                front_image = front_image.rotate(180)  # Поворачиваем изображение на 180 градусов

            image.paste(front_image, (i * width, 0))  # Вставляем карту (прямую или перевернутую)
        else:
            # Если пути нет, вставляем перевернутую карту
            image.paste(back_image, (i * width, 0))  # Вставляем закрытую карту

    bio = BytesIO()
    bio.name = 'tarot_cards.jpg'
    image.save(bio, 'JPEG')
    bio.seek(0)

    return bio.read()


from PIL import Image
from io import BytesIO


def rotate_image_180(image_path):
    # Загружаем изображение
    image = Image.open(image_path)

    # Поворачиваем изображение на 180 градусов
    rotated_image = image.rotate(180)

    # Сохраняем изображение в BytesIO
    bio = BytesIO()
    bio.name = 'rotated_image.jpg'
    rotated_image.save(bio, 'JPEG')
    bio.seek(0)

    return bio.read()
