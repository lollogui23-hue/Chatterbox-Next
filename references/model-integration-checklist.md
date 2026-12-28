# Model checkpoint integration checklist (v3.0, evolved from v2)

Use for every model backend before integrating or declaring support.

## Source, license & provenance
- [ ] Official vs. community repository clearly classified (`MODEL_CATALOG.md`).
- [ ] Model card, intended use, and maintenance status reviewed (check for archived/deprecated repos).
- [ ] License checked explicitly (note: `DramaBox` is **LTX-2 Community License**, NOT MIT).
- [ ] Exact commit SHA (`revision`), file list, sizes, and SHA-256 checksums recorded.
- [ ] Shared companion assets identified (e.g., `pt-BR` V3 pack reuses base components from `ResembleAI/chatterbox`).

## Architecture compatibility
- [ ] Model class matches checkpoint family (`ChatterboxTTS` vs `ChatterboxMultilingualTTS` vs Turbo/Nano/Flash).
- [ ] State-dict keys & tensor shapes compared with `python3 -m modules.model_discovery.checkpoint_diff`.
- [ ] Missing/unexpected keys explicitly enumerated and justified (never silence with `strict=False`).
- [ ] Tokenizer vocab and S3 speech vocab match (e.g., `pt-BR` V3 pack notes T3 vocab `2454`, S3 vocab `8194`).
- [ ] Paralinguistic tags verified against tokenizer (Turbo issue `#557`: verify individual tags before exposing).
- [ ] Conditioning format, sample rate (`model.sr`), and generation parameter names/ranges match.

## Runtime & security
- [ ] Prefer `.safetensors`; use `torch.load(..., weights_only=True)` when `.pt`/`.pth` is unavoidable.
- [ ] CPU, CUDA, MPS/ROCm, and fallback paths assessed via `modules/hardware_lab/diagnostics.py`.
- [ ] Memory/VRAM and dtype stability (FP32 vs BF16/FP16) documented on named hardware.
- [ ] PerTh watermarker checked (`PerthImplicitWatermarker() is not None`).
- [ ] Actionable loading errors (missing asset, vocab mismatch, unsupported language).

## Priority language validation (`pt-BR`, `en`, `es`, verified others)
- [ ] `pt-BR`: accents (`ã, õ, ç, á, é, í, ó, ú, â, ê, ô`), `R$`, comma decimals, `DD/MM/YYYY`, `14h30`, `1º/2ª`, abbreviations (`Sr.`, `Dr.`, `Av.`, `etc.`), acronyms (`PIX`, `SUS`, `ONU`, `IBGE`, `CPF`), Brazilian names, homographs (`sede`, `colher`, `acordo`, `gosto`), no `pt-PT` drift.
- [ ] `en`: contractions, numbers/currency, acronyms, inline tags (Turbo/Nano only).
- [ ] `es`: `ñ`, `¿...?`, `¡...!`, accents, `es-MX` vs `es-ES` dialect clarity.
- [ ] Long multi-sentence text, sentence boundaries, and runaway/hallucination checks.

## Tests & evidence
- [ ] Offline unit tests pass (`python3 -m unittest discover -s tests -v`).
- [ ] Opt-in integration test runs with user-provided local weights.
- [ ] Objective audio QA run with `modules/audio_quality/analyzer.py`.
- [ ] Native human listening pass completed before claiming naturalness.
- [ ] Results recorded strictly as `PASS` / `FAIL` / `BLOCKED` / `UNVERIFIED`.
