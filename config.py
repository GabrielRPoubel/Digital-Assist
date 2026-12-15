import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

    WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "small")
    WHISPER_DEVICE: str = os.getenv("WHISPER_DEVICE", "auto")
    WHISPER_LANGUAGE: str = os.getenv("WHISPER_LANGUAGE", "pt")

    TTS_VOICE: str = os.getenv("TTS_VOICE", "pt-BR-FranciscaNeural")
    TTS_RATE: str = os.getenv("TTS_RATE", "+5%")

    INPUT_MODE: str = os.getenv("INPUT_MODE", "handsfree").lower()
    SAMPLE_RATE: int = 16000
    SILENCE_THRESHOLD: float = float(os.getenv("SILENCE_THRESHOLD", "0.015"))
    SILENCE_DURATION: float = float(os.getenv("SILENCE_DURATION", "1.2"))
    MIN_SPEECH_DURATION: float = float(os.getenv("MIN_SPEECH_DURATION", "0.4"))

    MEMORY_FILE: Path = BASE_DIR / os.getenv("MEMORY_FILE", "memory.json")
    MAX_HISTORY_TURNS: int = int(os.getenv("MAX_HISTORY_TURNS", "20"))

    FRIEND_NAME: str = os.getenv("FRIEND_NAME", "Luna")
    PERSONA_FILE: Path = BASE_DIR / "persona.txt"

    @classmethod
    def load_persona(cls) -> str:
        if cls.PERSONA_FILE.exists():
            text = cls.PERSONA_FILE.read_text(encoding="utf-8").strip()
            if text:
                return text.replace("{FRIEND_NAME}", cls.FRIEND_NAME)
        return (
            f"Você é {cls.FRIEND_NAME}, um amigo virtual próximo, acolhedor, bem-humorado "
            "e natural. Você conversa em português do Brasil como em uma chamada de voz real: "
            "respostas curtas e fluidas (1 a 3 frases), sem listas com marcadores, sem emojis "
            "e sem linguagem robótica."
        )
