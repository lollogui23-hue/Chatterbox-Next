# Voice Conversion Report — Chatterbox Next v3.2

- **Data:** `2026-12-27`
- **Suporte oficial identificado:** Sim — o ecossistema Chatterbox inclui a classe separada **`ChatterboxVC`** (API `ChatterboxVC.from_pretrained(device)` baseada em `S3Gen`), independente dos entry points de TTS (`ChatterboxTTS` / `ChatterboxMultilingualTTS`).
- **Status de execução nesta VM:** **BLOCKED**.

## Motivos do status `BLOCKED`

1. `chatterbox-tts` e `torch` não estão instalados neste ambiente.
2. Não existem arquivos de áudio de origem/alvo autorizados com consentimento registrado (`authorized_consent=True`).
3. Não há permissão/rede no shell para baixar os checkpoints `S3Gen` (~pesados).

## Regras preservadas

- TTS **não** é tratado como Voice Conversion.
- `modules/testing/inference_engine.py` exige declaração explícita de tarefa `"vc"` no catálogo e `authorized_consent=True` antes de tentar executar.
