# stt.py
import json
import pyaudio
from vosk import Model, KaldiRecognizer
import config
import time
import numpy as np
import logging

logger = logging.getLogger(__name__)


class STTEngine:
    def __init__(self):
        try:
            if config.STT_VAR == 0:
                self.model = Model('model-smal')
            else:
                self.model = Model('vosk-model-ru-0.42')

            self.rec = KaldiRecognizer(self.model, 16000)
            self.p = pyaudio.PyAudio()
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=4000,  # Уменьшен размер буфера для быстрого отклика
                input_device_index=None
            )
            self.stream.start_stream()
            logger.info("STT модуль готов")
        except Exception as e:
            logger.error(f"Ошибка инициализации STT: {e}")
            raise

    def listen_for_command(self, timeout=8, silence_timeout=1.5):  # Уменьшены таймауты
        logger.info("Прослушивание команды...")
        start_time = time.time()
        last_speech_time = time.time()
        speech_started = False
        final_result = ""

        while time.time() - start_time < timeout:
            try:
                data = self.stream.read(2000, exception_on_overflow=False)  # Уменьшен размер читаемых данных
                if len(data) == 0:
                    continue

                audio_data = np.frombuffer(data, dtype=np.int16)
                volume = np.sqrt(np.mean(audio_data ** 2))

                if volume > 500:
                    last_speech_time = time.time()
                    if not speech_started:
                        speech_started = True
                        logger.debug("Речь обнаружена")

                if self.rec.AcceptWaveform(data):
                    result = json.loads(self.rec.Result())
                    if result.get('text', '').strip():
                        final_result = result['text']
                        logger.debug(f"Распознанный текст: {final_result}")

                partial = json.loads(self.rec.PartialResult())
                if partial.get('partial', '').strip():
                    logger.debug(f"Частичный результат: {partial['partial']}")

                if speech_started and (time.time() - last_speech_time > silence_timeout):
                    final = json.loads(self.rec.FinalResult())
                    if final.get('text', '').strip():
                        final_result = final['text']
                    logger.info(f"Фраза завершена: {final_result}")
                    return final_result

            except Exception as e:
                logger.error(f"Ошибка в STT: {e}")
                time.sleep(0.05)  # Уменьшена задержка

        if final_result:
            final = json.loads(self.rec.FinalResult())
            result_text = final.get('text', '').strip() or final_result
            logger.info(f"Таймаут, возврат результата: {result_text}")
            return result_text

        logger.warning("Таймаут, команда не распознана")
        return None

    def close(self):
        try:
            self.stream.stop_stream()
            self.stream.close()
            self.p.terminate()
            logger.info("Ресурсы STT освобождены")
        except Exception as e:
            logger.error(f"Ошибка закрытия STT: {e}")


stt_engine = STTEngine()