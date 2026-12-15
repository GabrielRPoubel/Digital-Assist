import asyncio
import os
import queue
import tempfile
import threading
import time
import edge_tts
import pygame

from config import Config


class TextToSpeech:
    """Sintetiza frases com Edge-TTS em paralelo e reproduz em sequência via pygame."""

    def __init__(self) -> None:
        pygame.mixer.init()
        self._text_queue: queue.Queue[str | None] = queue.Queue()
        self._audio_queue: queue.Queue[str | None] = queue.Queue()
        self._stop_event = threading.Event()

        self._synth_thread = threading.Thread(target=self._synth_worker, daemon=True)
        self._play_thread = threading.Thread(target=self._play_worker, daemon=True)
        self._synth_thread.start()
        self._play_thread.start()

    def speak(self, text: str) -> None:
        clean = text.strip()
        if clean:
            self._text_queue.put(clean)

    def wait_until_done(self) -> None:
        self._text_queue.join()
        self._audio_queue.join()

    def stop(self) -> None:
        self._stop_event.set()
        pygame.mixer.music.stop()
        self._drain_queue(self._text_queue)
        self._drain_queue(self._audio_queue)
        self._stop_event.clear()

    def shutdown(self) -> None:
        self.stop()
        self._text_queue.put(None)
        self._audio_queue.put(None)
        pygame.mixer.quit()

    @staticmethod
    def _drain_queue(q: queue.Queue) -> None:
        while True:
            try:
                item = q.get_nowait()
                if isinstance(item, str) and os.path.exists(item):
                    try:
                        os.remove(item)
                    except OSError:
                        pass
                q.task_done()
            except queue.Empty:
                break

    def _synth_worker(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        while True:
            text = self._text_queue.get()
            if text is None:
                self._text_queue.task_done()
                break
            try:
                if not self._stop_event.is_set():
                    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
                    tmp_path = tmp.name
                    tmp.close()

                    communicate = edge_tts.Communicate(
                        text=text,
                        voice=Config.TTS_VOICE,
                        rate=Config.TTS_RATE,
                    )
                    loop.run_until_complete(communicate.save(tmp_path))
                    self._audio_queue.put(tmp_path)
            except Exception as exc:
                print(f"⚠️  Erro no TTS: {exc}")
            finally:
                self._text_queue.task_done()
        loop.close()

    def _play_worker(self) -> None:
        while True:
            audio_path = self._audio_queue.get()
            if audio_path is None:
                self._audio_queue.task_done()
                break
            try:
                if not self._stop_event.is_set() and os.path.exists(audio_path):
                    pygame.mixer.music.load(audio_path)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy() and not self._stop_event.is_set():
                        time.sleep(0.05)
                    pygame.mixer.music.unload()
            except Exception as exc:
                print(f"⚠️  Erro ao reproduzir áudio: {exc}")
            finally:
                if os.path.exists(audio_path):
                    try:
                        os.remove(audio_path)
                    except OSError:
                        pass
                self._audio_queue.task_done()
