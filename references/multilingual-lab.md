# Multilingual Lab 2.0 (evolved from v2)

## Priority order

1. **Português brasileiro (`pt-BR`)** — default user experience when a verified `pt-BR` backend is active.
2. **English (`en`)** — Original `0.1.2`, Turbo (350M), Nano (110M), Flash, and Multilingual V3.
3. **Spanish (`es` / `es-MX` / `es-ES`)** — Multilingual V3 and dedicated Single Language Packs.
4. **Other verified languages** — only languages explicitly listed in the verified Multilingual V3 / backend specification (`MODEL_CATALOG.md`). Never claim native support without technical evidence.

## Capabilities & tooling

- **Language & dialect verification:** `python3 -m modules.multilingual_lab.language_check --backend <id> --language <tag>` — blocks silent fallback (e.g., never silently swaps `pt-PT` for `pt-BR`, `es-ES` for `es-MX`, or `en` for `pt-BR`).
- **Non-destructive normalization, lexicon & chunking:** `python3 -m modules.multilingual_lab.normalizer --language pt-BR --text "..." --lexicon modules/multilingual_lab/lexicon_ptbr.example.json` — preserves UTF-8 NFC, detects currency (`R$`, `$`, `€`), comma vs. dot decimals, dates (`DD/MM/YYYY`), times (`14h30`), ordinals (`1º`, `2ª`, `°`), abbreviations, acronyms, homographs, English loanwords, and inline paralinguistic tags.
- **Phonetic / pronunciation problem detection:** flags potential `pt-BR` homographs (`sede`, `colher`, `gosto`, `acordo`, `jogo`), degree/ordinal confusion, mixed-language terms, and missing diacritics patterns for human listening review.
- **Regression fixture suite:** `modules/multilingual_lab/regression_suite.json` covering `pt-BR`, `en`, and `es`.
- **Cross-model comparison:** pair with `modules/audio_quality/analyzer.py --compare <wav_a> <wav_b>` for objective metrics and blind native-speaker listening for prosody/dialect fidelity.

## Guardrails

- Keep translation strictly separate from synthesis — never silently translate or rewrite user scripts.
- Keep language selection, normalization, tokenizer behavior, and voice conditioning cleanly separated.
- Reference audio accent matters: cloning a `pt-PT` reference clip can induce European accent drift on `pt-BR` output.
- Record `language`, `backend_id`, `model_id`, `model_revision`, `lexicon_hash`, and `sample_rate` in every output sidecar.
- Per-segment mixed-language tags are permitted **only** when the backend declares `supports_language_tag=true`.
- Report language limitations and vendor-vs-local CER honestly (e.g., Resemble's June 2026 vendor-reported V3 CER noted `pt` base `3.85%` vs. dialect packs `3.01–3.77%`, `es` base `2.89%` vs. `0.28–0.55%` — **not** reproduced locally here).
