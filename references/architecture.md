# Architecture & Chatterbox Studio Blueprint

## 1. Layered skill & engine architecture

Chatterbox Next separates **knowledge/governance** (`SKILL.md`, `references/`), **runnable stdlib tooling** (`modules/`), **automated verification** (`tests/`), and **generated evidence** (`reports/`).

When evolving a Chatterbox Python codebase or building **Chatterbox Studio**, keep the synthesis engine strictly decoupled from any GUI or HTTP layer:

```text
chatterbox_next_runtime/
├── core/
│   ├── types.py             # BackendCapabilities, VoiceProfile, SynthesisRequest, SynthesisResult
│   ├── registry.py          # Explicit backend selection (no silent fallback)
│   ├── text/                # Per-language normalizer, lexicon overrides, safe chunker
│   ├── audio/               # Objective QA, silence trim, cosine fade, optional LUFS master
│   ├── provenance.py        # PerTh verification + sidecar .meta.json writer
│   └── jobs.py              # Resumable batch queue + SHA-256 cache_key + atomic temp writes
├── backends/
│   ├── legacy_012.py        # Original chatterbox-0.1.2 English TTS compatibility adapter
│   ├── multilingual_v3.py   # Multilingual V3 adapter (25 languages/dialects)
│   ├── single_lang_pack.py  # Dedicated packs (pt-BR, pt-PT, es-ES, es-MX, zh, hi)
│   ├── turbo_nano.py        # Turbo (350M) / Nano (110M) adapter (inline tags)
│   ├── flash.py             # Block-diffusion streaming adapter (separate package)
│   └── vc.py                # Voice conversion adapter (distinct task="vc")
├── api/                     # Optional local HTTP/REST layer (bind 127.0.0.1 default)
├── cli/                     # CLI wrapper calling core only
└── studio/                  # Optional complementary GUI (never replaces the skill/CLI)
```

## 2. Chatterbox Studio (future complementary GUI)

See `modules/creator_lab/studio_spec.py` for the machine-readable modular contract covering all 10 planned panels:

1. **Dashboard / Main Panel** — active backend, hardware profile, watermark status, recent projects.
2. **Model Selector** — verified official vs. community badges, license badge (MIT vs. LTX-2 Community), supported languages, download/revision status.
3. **Voice Configuration** — authorized voice profile list, consent badge/expiration warning, reference clip QA (duration, SNR/clipping), VC vs. TTS separation.
4. **Text Input & Preflight** — language selector (`pt-BR` default), lexicon preview, chunk preview, inline tag validator (flags `[laugh]` if backend lacks tag support).
5. **Generation Controls** — backend-declared parameters only (`exaggeration`, `cfg_weight`, `temperature`, `top_p`, `min_p`, `repetition_penalty`, `seed`), chunk/token guardrails, progress bar & cancel.
6. **Playback & A/B Compare** — waveform preview, side-by-side Take A vs. Take B, objective metrics panel from `audio_quality.analyzer`.
7. **History & Take Approval** — deterministic `cache_key`, model revision, seed, `draft` / `approved` / `rejected` state, instant regenerate.
8. **Export Manager** — atomic WAV export, optional `-16`/`-23 LUFS` master copy (raw take preserved), JSON provenance sidecar, subtitles labeled `measured` vs. `estimated`.
9. **Diagnostics Panel** — live output from `hardware_lab.diagnostics`, PerTh watermarker check, dependency conflicts, `PASS`/`FAIL`/`BLOCKED`/`UNVERIFIED` self-test.
10. **Project Manager** — scenes, characters, branching game dialogue, batch render queue, retry failed segments independently.

## 3. Deterministic caching & resumable jobs

Key every segment artifact on:

`sha256(canonical_json(backend_id, model_id, model_revision, language, normalized_text, lexicon_hash, speaker_id, reference_audio_sha256, generation_params, seed, sample_rate, engine_version))`

State machine: `pending -> running -> done | failed | skipped`. Always write to a temp file and `os.replace()` into place only after validating finite samples and non-empty output.
