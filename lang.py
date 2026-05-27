LANG = "ru"

TEXTS = {
    "ru": {
        "title": "ЗМЕЙКА",
        "play": "Играть",
        "exit": "Выйти",
        "to_menu": "В меню",
        "score": "Счет",
        "record": "Рекорд",
        "difficulty": "Сложность",
        "pause": "ПАУЗА",
        "points": "очков",
    },
    "en": {
        "title": "SNAKE",
        "play": "Play",
        "exit": "Exit",
        "to_menu": "Menu",
        "score": "Score",
        "record": "High Score",
        "difficulty": "Difficulty",
        "pause": "PAUSE",
        "points": "points",
    }
}

def t(key):
    return TEXTS[LANG][key]