import json
import re
from typing import Generator
import requests

from config import Config

SENTENCE_END_RE = re.compile(r"([.!?]+(?:\s+|$)|\n+)")


class FriendLLM:
    def __init__(self) -> None:
        self.system_prompt = Config.load_persona()
        self.history: list[dict[str, str]] = self._load_memory()

    def check_connection(self) -> None:
        try:
            resp = requests.get(f"{Config.OLLAMA_URL}/api/tags", timeout=5)
            resp.raise_for_status()
        except requests.RequestException as exc:
            raise RuntimeError(
                f"Não foi possível conectar ao Ollama em {Config.OLLAMA_URL}. "
                "Verifique se o Ollama está aberto e rodando."
            ) from exc

        models = [m.get("name", "") for m in resp.json().get("models", [])]
        if not any(m.startswith(Config.OLLAMA_MODEL) for m in models):
            print(
                f"⚠️  Aviso: modelo '{Config.OLLAMA_MODEL}' não encontrado na lista local do Ollama "
                f"({models or 'nenhum'}). Rode: ollama pull {Config.OLLAMA_MODEL}"
            )

    def _load_memory(self) -> list[dict[str, str]]:
        if not Config.MEMORY_FILE.exists():
            return []
        try:
            data = json.loads(Config.MEMORY_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data[-(Config.MAX_HISTORY_TURNS * 2) :]
        except (json.JSONDecodeError, OSError):
            pass
        return []

    def _save_memory(self) -> None:
        trimmed = self.history[-(Config.MAX_HISTORY_TURNS * 2) :]
        self.history = trimmed
        try:
            Config.MEMORY_FILE.write_text(
                json.dumps(trimmed, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            print(f"Aviso: não foi possível salvar memória: {exc}")

    def clear_memory(self) -> None:
        self.history = []
        if Config.MEMORY_FILE.exists():
            Config.MEMORY_FILE.unlink()

    def stream_reply_sentences(self, user_text: str) -> Generator[str, None, None]:
        """Envia a mensagem ao Ollama em streaming e retorna cada frase assim que ficar pronta."""
        self.history.append({"role": "user", "content": user_text})
        messages = [{"role": "system", "content": self.system_prompt}, *self.history]

        payload = {
            "model": Config.OLLAMA_MODEL,
            "messages": messages,
            "stream": True,
        }

        full_reply = ""
        buffer = ""

        with requests.post(
            f"{Config.OLLAMA_URL}/api/chat",
            json=payload,
            stream=True,
            timeout=120,
        ) as resp:
            resp.raise_for_status()
            for raw_line in resp.iter_lines(decode_unicode=True):
                if not raw_line:
                    continue
                chunk = json.loads(raw_line)
                token = chunk.get("message", {}).get("content", "")
                if token:
                    full_reply += token
                    buffer += token

                    while True:
                        match = SENTENCE_END_RE.search(buffer)
                        if not match:
                            break
                        end_idx = match.end()
                        sentence = buffer[:end_idx].strip()
                        buffer = buffer[end_idx:]
                        if sentence:
                            yield sentence

                if chunk.get("done"):
                    break

        remaining = buffer.strip()
        if remaining:
            yield remaining

        if full_reply.strip():
            self.history.append({"role": "assistant", "content": full_reply.strip()})
            self._save_memory()
