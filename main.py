import sys
import time

from audio import record_audio
from config import Config
from llm import FriendLLM
from stt import SpeechToText
from tts import TextToSpeech


def main() -> None:
    print("=" * 55)
    print(f"  Amigo Virtual: {Config.FRIEND_NAME}")
    print(f"  LLM: {Config.OLLAMA_MODEL} | Whisper: {Config.WHISPER_MODEL} | Modo: {Config.INPUT_MODE}")
    print("=" * 55)

    llm = FriendLLM()
    try:
        llm.check_connection()
    except RuntimeError as exc:
        print(f"\n❌ {exc}")
        sys.exit(1)

    stt = SpeechToText()
    tts = TextToSpeech()

    print(f"\n✅ Tudo pronto! Pode conversar com {Config.FRIEND_NAME}.")
    print("   (Pressione Ctrl+C a qualquer momento para encerrar)\n")

    try:
        while True:
            if Config.INPUT_MODE == "handsfree":
                print("🎙️  Ouvindo...")

            audio = record_audio()
            if audio.size == 0:
                continue

            t0 = time.perf_counter()
            user_text = stt.transcribe(audio)
            stt_time = time.perf_counter() - t0

            if not user_text:
                continue

            print(f"\n🧑 Você ({stt_time:.2f}s): {user_text}")

            if user_text.lower().strip(" .!?") in ("sair", "encerrar", "tchau encerrar"):
                tts.speak("Até mais! Foi ótimo conversar com você.")
                tts.wait_until_done()
                break

            print(f"🤖 {Config.FRIEND_NAME}: ", end="", flush=True)
            t1 = time.perf_counter()
            first_sentence = True

            try:
                for sentence in llm.stream_reply_sentences(user_text):
                    if first_sentence:
                        first_latency = time.perf_counter() - t1
                        first_sentence = False
                    print(sentence, end=" ", flush=True)
                    tts.speak(sentence)
            except Exception as exc:
                print(f"\n⚠️  Erro ao gerar resposta: {exc}")
                continue

            print()
            tts.wait_until_done()
            if not first_sentence:
                print(f"   [1ª frase em {first_latency:.2f}s]\n")

    except KeyboardInterrupt:
        print("\n\n👋 Encerrando conversa...")
    finally:
        tts.shutdown()


if __name__ == "__main__":
    main()
