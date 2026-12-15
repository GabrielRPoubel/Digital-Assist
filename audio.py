import collections
import queue
import threading
import numpy as np
import sounddevice as sd

from config import Config


def _rms(chunk: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(chunk), dtype=np.float64)))


def record_handsfree() -> np.ndarray:
    """Escuta o microfone continuamente e retorna o áudio assim que o usuário termina de falar."""
    sample_rate = Config.SAMPLE_RATE
    block_duration = 0.05  # 50 ms
    block_size = int(sample_rate * block_duration)

    pre_roll_blocks = int(0.35 / block_duration)
    silence_blocks_needed = int(Config.SILENCE_DURATION / block_duration)
    min_speech_blocks = int(Config.MIN_SPEECH_DURATION / block_duration)

    audio_queue: queue.Queue[np.ndarray] = queue.Queue()

    def callback(indata, frames, time_info, status):
        audio_queue.put(indata[:, 0].copy())

    pre_roll: collections.deque[np.ndarray] = collections.deque(maxlen=pre_roll_blocks)
    recorded: list[np.ndarray] = []
    speaking = False
    speech_blocks = 0
    silence_blocks = 0

    with sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="float32",
        blocksize=block_size,
        callback=callback,
    ):
        while True:
            chunk = audio_queue.get()
            level = _rms(chunk)

            if not speaking:
                pre_roll.append(chunk)
                if level >= Config.SILENCE_THRESHOLD:
                    speaking = True
                    speech_blocks = 1
                    silence_blocks = 0
                    recorded.extend(pre_roll)
                    pre_roll.clear()
            else:
                recorded.append(chunk)
                if level >= Config.SILENCE_THRESHOLD:
                    speech_blocks += 1
                    silence_blocks = 0
                else:
                    silence_blocks += 1
                    if silence_blocks >= silence_blocks_needed:
                        if speech_blocks >= min_speech_blocks:
                            return np.concatenate(recorded, axis=0)
                        # Ruído curto ignorado; volta a aguardar fala
                        speaking = False
                        recorded.clear()
                        speech_blocks = 0
                        silence_blocks = 0


def record_ptt() -> np.ndarray:
    """Modo Push-to-Talk simples: aperte Enter para começar e Enter para parar."""
    input("\n[Pressione ENTER para falar...] ")
    print("🎙️  Gravando... (pressione ENTER para parar)")

    frames: list[np.ndarray] = []
    stop_event = threading.Event()

    def callback(indata, frame_count, time_info, status):
        if not stop_event.is_set():
            frames.append(indata[:, 0].copy())

    with sd.InputStream(
        samplerate=Config.SAMPLE_RATE,
        channels=1,
        dtype="float32",
        callback=callback,
    ):
        input()
        stop_event.set()

    if not frames:
        return np.array([], dtype=np.float32)
    return np.concatenate(frames, axis=0)


def record_audio() -> np.ndarray:
    if Config.INPUT_MODE == "ptt":
        return record_ptt()
    return record_handsfree()
