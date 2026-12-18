"""The texts to type, for every level and language."""

import random

TEXTS = {
    "Easy": [
        "The sun is warm and the sky is blue today.",
        "My dog likes to run and play in the park.",
        "We ate lunch at school and then went home.",
        "She has a red bike and a small green bag.",
        "I read a good book before I went to sleep.",
        "The cat sat on the mat and looked at the bird.",
    ],
    "Medium": [
        "Learning to type quickly takes patience, but regular practice "
        "makes a surprising difference after only a few weeks.",
        "The library was quiet this morning, so I finished my history "
        "homework and started planning the science project.",
        "Every computer program is a list of instructions, and the "
        "machine follows them exactly as they were written.",
        "Our class visited the museum on Friday, where we saw ancient "
        "maps, old coins, and a huge dinosaur skeleton.",
        "If you keep your eyes on the screen instead of your hands, "
        "your speed will improve much faster than you expect.",
    ],
    "Hard": [
        "Python was released in 1991 by Guido van Rossum; today, it is "
        "used for web development, data science, and automation!",
        "\"Could you check the file?\" asked Maria. \"It's saved in the "
        "folder named reports_2024, on the second drive.\"",
        "A function such as print(len(words)) evaluates the inner call "
        "first, then passes that result (a number) to print.",
        "The experiment measured 37.5 degrees at 09:45, yet by 14:30 "
        "the temperature had risen by almost 12%.",
        "Good passwords mix UPPER and lower case letters, digits like "
        "7 or 9, and symbols such as #, $, or &.",
    ],
}

# The same levels in Russian. Every character can be typed on a Russian
# keyboard layout, so these texts avoid symbols such as # and &.
TEXTS_RU = {
    "Easy": [
        "Сегодня тепло, и небо очень синее.",
        "Моя собака любит бегать и играть в парке.",
        "Мы поели в школе и потом пошли домой.",
        "У нее есть красный велосипед и зеленая сумка.",
        "Вечером я читал хорошую книгу и лег спать.",
        "Кот сидел на окне и смотрел на птицу.",
    ],
    "Medium": [
        "Чтобы научиться быстро печатать, нужно терпение, но регулярные "
        "занятия дают заметный результат уже через несколько недель.",
        "Утром в библиотеке было тихо, поэтому я закончил домашнее "
        "задание по истории и начал готовить проект по биологии.",
        "Любая компьютерная программа - это список команд, и машина "
        "выполняет их точно так, как они были написаны.",
        "В пятницу наш класс ходил в музей, где мы увидели старинные "
        "карты, древние монеты и огромный скелет динозавра.",
        "Если вы смотрите на экран, а не на руки, ваша скорость будет "
        "расти гораздо быстрее, чем вы ожидаете.",
    ],
    "Hard": [
        "Юрий Гагарин полетел в космос 12 апреля 1961 года; полет "
        "продолжался всего 108 минут, но изменил историю!",
        "\"Ты проверил этот файл?\" - спросила Мария. \"Он лежит в папке "
        "отчеты_2024, на втором диске.\"",
        "Эксперимент показал 37,5 градуса в 09:45, однако к 14:30 "
        "температура выросла почти на 12%.",
        "Сколько стоит билет (в оба конца) на поезд Москва - Казань, "
        "если выехать 3 мая в 06:15?",
        "Надежный пароль содержит ЗАГЛАВНЫЕ и строчные буквы, цифры "
        "вроде 7 или 9, а также знаки: !, ?, %, *.",
    ],
}

# The browser version asks for texts by language code.
TEXTS_BY_LANGUAGE = {"en": TEXTS, "ru": TEXTS_RU}
# Level names, in the order they appear in the menu.
LEVELS = list(TEXTS)

MINUTE_TEXT_LENGTH = 1500  # More than even the fastest typist needs.


def minute_text(texts):
    """Join texts in random order until there is enough for a one minute round."""
    chosen = []
    # Add whole shuffled rounds of texts, so no text repeats until all of
    # them have been used. The + 1 counts the space between texts.
    while sum(len(text) + 1 for text in chosen) < MINUTE_TEXT_LENGTH:
        chosen += random.sample(texts, len(texts))
    return " ".join(chosen)
