# commands.py
import logging
import config
import webbrowser
from datetime import datetime
import keyboard
import time
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

logger = logging.getLogger(__name__)


def words_to_number(words):
    logger.debug(f"Преобразование слов в число: {words}")
    number_words = {
        'ноль': 0, 'нуль': 0,
        'один': 1, 'одна': 1, 'одну': 1,
        'два': 2, 'две': 2,
        'три': 3, 'трое': 3,
        'четыре': 4,
        'пять': 5,
        'шесть': 6,
        'семь': 7,
        'восемь': 8,
        'девять': 9,
        'десять': 10,
        'одиннадцать': 11,
        'двенадцать': 12,
        'тринадцать': 13,
        'четырнадцать': 14,
        'пятнадцать': 15,
        'шестнадцать': 16,
        'семнадцать': 17,
        'восемнадцать': 18,
        'девятнадцать': 19,
        'двадцать': 20,
        'тридцать': 30,
        'сорок': 40,
        'пятьдесят': 50,
        'шестьдесят': 60,
        'семьдесят': 70,
        'восемьдесят': 80,
        'девяносто': 90,
        'сто': 100,
        'двести': 200,
        'триста': 300,
        'четыреста': 400,
        'пятьсот': 500,
        'шестьсот': 600,
        'семьсот': 700,
        'восемьсот': 800,
        'девятьсот': 900
    }

    words_list = words.lower().split()
    result = 0
    temp = 0

    for word in words_list:
        if word in number_words:
            value = number_words[word]
            if value >= 100:
                if temp == 0:
                    temp = 1
                result += temp * value
                temp = 0
            elif value >= 10:
                temp = value
            else:
                temp += value
        elif word in ['процентов', 'процент', 'процента']:
            break

    result += temp
    logger.debug(f"Результат преобразования: {result}")
    return result


def time_to_words_simple():
    now = datetime.now()
    hours = now.hour
    minutes = now.minute
    logger.debug(f"Получение времени: {hours}:{minutes}")

    numbers = {
        0: "ноль", 1: "один", 2: "два", 3: "три", 4: "четыре",
        5: "пять", 6: "шесть", 7: "семь", 8: "восемь", 9: "девять",
        10: "десять", 11: "одиннадцать", 12: "двенадцать",
        13: "тринадцать", 14: "четырнадцать", 15: "пятнадцать",
        16: "шестнадцать", 17: "семнадцать", 18: "восемнадцать",
        19: "девятнадцать", 20: "двадцать", 30: "тридцать",
        40: "сорок", 50: "пятьдесят"
    }

    hours_text = numbers.get(hours)
    if hours_text is None:
        hours_text = f"{numbers[20]} {numbers[hours - 20]}"

    if minutes == 0:
        minutes_text = ""
    elif minutes <= 20 or minutes % 10 == 0:
        minutes_text = numbers[minutes]
    else:
        tens = minutes // 10 * 10
        units = minutes % 10
        minutes_text = f"{numbers[tens]} {numbers[units]}"

    result = f"Сейчас {hours_text} час"

    if 2 <= hours % 10 <= 4 and hours not in [12, 13, 14]:
        result += "а"
    elif hours % 10 == 1 and hours != 11:
        result += ""
    else:
        result += "ов"

    if minutes_text:
        result += f" {minutes_text} минут"
        last_digit = minutes % 10
        if last_digit == 1 and minutes != 11:
            result += "а"
        elif last_digit in [2, 3, 4] and minutes not in [12, 13, 14]:
            result += "ы"

    logger.debug(f"Время словами: {result}")
    return result


def browser():
    try:
        webbrowser.open(config.BROWSER_MAIN, new=2)
        logger.info("Браузер открыт")
        return "Браузер открыт"
    except Exception as e:
        logger.error(f"Ошибка открытия браузера: {e}")
        return "Ошибка открытия браузера"


def youtube():
    try:
        webbrowser.open(config.YOUTUBE_MAIN, new=2)
        logger.info("YouTube открыт")
        return "YouTube открыт"
    except Exception as e:
        logger.error(f"Ошибка открытия YouTube: {e}")
        return "Ошибка открытия YouTube"


def write(text):
    try:
        logger.info(f"Печать текста: {text}")
        keyboard.write(text)
        time.sleep(0.5)
        keyboard.send("enter")
        return "Текст напечатан"
    except Exception as e:
        logger.error(f"Ошибка печати текста: {e}")
        return "Ошибка печати текста"


def music_start_stop():
    try:
        keyboard.send('play/pause media')
        logger.info("Музыка: пауза/продолжение")
        return "Музыка поставлена на паузу или продолжена"
    except Exception as e:
        logger.error(f"Ошибка управления музыкой: {e}")
        return "Ошибка управления музыкой"


def music_next():
    try:
        keyboard.send('next track')
        logger.info("Следующий трек")
        return "Следующий трек"
    except Exception as e:
        logger.error(f"Ошибка переключения трека: {e}")
        return "Ошибка переключения трека"


def music_previous():
    try:
        keyboard.send('previous track')
        logger.info("Предыдущий трек")
        return "Предыдущий трек"
    except Exception as e:
        logger.error(f"Ошибка переключения на предыдущий трек: {e}")
        return "Ошибка переключения трека"


def volume_up():
    try:
        for i in range(10):
            keyboard.send('volume up')
        logger.info("Громкость увеличена")
        return "Громкость увеличена"
    except Exception as e:
        logger.error(f"Ошибка увеличения громкости: {e}")
        return "Ошибка увеличения громкости"


def volume_down():
    try:
        for i in range(10):
            keyboard.send('volume down')
        logger.info("Громкость уменьшена")
        return "Громкость уменьшена"
    except Exception as e:
        logger.error(f"Ошибка уменьшения громкости: {e}")
        return "Ошибка уменьшения громкости"


def volume_mute():
    try:
        keyboard.send('volume mute')
        logger.info("Звук отключен")
        return "Звук отключен"
    except Exception as e:
        logger.error(f"Ошибка отключения звука: {e}")
        return "Ошибка отключения звука"


def set_volume_percent(percent):
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))

        volume_level = max(0.0, min(1.0, percent / 100.0))
        volume.SetMasterVolumeLevelScalar(volume_level, None)

        logger.info(f"Громкость установлена на {percent}%")
        return f"Громкость установлена на {percent}%"
    except Exception as e:
        logger.error(f"Ошибка установки громкости: {e}")
        return "Ошибка установки громкости"


def set_volume_by_words(volume_words):
    try:
        percent = words_to_number(volume_words)
        percent = max(0, min(100, percent))

        if percent == 0:
            return "Громкость установлена на ноль процентов"

        return set_volume_percent(percent)
    except Exception as e:
        logger.error(f"Ошибка установки громкости по словам: {e}")
        return "Не удалось установить громкость"