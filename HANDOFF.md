# Handoff — Digital Assist

Este documento resume o que já foi construído neste repositório e orienta a próxima IA (na máquina de testes do usuário) sobre como continuar a partir daqui.

---

## 1. Contexto e Hardware Alvo
- **Objetivo:** Criar um **amigo virtual por voz** 100% gratuito, *local-first* e de baixa latência (sem avatar/vídeo).
- **PC de destino:** Ryzen 5 4600, **RTX 2060 12GB** e 16GB RAM DDR4 (Windows).
- **Orçamento estimado de VRAM:**
  - `qwen2.5:7b` no Ollama (quantizado Q4): ~4,7 GB
  - `faster-whisper` (`small`, `int8_float16` em CUDA): ~0,8 GB
  - `Edge-TTS`: 0 GB (roda via rede, gratuito, sem GPU)
  - **Total:** ~5,5 GB de 12 GB disponíveis (folga confortável).

---

## 2. O que já foi feito
A estrutura base do projeto está pronta, com sintaxe validada e versionada na branch `main`:

- `config.py` / `.env.example`: Carregamento de variáveis de ambiente (modelo Ollama, Whisper, voz TTS, limiares do microfone, memória e nome do amigo).
- `persona.txt`: Prompt de sistema configurado para respostas curtas, naturais, em PT-BR e sem markdown/emojis (otimizado para leitura em voz alta).
- `audio.py`: Captura de microfone com `sounddevice` em dois modos:
  - `handsfree`: detecção automática de fala/silêncio (RMS) com *pre-roll* de 0,35s.
  - `ptt`: *Push-to-Talk* (pressionar Enter para gravar e parar).
- `stt.py`: Transcrição com `faster-whisper` tentando GPU (`cuda` / `int8_float16`) primeiro e fazendo fallback automático para CPU (`int8`).
- `llm.py`: Comunicação com Ollama (`/api/chat`) em **streaming frase por frase**, para reduzir a latência da primeira fala, + memória persistente em `memory.json` (últimos 20 turnos).
- `tts.py`: Síntese em paralelo com `edge-tts` e fila de reprodução com `pygame.mixer` (enquanto uma frase toca, a próxima já é sintetizada).
- `main.py`: Loop principal integrando tudo, exibindo tempos de transcrição e latência até a primeira frase.
- `README.md` e `requirements.txt`: Documentação de instalação e dependências.

---

## 3. O que a IA na outra máquina deve fazer a seguir

1. **Verificar o ambiente local:**
   - Checar Python (3.10–3.12), CUDA/driver NVIDIA (`nvidia-smi`), e se o **Ollama** está instalado e rodando.
   - Baixar o modelo escolhido no Ollama (padrão: `ollama pull qwen2.5:7b`).
2. **Instalar dependências:**
   - Criar `.venv`, ativar e rodar `pip install -r requirements.txt`.
   - Confirmar se o `faster-whisper` consegue carregar em `cuda` (se faltar `cublas`/`cudnn` no Windows, orientar ou instalar `nvidia-cublas-cu12` e `nvidia-cudnn-cu12` via pip).
3. **Calibrar o áudio e fazer o primeiro teste real:**
   - Testar microfone e saída de áudio com `python main.py`.
   - Ajustar `SILENCE_THRESHOLD` e `SILENCE_DURATION` no `.env` conforme o ruído ambiente do usuário.
4. **Evoluções sugeridas após o primeiro teste funcionar:**
   - Implementar **interrupção em tempo real (*barge-in*)** para cortar a fala do TTS caso o usuário comece a falar por cima.
   - Substituir o VAD simples por **Silero VAD** (via ONNX) caso o ambiente tenha ruído de fundo (teclado, ventilador, TV).
   - Adicionar opção de **TTS 100% offline** (`Kokoro` ou `Piper`) se o usuário quiser eliminar a dependência de internet do `Edge-TTS`.
   - Criar uma interface web simples ou tray icon no Windows, se desejado.

---

## 4. Perguntas para fazer ao usuário antes de começar os ajustes

Antes de instalar ou modificar o código, pergunte ao usuário:

1. **Fone ou caixa de som?** Você vai usar fone de ouvido/headset ou caixas de som? *(Com caixas de som, o modo `handsfree` pode captar o eco da própria IA e precisar de `ptt` ou cancelamento de eco).*
2. **Personalidade e voz:** Qual nome, gênero/voz (`Francisca`, `Thalita`, `Antonio` ou outra) e estilo de personalidade você quer para o seu amigo virtual (mais descontraído, sarcástico, calmo, focado em algum assunto)?
3. **100% offline ou Edge-TTS está ok?** Tudo bem usar `Edge-TTS` (gratuito e voz muito natural, mas precisa de internet) ou você prefere um TTS 100% offline rodando na sua GPU/CPU?
4. **Modo de conversa:** Prefere testar primeiro no modo automático (*hands-free*) ou apertando uma tecla (*Push-to-Talk*)?
5. **Interrupção (*barge-in*) e memória:** Quer prioridade em poder interromper a IA no meio da fala, ou em melhorar a memória de longo prazo (lembrar fatos sobre você entre conversas)?
6. **Interface:** Por enquanto o terminal está ótimo para testar, ou você já quer evoluir para uma interface gráfica/web depois do primeiro teste?
