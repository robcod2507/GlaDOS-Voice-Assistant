# open_programm.py
import os
import config
from fuzzywuzzy import process, fuzz
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

label_dir = config.PROGGRAM_LIST

def find_best_match(text, choices, threshold=40):
    if not text.strip() or not choices:
        return None, 0

    best_match, score = process.extractOne(text, choices, scorer=fuzz.partial_ratio)
    logger.debug(f"Поиск совпадения программы: '{text}' -> '{best_match}' (score: {score})")

    if score >= threshold:
        return best_match, score
    return None, score

def open_program(program_name):
    logger.info(f"Поиск программы: {program_name}")
    try:
        path = Path(label_dir)
        if not path.exists():
            logger.error(f"Папка не найдена: {label_dir}")
            return False

        files = [f.name for f in path.iterdir() if f.is_file()]
        if not files:
            logger.error(f"В папке нет файлов: {label_dir}")
            return False

        logger.debug(f"Найдены файлы: {files}")
        best_match, score = find_best_match(program_name, files)

        if best_match:
            file_path = path / best_match
            logger.info(f"Запуск программы: {file_path}")
            try:
                os.startfile(file_path)
                logger.info(f"Программа запущена: {best_match}")
                return True
            except Exception as e:
                logger.error(f"Ошибка запуска программы: {e}")
                return False
        else:
            logger.warning(f"Программа не найдена: {program_name} (лучшее совпадение: {score}%)")
            return False

    except Exception as e:
        logger.error(f"Ошибка при открытии программы: {e}")
        return False

def list_all_programs():
    try:
        path = Path(label_dir)
        if path.exists() and path.is_dir():
            files = [f.name for f in path.iterdir() if f.is_file()]
            logger.info(f"Доступные программы: {files}")
            return files
        else:
            logger.error(f"Папка недоступна: {label_dir}")
            return []
    except Exception as e:
        logger.error(f"Ошибка получения списка программ: {e}")
        return []