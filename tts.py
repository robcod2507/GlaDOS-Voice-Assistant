# tts.py
import torch
import sounddevice as sd
import numpy as np
from pydub import AudioSegment
from pydub.effects import speedup, low_pass_filter
import time
import logging

logger = logging.getLogger(__name__)

language = 'ru'
model_id = 'v3_1_ru'
sample_rate = 48000
device = torch.device('cpu')
speaker = 'xenia'
put_accent = True
put_yo = True

try:
    model, example_text = torch.hub.load(
        repo_or_dir='snakers4/silero-models',
        model='silero_tts',
        language=language,
        speaker=model_id
    )
    model.to(device)
    logger.info("Модель Silero TTS успешно загружена")
except Exception as e:
    logger.error(f"Ошибка загрузки модели TTS: {e}")
    exit()

def apply_glados_effect(audio_tensor, sr):
    try:
        if isinstance(audio_tensor, torch.Tensor):
            audio_numpy = audio_tensor.cpu().numpy()
        else:
            audio_numpy = audio_tensor

        if np.max(np.abs(audio_numpy)) > 1.0:
            audio_numpy = audio_numpy / np.max(np.abs(audio_numpy))

        audio_int16 = (audio_numpy * 32767).astype(np.int16)
        audio_bytes = audio_int16.tobytes()

        audio_segment = AudioSegment(
            data=audio_bytes,
            sample_width=2,
            frame_rate=sr,
            channels=1
        )

        faster_audio = speedup(audio_segment, playback_speed=1.1, chunk_size=150, crossfade=25)
        lowered_pitch = faster_audio._spawn(faster_audio.raw_data, overrides={
            "frame_rate": int(faster_audio.frame_rate * (2 ** (-3 / 12)))
        })
        lowered_pitch = lowered_pitch.set_frame_rate(sr)

        filtered_audio = low_pass_filter(lowered_pitch, cutoff=1800)
        final_audio = low_pass_filter(filtered_audio, cutoff=4000)

        raw_audio = np.array(final_audio.get_array_of_samples()).astype(np.float32) / 32767.0
        return raw_audio

    except Exception as e:
        logger.error(f"Ошибка применения эффектов GLaDOS: {e}")
        if isinstance(audio_tensor, torch.Tensor):
            return audio_tensor.cpu().numpy()
        return audio_tensor

def simple_glados_effect(audio_tensor, sr):
    try:
        if isinstance(audio_tensor, torch.Tensor):
            audio_numpy = audio_tensor.cpu().numpy()
        else:
            audio_numpy = audio_tensor

        audio_numpy = audio_numpy / np.max(np.abs(audio_numpy))
        original_length = len(audio_numpy)
        new_length = int(original_length * 0.9)

        x_old = np.linspace(0, 1, original_length)
        x_new = np.linspace(0, 1, new_length)
        audio_fast = np.interp(x_new, x_old, audio_numpy)

        from scipy import signal
        b, a = signal.butter(4, 0.8, 'low')
        audio_filtered = signal.filtfilt(b, a, audio_fast)

        return audio_filtered

    except Exception as e:
        logger.error(f"Ошибка упрощенных эффектов: {e}")
        if isinstance(audio_tensor, torch.Tensor):
            return audio_tensor.cpu().numpy()
        return audio_tensor

def glados_speak(text):
    logger.info(f"TTS: {text}")
    try:
        audio = model.apply_tts(
            text=text,
            speaker=speaker,
            sample_rate=sample_rate,
            put_accent=put_accent,
            put_yo=put_yo
        )

        try:
            glados_audio = apply_glados_effect(audio, sample_rate)
        except Exception as e:
            logger.warning(f"Не удалось применить сложные эффекты: {e}")
            glados_audio = simple_glados_effect(audio, sample_rate)

        sd.play(glados_audio, samplerate=sample_rate)
        sd.wait()
        time.sleep(0.5)

    except Exception as e:
        logger.error(f"Ошибка TTS: {e}")