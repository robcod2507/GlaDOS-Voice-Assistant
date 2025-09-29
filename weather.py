# weather.py
from pyowm import OWM
import config
from translate import Translator
from num2words import num2words
import logging

logger = logging.getLogger(__name__)


def translate(text):
    try:
        translator_ru = Translator(from_lang="en", to_lang="ru")
        result = translator_ru.translate(text)
        return result
    except Exception as e:
        logger.error(f"Ошибка перевода: {e}")
        return text


def num_to_word(num):
    try:
        return num2words(num, lang=config.LANG_NUM2WORLDS)
    except NotImplementedError:
        return num2words(num, lang='ru')
    except Exception as e:
        logger.error(f"Ошибка преобразования числа в слова: {e}")
        return str(num)


def wheather_str():
    try:
        owm = OWM(config.OPEN_WEATHER_API)
        mgr = owm.weather_manager()
        observation = mgr.weather_at_place('Москва, RU')
        weather = observation.weather
        temp = weather.temperature('celsius')['temp']
        details = weather.detailed_status

        weather_well = f"Погода в Москве: {num_to_word(int(temp))} градусов цельсия, {translate(details)}"
        logger.info(f"Погода: {weather_well}")
        return weather_well
    except Exception as e:
        logger.error(f"Ошибка получения погоды: {e}")
        return "Не удалось получить данные о погоде"