from googletrans import Translator


def translate_text(text, dest_language):
    translator = Translator()

    # Перевод текста
    translated = translator.translate(text, dest=dest_language)

    return translated.text
