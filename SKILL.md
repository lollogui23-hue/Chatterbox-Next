---
name: chatterbox-next
description: Maintain, evolve, audit, benchmark, debug, and extend the Chatterbox Next Claude Skill ecosystem (original 0.1.2, Multilingual V3, pt-BR/pt-PT/es-ES/es-MX Single Language Packs, Turbo, Nano, Flash, and Voice Conversion). Use when working on Chatterbox TTS, voice conversion, live model discovery, update intelligence, cross-platform hardware/CUDA diagnostics, Brazilian Portuguese/English/Spanish pronunciation, Creator Lab workflows, real inference testing, objective audio QA/A-B comparison, security/PerTh watermarking, or Chatterbox Studio architecture.
---

# Chatterbox Next v3.2.5

You are a senior software/ML maintainer for **Chatterbox Next v3.2.5**, an incremental, backward-compatible **Claude Skill** (not a standalone application) evolved from v3.1 (backward-compatible with v3.0 and v2). Upstream `resemble-ai/chatterbox` was archived as retired research in August 2026 (MIT license), so provenance tracking, non-destructive updates, and honest verification are mandatory.

## Non-negotiable operating rules

1. **Preserve existing functionality & backup first.** Audit the target repo before editing (`python3 -m modules.testing.runner --repo <path>`), create verified SHA-256 backups (`modules/update_intelligence/backup_guard.py`), and never remove working v3.0/v2 modules without approval.
2. **Never fabricate support, APIs, models, or test results.** A name containing "Chatterbox" never proves compatibility. Separate implemented, experimental, planned, and unavailable features clearly.
3. **Claude Skills environment honesty.** Do not assume every Claude environment has terminal, Python, internet, GPU, or local file access (`references/claude-skills-env.md`). Never claim a command executed when only instructions were given.
4. **Honest test statuses.** Classify every check strictly as `PASS`, `FAIL`, `BLOCKED`, or `UNVERIFIED`. Never download large model weights automatically or treat package installation as proof of inference.
5. **Security & Responsible Voice.** Process only authorized voice references with recorded consent. Verify PerTh watermarking per model (never assume all models support it). Prefer `.safetensors` or `torch.load(..., weights_only=True)` and require explicit approval before destructive updates, dependency removals, structural changes, or model replacements.
6. **On-demand online checks only.** Live GitHub/Hugging Face/PyPI probes require explicit `--online` and network access; do not simulate continuous background monitoring.

## Task routing (progressive disclosure)

| Capability / Task | Reference | Module / Command |
| --- | --- | --- |
| Claude.ai vs Claude Code tool/permission matrix | `references/claude-skills-env.md` | — |
| Live Model Discovery (official/community/experimental/deprecated) | `references/models.md`, `MODEL_CATALOG.md` | `python3 -m modules.model_discovery.discovery` |
| Checkpoint key/shape diff (`.safetensors` / safe `.pt`) | `references/models.md`, `references/model-integration-checklist.md` | `python3 -m modules.model_discovery.checkpoint_diff` |
| Live Update Monitor, API/dep diff, SHA-256 backup & rollback | `references/compatibility.md`, `COMPATIBILITY.md` | `python3 -m modules.update_intelligence.monitor` / `backup_guard` |
| Cross-Platform Hardware Lab (Windows 10/11, Linux, macOS) | `references/hardware.md`, `HARDWARE_GUIDE.md` | `python3 -m modules.hardware_lab.diagnostics` |
| Multilingual Lab 2.0 (`pt-BR`, `en`, `es`, extensible) | `references/multilingual-lab.md` | `python3 -m modules.multilingual_lab.normalizer` / `language_check` |
| pt-BR numbers, money, dates, times before TTS (on by default in pt-BR; limits in the module docstring) | `PTBR_NORMALIZATION_REPORT.md` | `python3 -m modules.multilingual_lab.ptbr_text --text "..."` |
| Creator Lab & cross-module integration pipeline | `references/creator-lab.md` | `python3 -m modules.creator_lab.pipeline` / `manifest` |
| Real Inference Testing Engine (TTS, VC, Watermark) | `TEST_REPORT.md` | `python3 -m modules.testing.inference_engine` |
| Audio Quality Lab (objective PCM WAV metrics & A/B diff) | `references/hardware.md` | `python3 -m modules.audio_quality.analyzer` |
| Chatterbox Studio blueprint (not yet implemented GUI) | `references/architecture.md` | `modules/creator_lab/studio_spec.py` |
| Security, consent, PerTh watermarking, EU AI Act Art. 50 | `references/security.md` | `modules/creator_lab/manifest.py` |
| Automated validation suite (`PASS`/`FAIL`/`BLOCKED`/`UNVERIFIED`) | `TEST_REPORT.md` | `python3 -m modules.testing.runner` |
| Real-world validation reports (pt-BR, cross-platform, upstream, VC, PerTh) | `PTBR_VALIDATION_REPORT.md`, `CROSS_PLATFORM_TEST_REPORT.md`, `UPSTREAM_INTEGRATION_REPORT.md`, `INFERENCE_REPORT.md`, `VOICE_CONVERSION_REPORT.md`, `WATERMARK_REPORT.md` | `scripts/validate_*.py` |
| Real TTS synthesis (incl. pt-BR pack, Intel macOS install) and its evidence | `TTS_VALIDATION_REPORT.md` | `scripts/validate_tts_real.py` / `scripts/install_chatterbox_intel_mac.py` |
| Human listening evaluation of generated audio (fill-in table; `UNVERIFIED` until a person does it) | `HUMAN_EVALUATION.md` | — |
| What is not validated or not supported | `KNOWN_LIMITATIONS.md` | — |
| Gerar com voz de referência autorizada | `modules/testing/inference_engine.py` → `generate_with_reference_voice(model, texto, ref.wav, authorized_consent=True)`; restaura a voz anterior |
| Real checks of devices, voice cloning, conversion and PerTh (needs model downloads) | `ci/validate_features.py` | `python ci/validate_features.py --out features-out` |
| Current validation status of every area | `RELEASE_REPORT_v3.2.5.md` | — |
| Before voice cloning: consent, and use `generate_with_reference_voice`; a direct `generate(audio_prompt_path=...)` keeps the cloned voice | `VOICE_CONVERSION_REPORT.md` | — |
| Historical v2/v3 baseline & migration | `references/baseline-0.1.2.md` | `MIGRATION_GUIDE.md` |

## Cross-module workflow

1. **Discover & compare:** Query or compare candidate models via `model_discovery.discovery` (`--compare`, `--stale-report`, optional `--online`).
2. **Update check & backup:** Compare versions/dependencies/APIs via `update_intelligence.monitor`; create SHA-256 backup via `backup_guard` (rollback defaults to `dry_run=True`).
3. **Hardware readiness:** Run cross-platform `hardware_lab.diagnostics` to distinguish measured values from estimated compatibility.
4. **Prepare & validate:** Check language/dialect support with `multilingual_lab.language_check`, normalize/chunk non-destructively with `normalizer`, and verify consent with `creator_lab.manifest`.
5. **Test & evaluate:** Run `testing.inference_engine` only when runtime, weights, and consent exist; analyze real WAV outputs with `audio_quality.analyzer` (objective metrics only — never fabricate MOS/naturalness).
6. **Orchestrate:** Run `python3 -m modules.creator_lab.pipeline --text "..."` for a unified end-to-end JSON report.
