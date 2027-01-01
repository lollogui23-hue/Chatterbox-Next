# PT-BR Validation Report — Chatterbox Next v3.2

> **Histórico.** Estado atual: [RELEASE_REPORT_v3.2.4.md](RELEASE_REPORT_v3.2.4.md).

> **v3.2.1:** os status abaixo descrevem a v3.2. A execução real posterior está em [TTS_VALIDATION_REPORT.md](TTS_VALIDATION_REPORT.md).

- **Data:** `2026-12-27`
- **Modelo oficial identificado:** `ResembleAI/Chatterbox-Multilingual-pt-br` (`language_id="pt"`, locale `pt-BR`)
- **Metadata verificada (Hugging Face):**
  - Checkpoint base: `t3_137400.pth.tar` (step `137400`, `292` tensors, `float32`, text embedding `(2454, 1024)`, speech embedding `(8194, 1024)`).
  - Tamanho aproximado: `2.143.990.296` bytes (~2,0 GB).
  - SHA-256: `074aaf65255eb9cb960288f7cc72e09d3b5008f6e0b14868c0d4e5b0bd7cbb6c`.
  - Space oficial de demonstração: `ResembleAI/Chatterbox-Multilingual-TTS-pt-br`.

## Status separado por camada

| Camada | Status | Evidência |
| --- | --- | --- |
| Preflight automático de texto (`scripts/validate_ptbr_real.py`) | **PASS** | 7 categorias do corpus `pt-BR` normalizadas, segmentadas e analisadas sem falhas. |
| Síntese real de áudio `pt-BR` | **BLOCKED** | VM sem `chatterbox-tts`, `torch`, GPU e sem autorização/rede para baixar ~2,0 GB de pesos. |
| Avaliação humana (pronúncia, naturalidade, prosódia) | **UNVERIFIED** | Depende de áudio real gerado e ouvido por falantes nativos de português brasileiro. |

## Corpus reproduzível (`scripts/validate_ptbr_real.py`)

Cobre:
1. Frases curtas (`short_greeting`)
2. Frases longas (`long_narrative`)
3. Pontuação e acentuação (`punctuation_accents`)
4. Números e moeda `R$` (`numbers_currency`)
5. Datas e horas (`dates_times`)
6. Perguntas e entonação (`questions_intonation`)
7. Homógrafos ambíguos (`sede`, `colher`) (`homographs`)

## Como executar validação real

```bash
python3 scripts/validate_ptbr_real.py --out reports/ptbr_preflight.json
python3 scripts/validate_tts_real.py --mode multilingual --language-id pt --text "Olá, tudo bem?" --allow-download --output ptbr_test.wav
```

> Nunca afirmar que a pronúncia em português brasileiro está correta apenas porque um arquivo `.wav` foi gerado.
