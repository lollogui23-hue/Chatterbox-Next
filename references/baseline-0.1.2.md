# Historical baseline: chatterbox-0.1.2 archive (Preserved from v2)

This note describes the original ZIP supplied for Chatterbox Next. It is a **historical baseline**, not proof of the latest upstream state. See `MODEL_CATALOG.md` and `COMPATIBILITY.md` for newer releases (`0.1.7`, Multilingual V3, Single Language Packs, Turbo, Nano, Flash) and the August 2026 upstream archival status.

## Files inspected in original supplied archive

- `README.md`
- `pyproject.toml`
- `src/chatterbox/tts.py`
- `src/chatterbox/vc.py`

## Observed package metadata

- Package: `chatterbox-tts`
- Version: `0.1.2`
- Python requirement in metadata: `>=3.9` (newer upstream README recommends Python 3.11 for dependency compatibility).
- Core pinned dependencies include `torch==2.6.0`, `torchaudio==2.6.0`, `transformers==4.46.3`, and `diffusers==0.29.0`.
- Model repository constant in the inspected TTS and VC modules: `ResembleAI/chatterbox`.

## Observed TTS structure

`src/chatterbox/tts.py` defines:
- `ChatterboxTTS`
- `Conditionals`
- `punc_norm`
- `from_local`, `from_pretrained`, `prepare_conditionals`, and `generate`

Uses T3, S3Gen, `EnTokenizer`, a voice encoder, and Perth watermarking. `generate` accepts text plus `exaggeration`, `cfg_weight`, `temperature`, `top_p`, `min_p`, `repetition_penalty`, and optional audio prompt path.

## Observed voice-conversion structure

`src/chatterbox/vc.py` defines `ChatterboxVC`, with `from_local`, `from_pretrained`, `set_target_voice`, and `generate` (S3Gen + target voice reference).

## Important cautions (preserved)

- Does not prove compatibility with Multilingual V3, `pt-BR`/`pt-PT`/`es-ES`/`es-MX`, Turbo, Nano, or Flash checkpoints.
- `0.1.2` uses `EnTokenizer`; multilingual checkpoints require a multilingual tokenizer/vocab.
- Preserve and verify Perth watermarking (`references/security.md`).

## Baseline commands

```bash
python3 -m modules.hardware_lab.diagnostics
python3 -m modules.testing.runner --repo .
```
