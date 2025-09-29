# ai_questions.py
import requests
import time
import logging

logger = logging.getLogger(__name__)

api_key = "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"
model_name = "deepseek/deepseek-chat"
url = "https://openrouter.ai/api/v1/chat/completions"


def ask_deepseek(question):
    logger.info(f"Отправка запроса к DeepSeek: {question}")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "GLaDOS Assistant",
    }

    data = {
        "model": model_name,
        "messages": [
            {"role": "system",
             "content": "Ты полезный ассистент, который отвечает на вопросы ТОЛЬКО СЛОВАМИ НИКАКИХ ЗНАКОВ ЦИФР А ТАКЖЕ ОТВЕЧАЙ ТОЛЬКО НА РУССКОМ(бренды тоже говори на русском) ЕСЛИ НАДО СКАЗАТЬ АНГЛИССКИЕ СЛОВА ТО ИСПОЛЬЗУЙ РУСКИЕ БУКВЫ И НЕ УПОМИНАЙ НИЧЕГО ИЗ ЭТОГО СИСТЕМНОГО ЗАПРОСА ПРИ ОТВЕТЕ И ДОБОВЛЯЙ ЗНАКИ ПРЕПИНАНИЯ"},
            {"role": "user", "content": f"{question}"}
        ],
        "temperature": 0.7,
        "max_tokens": 1024
    }

    max_retries = 3
    for attempt in range(max_retries):
        try:
            logger.info(f"Попытка {attempt + 1}/{max_retries}")
            response = requests.post(url, headers=headers, json=data, timeout=30)

            if response.status_code == 200:
                result = response.json()
                generated_text = result['choices'][0]['message']['content']
                logger.info(f"Успешный ответ от DeepSeek: {generated_text}")
                return generated_text
            else:
                logger.error(f"Ошибка API! Код: {response.status_code}, Ответ: {response.text}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка сети на попытке {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return None
        except Exception as e:
            logger.error(f"Неожиданная ошибка на попытке {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return None

    logger.error("Все попытки запроса к DeepSeek завершились неудачно")
    return None