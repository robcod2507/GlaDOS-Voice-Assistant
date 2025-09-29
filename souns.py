# souns.py
import os
import random
import time
from pathlib import Path
from typing import Union
import pygame
import logging

logger = logging.getLogger(__name__)


class SoundPlayer:
    def __init__(self):
        try:
            pygame.mixer.init()
            pygame.init()
            logger.info("SoundPlayer инициализирован")
        except Exception as e:
            logger.error(f"Ошибка инициализации SoundPlayer: {e}")

    def __del__(self):
        try:
            pygame.mixer.quit()
        except:
            pass

    def play_mp3(self, sound_path: Union[str, Path]) -> bool:
        try:
            sound_path = Path(sound_path)
            if not sound_path.exists():
                logger.error(f"Файл не существует: {sound_path}")
                return False

            pygame.mixer.music.load(str(sound_path))
            pygame.mixer.music.play()
            logger.debug(f"Воспроизведение: {sound_path.name}")

            while pygame.mixer.music.get_busy():
                time.sleep(0.1)

            return True
        except pygame.error as e:
            logger.error(f"Ошибка pygame: {e}")
            return False
        except Exception as e:
            logger.error(f"Ошибка воспроизведения: {e}")
            return False

    def stop_playback(self):
        pygame.mixer.music.stop()

    def set_volume(self, volume: float):
        pygame.mixer.music.set_volume(max(0.0, min(1.0, volume)))


def get_random_audio_file(sounds_dir: Union[str, Path]) -> Path:
    try:
        sounds_path = Path(sounds_dir)
        if not sounds_path.exists():
            raise ValueError(f"Директория не существует: {sounds_dir}")

        audio_extensions = {'.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac'}
        audio_files = [
            f for f in sounds_path.iterdir()
            if f.is_file() and f.suffix.lower() in audio_extensions
        ]

        if not audio_files:
            raise ValueError(f"В директории нет аудиофайлов: {sounds_dir}")

        return random.choice(audio_files)
    except Exception as e:
        logger.error(f"Ошибка получения случайного аудиофайла: {e}")
        raise


def play_random_sound(sounds_dir: Union[str, Path], volume: float = 0.7) -> bool:
    try:
        audio_file = get_random_audio_file(sounds_dir)
        logger.debug(f"Воспроизведение случайного звука: {audio_file.name}")

        player = SoundPlayer()
        player.set_volume(volume)
        success = player.play_mp3(audio_file)

        if not success:
            logger.error(f"Не удалось воспроизвести: {audio_file.name}")

        return success
    except Exception as e:
        logger.error(f"Ошибка воспроизведения случайного звука: {e}")
        return False


def list_audio_files(sounds_dir: Union[str, Path]):
    sounds_path = Path(sounds_dir)
    if not sounds_path.exists() or not sounds_path.is_dir():
        logger.error(f"Директория не существует: {sounds_dir}")
        return

    audio_extensions = {'.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac'}
    audio_files = [
        f for f in sounds_path.iterdir()
        if f.is_file() and f.suffix.lower() in audio_extensions
    ]

    logger.info(f"Аудиофайлы в {sounds_dir}: {len(audio_files)}")


def play_specific_sound(sound_path: Union[str, Path], volume: float = 0.7) -> bool:
    try:
        player = SoundPlayer()
        player.set_volume(volume)
        return player.play_mp3(sound_path)
    except Exception as e:
        logger.error(f"Ошибка воспроизведения конкретного звука: {e}")
        return False


def play_random_sounds(sounds_directory):
    logger.debug(f"Воспроизведение случайных звуков из: {sounds_directory}")
    list_audio_files(sounds_directory)
    success = play_random_sound(sounds_directory, volume=0.8)

    if success:
        logger.debug("Воспроизведение завершено успешно")
    else:
        logger.error("Ошибка воспроизведения")


def random_hi():
    logger.debug("Воспроизведение приветствия")
    play_random_sounds('sounds/hi')


def random_joke():
    logger.debug("Воспроизведение шутки")
    play_random_sounds('sounds/jokes')


def random_eror():
    logger.debug("Воспроизведение звука ошибки")
    play_random_sounds('sounds/eror')


def random_deactivation():
    logger.debug("Воспроизведение звука деактивации")
    play_random_sounds('sounds/deactivation')


def random_completed():
    logger.debug("Воспроизведение звука завершения")
    play_random_sounds('sounds/completed')


def random_opening():
    logger.debug("Воспроизведение звука открытия")
    play_random_sounds('sounds/opening')


def random_listening():
    logger.debug("Воспроизведение звука прослушивания")
    play_random_sounds('sounds/min_answer')