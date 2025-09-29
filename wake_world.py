# wake_world.py
import pvporcupine
import pyaudio
import struct
import time
import threading
import queue
import logging

logger = logging.getLogger(__name__)

class WakeWordDetector:
    def __init__(self):
        try:
            self.handle = pvporcupine.create(
                access_key='nXwCeFWYwLr9Aktb5kVqaQDSZm9mYEEOHqGFlFMIHbcr4o1GQkk4Cg==',
                keyword_paths=['Gladys_en_windows_v3_0_0.ppn'],
            )

            self.pa = pyaudio.PyAudio()
            self.audio_stream = self.pa.open(
                rate=self.handle.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=self.handle.frame_length
            )

            self.wake_queue = queue.Queue()
            self.is_listening = False
            self.listener_thread = None
            logger.info("Детектор wake word инициализирован")
        except Exception as e:
            logger.error(f"Ошибка инициализации wake word детектора: {e}")
            raise

    def _listen_loop(self):
        logger.info("Запуск цикла прослушивания wake word")
        while self.is_listening:
            try:
                pcm = self.audio_stream.read(self.handle.frame_length, exception_on_overflow=False)
                pcm = struct.unpack_from("h" * self.handle.frame_length, pcm)
                keyword_index = self.handle.process(pcm)

                if keyword_index >= 0:
                    logger.info("Wake word обнаружен")
                    self.wake_queue.put(True)

                time.sleep(0.01)
            except Exception as e:
                logger.error(f"Ошибка в прослушивании wake word: {e}")
                time.sleep(0.1)

    def start_listening(self):
        if not self.is_listening:
            self.is_listening = True
            self.listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
            self.listener_thread.start()
            logger.info("Фоновое прослушивание wake word запущено")

    def stop_listening(self):
        self.is_listening = False
        if self.listener_thread:
            self.listener_thread.join(timeout=1.0)
        logger.info("Фоновое прослушивание wake word остановлено")

    def check_wake_word(self):
        try:
            return self.wake_queue.get_nowait()
        except queue.Empty:
            return False

    def wait_for_wake_word(self, timeout=None):
        try:
            return self.wake_queue.get(timeout=timeout)
        except queue.Empty:
            return False

    def clear_queue(self):
        while not self.wake_queue.empty():
            try:
                self.wake_queue.get_nowait()
            except queue.Empty:
                break
        logger.debug("Очередь wake word очищена")

    def close(self):
        self.stop_listening()
        try:
            self.audio_stream.close()
            self.pa.terminate()
            self.handle.delete()
            logger.info("Ресурсы wake word детектора освобождены")
        except Exception as e:
            logger.error(f"Ошибка при закрытии wake word детектора: {e}")

wake_detector = WakeWordDetector()