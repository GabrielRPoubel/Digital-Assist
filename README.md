# Amigo Virtual (100% Gratuito e Local-First)

Assistente de conversa por voz em tempo real rodando localmente no seu PC com:
- **STT (Ouvir):** `faster-whisper` (rodando na GPU via CUDA com fallback para CPU)
- **LLM (Pensar):** `Ollama` com streaming frase por frase + memória persistente em JSON
- **TTS (Falar):** `Edge-TTS` (gratuito, vozes neurais naturais em PT-BR, zero VRAM)
- **Áudio:** `sounddevice` (modo *hands-free* automático ou *Push-to-Talk*)

## Hardware de Referência (RTX 2060 12GB + 16GB RAM)
Com 12GB de VRAM, você consegue rodar o **Whisper** e o **LLM** simultaneamente na GPU com folga:
- `qwen2.5:7b` (Ollama Q4): ~4.7 GB VRAM
- `faster-whisper small` (`int8_float16`): ~0.8 GB VRAM
- `Edge-TTS`: 0 GB VRAM
- **Total:** ~5.5 GB de 12 GB VRAM

---

## Como instalar e rodar no Windows

### 1. Instale o Ollama e baixe o modelo
1. Baixe e instale o Ollama em: https://ollama.com/download
2. No terminal (PowerShell), baixe o modelo recomendado:
   ```powershell
   ollama pull qwen2.5:7b
   ```
   *(Alternativas boas em português: `llama3.1:8b` ou `gemma2:9b`)*

### 2. Configure o projeto Python
```powershell
git clone <URL_DO_SEU_REPOSITORIO>
cd amigo-virtual

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 3. Configure o `.env` (opcional)
Copie o arquivo de exemplo caso queira personalizar nome, voz, modelo ou sensibilidade do microfone:
```powershell
Copy-Item .env.example .env
```

Você também pode editar o arquivo `persona.txt` para mudar completamente a personalidade do seu amigo virtual.

### 4. Execute
Certifique-se de que o Ollama está aberto e rode:
```powershell
python main.py
```

---

## Dicas de ajuste
- **Microfone muito sensível / pegando ruído de fundo?** Aumente `SILENCE_THRESHOLD` no `.env` (ex.: de `0.015` para `0.03`) ou mude `INPUT_MODE=ptt` para usar *Push-to-Talk* (apertar Enter para gravar).
- **Quer mudar a voz?** No `.env`, troque `TTS_VOICE` para:
  - `pt-BR-FranciscaNeural` (feminina)
  - `pt-BR-ThalitaMultilingualNeural` (feminina, mais expressiva)
  - `pt-BR-AntonioNeural` (masculina)
- **Quer zerar a memória?** Apague o arquivo `memory.json`.
