# Inference Report — Chatterbox Next v3.2

> **Histórico.** Estado atual: [RELEASE_REPORT_v3.2.4.md](RELEASE_REPORT_v3.2.4.md).

> **v3.2.1:** os status abaixo descrevem a v3.2. A execução real posterior está em [TTS_VALIDATION_REPORT.md](TTS_VALIDATION_REPORT.md).

- **Data:** `2026-12-27`
- **Ambiente:** Linux `x86_64`, Python `3.11.2`, `cpu_only`, sem `torch`, sem `chatterbox-tts`, sem internet no shell e sem pesos locais.

## Resultados reais

| Teste | Modelo alvo | Status | Motivo / Evidência |
| --- | --- | --- | --- |
| Inferência TTS real (original) | `chatterbox-original-0.1.2` | **BLOCKED** | Faltam `chatterbox-tts`, `torch` e pesos locais (`allow_download=False`). |
| Inferência TTS real (multilíngue) | `chatterbox-multilingual-v3` | **BLOCKED** | Faltam `chatterbox-tts` (source para `t3_model="v3"`), `torch` e pesos locais. |
| Inferência TTS real (`pt-BR`) | `chatterbox-multilingual-pt-br` | **BLOCKED** | Checkpoint ~2,0 GB não presente; download automático desabilitado por segurança. |
| Harness unitário com loader injetado | Mock controlado | **PASS** (unitário) | **Não** conta como inferência real — valida apenas o fluxo de verificação WAV e RTF do engine. |

## Script reproduzível para execução em ambiente real

```bash
python3 scripts/validate_tts_real.py --mode original --device auto --allow-download --output out_en.wav --out-json reports/tts_real_en.json
python3 scripts/validate_tts_real.py --mode multilingual --language-id pt --text "Olá, tudo bem?" --device auto --allow-download --output out_ptbr.wav --out-json reports/tts_real_ptbr.json
```
