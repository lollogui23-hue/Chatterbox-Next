# Compatibility & Migration Rules

See `COMPATIBILITY.md` and `MIGRATION_GUIDE.md` for full matrices and upgrade steps.

## Key compatibility boundaries

1. **Historical `0.1.2` vs. Multilingual V3:**
   - `0.1.2` loads `EnTokenizer` and fixed English checkpoint paths; Multilingual V3 uses `mtl_tts` / `ChatterboxMultilingualTTS` and a multilingual tokenizer/vocab. Keep separate adapters.
2. **Release-tag gap upstream:**
   - `resemble-ai/chatterbox` only tagged `v0.1.2` on GitHub Releases (June 2025), while subsequent features (`.safetensors` migration PR #81, CPU/MPS PR #35, Min_P PR #155, Turbo PR #380, Multilingual V3, Nano, fine-tuning) landed on `master` and PyPI (`chatterbox-tts` up to `0.1.7`, March 2026). Always pin commit SHAs or exact wheel versions — never rely on `main`/`master` floating refs.
3. **Checkpoint format transition:**
   - Upstream migrated from `.pt` to `.safetensors` in PR #81/#82. Prefer `.safetensors` in new tooling and retain safe `weights_only=True` inspection only when `.pt` is required.
4. **Dialect packs (`pt-BR` vs `pt-PT`, `es-MX` vs `es-ES`):**
   - Never silently swap dialects. Report unsupported regional tags clearly.
5. **Skill v2 -> v3.0 preservation:**
   - All original v2 reference files (`baseline-0.1.2.md`, `model-integration-checklist.md`, `multilingual-lab.md`, `creator-lab.md`) remain present and updated additively.
   - Original v2 ZIP archive is backed up unchanged before any upgrade.
