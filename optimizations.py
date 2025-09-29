# optimizations.py
import threading
import time
import logging
from functools import lru_cache

logger = logging.getLogger(__name__)


class PerformanceOptimizer:
    def __init__(self):
        self.cache = {}
        self.preload_resources()

    def preload_resources(self):
        """Предзагрузка часто используемых ресурсов"""
        logger.info("Предзагрузка ресурсов...")

        # Предзагрузка моделей в отдельных потоках
        threading.Thread(target=self._preload_tts, daemon=True).start()
        threading.Thread(target=self._preload_stt, daemon=True).start()

    def _preload_tts(self):
        try:
            import tts
            # Предзагрузка TTS модели
            tts.model.apply_tts(text="тест", speaker=tts.speaker, sample_rate=tts.sample_rate)
            logger.info("TTS модель предзагружена")
        except Exception as e:
            logger.error(f"Ошибка предзагрузки TTS: {e}")

    def _preload_stt(self):
        try:
            import stt
            # STT модель уже загружается при инициализации
            logger.info("STT модель предзагружена")
        except Exception as e:
            logger.error(f"Ошибка предзагрузки STT: {e}")

    @lru_cache(maxsize=100)
    def cached_command_match(self, text, commands):
        """Кэширование результатов поиска команд"""
        from fuzzywuzzy import process, fuzz

        if not text.strip():
            return None, 0

        best_match, score = process.extractOne(text, commands, scorer=fuzz.partial_ratio)
        return best_match, score


# Глобальный оптимизатор
optimizer = PerformanceOptimizer()