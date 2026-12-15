import numpy as np
from faster_whisper import WhisperModel

from config import Config


class SpeechToText:
    def __init__(self) -> None:
        self.model = self._load_model()

    def _load_model(self) -> WhisperModel:
        device = Config.WHISPER_DEVICE.lower()
        model_name = Config.WHISPER_MODEL

        if device in ("auto", "cuda"):
            try:
                print(f"Carregando Whisper '{model_name}' na GPU (CUDA)...")
                model = WhisperModel(model_name, device="cuda", compute_type="int8_float16")
                print("Whisper carregado na GPU com sucesso.")
                return model
            except Exception as exc:
                if device == "cuda":
                    raise RuntimeError(f"Falha ao iniciar Whisper em CUDA: {exc}") from exc
                print(f"CUDA indisponível para Whisper ({exc}). Usando CPU...")

        print(f"Carregando Whisper '{model_name}' na CPU (int8)...")
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        print("Whisper carregado na CPU.")
        return model

    def transcribe(self, audio: np.ndarray) -> str:
        if audio.size == 0:
            return ""

        segments, _ = self.model.transcribe(
            audio,
            language=Config.WHISPER_LANGUAGE,
            beam_size=1,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 400},
        )
        text = " ".join(seg.text.strip() for seg in segments).strip()
        return text
