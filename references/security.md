# Security & Responsible Voice

## Core safeguards (preserved & expanded from v2)

1. **Authorized voice use only:** Require documented consent metadata (`consent.status` in `{"self_owned", "authorized"}`, `holder`, `scope`, `recorded_at`, optional `expires_at`) for every speaker profile in Creator Lab and Voice Conversion workflows. Reject `unknown`, `denied`, or expired consents.
2. **Anti-impersonation & misuse prevention:** Refuse deceptive impersonation, fraud, slanderous synthetic audio, or bypassing voice authentication systems.
3. **Dubbing rights:** Require `source_rights_confirmed: true` for dubbing workflows in addition to target voice authorization.
4. **Provenance & PerTh watermarking:**
   - Upstream Chatterbox models embed `perth.PerthImplicitWatermarker` by default.
   - Verify at runtime that `PerthImplicitWatermarker()` is non-`None` (see upstream `resemble-ai/Perth#7` missing-dependency gotcha).
   - Never silently disable, strip, or skip watermarking. Record `watermark_status: "applied" | "unavailable" | "unsupported"` honestly in sidecars.
   - Re-check watermark survival after aggressive mastering, denoising, or lossy re-encoding.
5. **Synthetic content disclosure:** Plan for machine-readable marking and listener disclosure where required (e.g., **EU AI Act Article 50**, effective August 2026, and local laws).
6. **Checkpoint & pickle safety:**
   - Prefer `.safetensors`.
   - Use `torch.load(..., weights_only=True)` whenever `.pt`/`.pth` inspection is required.
   - Refuse untrusted pickle deserialization by default (`modules/model_discovery/checkpoint_diff.py` requires explicit `--allow-torch`).
7. **Temporary file & voice data hygiene:**
   - Store reference voice recordings and temporary synthesis files inside a dedicated local project directory with restrictive permissions (`0700` dir / `0600` files where supported).
   - Use atomic temp writes and delete failed temp files in `try/finally` blocks.
   - Keep `*.wav`, `*.mp3`, `*.flac`, `*.pt`, `*.pth`, `*.safetensors`, `*.onnx`, and `speakers/` out of git (`.gitignore`).
8. **Network & credential hygiene:**
   - Never print, log, embed, or commit HF tokens, API keys, or `.env` files.
   - Bind local Studio/API servers to `127.0.0.1` by default — never `0.0.0.0` without explicit opt-in and authentication warning.
   - Validate all uploaded/referenced paths against the allowed project root (`resolved.is_relative_to(root)`) to block path traversal.
   - Do not add hidden telemetry or cloud uploads.
