# main.py
import logging
import os
import time
import threading
from datetime import datetime
from fuzzywuzzy import process, fuzz

import config
import stt
import tts
import commands
import souns
import wake_world
from audio_manager import audio_manager
from ai_questions import ask_deepseek
import open_programm
import weather
from optimizations import optimizer


# Настройка логирования
def setup_logging():
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S.log")
    log_path = os.path.join(log_dir, log_filename)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )


class VoiceAssistant:
    def __init__(self):
        self.running = False
        self.command_thread = None
        self.all_commands = []
        for command_key, phrases in config.CMD_LIST.items():
            self.all_commands.extend(phrases)
        self.logger = logging.getLogger(__name__)
        self.logger.info("VoiceAssistant инициализирован")

        # Кэш для быстрого доступа
        self.command_cache = {}
        self.last_processing_time = 0
        self.processing_delay = 0.1  # Минимальная задержка между обработкой команд

    def find_best_match(self, text, threshold=60):
        if not text.strip():
            return None, 0

        # Используем кэшированную версию для производительности
        best_match, score = optimizer.cached_command_match(text, tuple(self.all_commands))
        self.logger.debug(f"Поиск совпадения: '{text}' -> '{best_match}' (score: {score})")

        if score >= threshold:
            return best_match, score
        return None, score

    def get_command_type(self, matched_phrase):
        # Используем кэш для быстрого поиска
        if matched_phrase in self.command_cache:
            return self.command_cache[matched_phrase]

        for command_key, phrases in config.CMD_LIST.items():
            if matched_phrase in phrases:
                self.command_cache[matched_phrase] = command_key
                return command_key
        return None

    def extract_command_text(self, command_lower, trigger_phrases):
        for phrase in trigger_phrases:
            if phrase in command_lower:
                return command_lower.replace(phrase, '', 1).strip()
        return command_lower.strip()

    def process_command(self, command):
        # Защита от слишком частой обработки команд
        current_time = time.time()
        if current_time - self.last_processing_time < self.processing_delay:
            return False
        self.last_processing_time = current_time

        self.logger.info(f"Обработка команды: {command}")
        command_lower = command.lower()

        # ВОПРОС К AI
        if any(phrase in command_lower for phrase in config.CMD_LIST['ask_ai']):
            question = self.extract_command_text(command_lower, config.CMD_LIST['ask_ai'])
            if question:
                self.logger.info(f"Запрос к AI: {question}")

                # Запускаем в отдельном потоке чтобы не блокировать основной
                def ask_ai_thread():
                    answer = ask_deepseek(question)
                    if answer:
                        self.logger.info(f"Ответ AI: {answer}")
                        tts.glados_speak(answer)
                    else:
                        self.logger.error("Не удалось получить ответ от AI")
                        souns.random_eror()

                threading.Thread(target=ask_ai_thread, daemon=True).start()
            else:
                self.logger.warning("Не распознан вопрос для AI")
                souns.random_eror()
            return True

        # ПЕЧАТЬ ТЕКСТА
        if any(phrase in command_lower for phrase in config.CMD_LIST['write']):
            text = self.extract_command_text(command_lower, config.CMD_LIST['write'])
            if text:
                self.logger.info(f"Печать текста: {text}")
                commands.write(text)
                souns.random_completed()
            else:
                self.logger.warning("Не распознан текст для печати")
                souns.random_eror()
            return True

        # ЗАПУСК ПРОГРАММЫ
        if any(phrase in command_lower for phrase in config.CMD_LIST['start_program']):
            program_name = self.extract_command_text(command_lower, config.CMD_LIST['start_program'])
            if program_name:
                self.logger.info(f"Запуск программы: {program_name}")
                souns.random_opening()
                open_programm.open_program(program_name)
            else:
                self.logger.warning("Не распознано название программы")
                souns.random_eror()
            return True

        # УСТАНОВКА ГРОМКОСТИ
        if any(phrase in command_lower for phrase in config.CMD_LIST['set_volume']):
            volume_text = self.extract_command_text(command_lower, config.CMD_LIST['set_volume'])
            if volume_text:
                self.logger.info(f"Установка громкости: {volume_text}")
                result = commands.set_volume_by_words(volume_text)
                self.logger.info(result)
            else:
                self.logger.warning("Не указана громкость")
                souns.random_eror()
            return True

        # ОБЫЧНЫЕ КОМАНДЫ
        best_match, score = self.find_best_match(command_lower)
        if best_match:
            command_type = self.get_command_type(best_match)
            self.logger.info(f"Выполнение команды: {command_type}")

            if command_type == 'open_browser':
                commands.browser()
                souns.random_opening()
                return True
            elif command_type == 'open_youtube':
                commands.youtube()
                souns.random_opening()
                return True
            elif command_type == 'joke':
                souns.random_joke()
                return True
            elif command_type == 'ctime':
                time_str = commands.time_to_words_simple()
                tts.glados_speak(time_str)
                return True
            elif command_type == 'music_start_stop':
                commands.music_start_stop()
                return True
            elif command_type == 'music_next':
                commands.music_next()
                return True
            elif command_type == 'music_previous':
                commands.music_previous()
                return True
            elif command_type == 'volume_up':
                commands.volume_up()
                return True
            elif command_type == 'volume_down':
                commands.volume_down()
                return True
            elif command_type == 'volume_mute':
                commands.volume_mute()
                return True
            elif command_type == 'weather':
                weather_str = weather.wheather_str()
                tts.glados_speak(weather_str)
                return True
            elif command_type == 'help':
                help_text = "умею открывать браузер, ютуб, рассказывать шутки, говорить время, управлять музыкой, устанавливать громкость, открывать программы, печатать текст и отвечать на вопросы"
                tts.glados_speak(config.NAME + weather.num_to_word(config.VER) + help_text)
                return True

        self.logger.warning(f"Команда не распознана: {command}")
        souns.random_eror()
        return False

    def command_listener(self):
        self.logger.info("Запуск прослушивателя команд")
        while self.running:
            if audio_manager.is_audio_active():
                souns.random_listening()

                command = stt.stt_engine.listen_for_command(timeout=8)  # Уменьшен таймаут

                if command:
                    self.process_command(command)
                else:
                    self.logger.warning("Команда не распознана (таймаут)")
                    souns.random_eror()

                audio_manager.deactivate()
                wake_world.wake_detector.clear_queue()

            time.sleep(0.05)  # Уменьшена задержка

    def start(self):
        self.logger.info("Запуск голосового ассистента")
        self.running = True

        souns.random_hi()
        self.logger.info("Система готова. Скажите wake word для активации.")

        wake_world.wake_detector.start_listening()

        self.command_thread = threading.Thread(target=self.command_listener, daemon=True)
        self.command_thread.start()

        try:
            while self.running:
                if wake_world.wake_detector.check_wake_word():
                    if not audio_manager.is_audio_active():
                        audio_manager.activate()
                        self.logger.info("Wake word обнаружен, активация режима команд")

                time.sleep(0.03)  # Уменьшена задержка для более быстрого отклика

        except KeyboardInterrupt:
            self.logger.info("Завершение работы по запросу пользователя")
        except Exception as e:
            self.logger.error(f"Ошибка в основном цикле: {e}")
        finally:
            self.stop()

    def stop(self):
        self.logger.info("Остановка голосового ассистента")
        self.running = False
        wake_world.wake_detector.stop_listening()
        wake_world.wake_detector.close()
        stt.stt_engine.close()
        self.logger.info("Ассистент остановлен")


def main():
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("=== ЗАПУСК СИСТЕМЫ GLaDOS ===")

    assistant = VoiceAssistant()
    try:
        assistant.start()
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
    finally:
        logger.info("=== ЗАВЕРШЕНИЕ РАБОТЫ СИСТЕМЫ ===")


if __name__ == "__main__":
    main()