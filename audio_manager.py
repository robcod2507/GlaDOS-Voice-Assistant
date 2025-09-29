# audio_manager.py
import threading
import logging

logger = logging.getLogger(__name__)

class AudioManager:
    def __init__(self):
        self.is_active = False
        self.lock = threading.Lock()
        self.activation_time = 0
        logger.info("AudioManager инициализирован")

    def activate(self):
        with self.lock:
            self.is_active = True
            self.activation_time = threading.time_ns()  # Высокая точность времени
            logger.info("Режим прослушивания активирован")

    def deactivate(self):
        with self.lock:
            self.is_active = False
            self.activation_time = 0
            logger.info("Режим прослушивания деактивирован")

    def is_audio_active(self):
        with self.lock:
            return self.is_active

    def get_activation_duration(self):
        """Возвращает время в наносекундах с момента активации"""
        with self.lock:
            if self.is_active and self.activation_time > 0:
                return threading.time_ns() - self.activation_time
            return 0

audio_manager = AudioManager()