#!/usr/bin/env python3
"""Reproducible real TTS inference validator (Chatterbox Next v3.2).

Run this script on a local machine where ``chatterbox-tts`` and ``torch``
are installed and weights are authorized for download or already cached.

Prerequisites:
    - Python >= 3.10 (3.11 recommended per upstream README)
    - ``torch==2.6.0``, ``torchaudio==2.6.0``, ``chatterbox-tts`` (or source checkout)
    - For ``t3_model="v3"`` or ``nano=True``, install from GitHub source (not PyPI 0.1.7)
    - Fix for Perth watermark bug: ``pip install "setuptools<82"`` or Perth git master

Safety:
    - Does NOT download model weights unless ``--allow-download`` is explicitly passed.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from modules.audio_quality import analyzer as audio_qa  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate real Chatterbox TTS inference.")
    parser.add_argument("--mode", choices=("original", "multilingual", "turbo"), default="original")
    parser.add_argument("--language-id", default="pt", help="Language ID for multilingual mode (e.g., pt, en, es).")
    parser.add_argument("--text", default="Olá, este é um teste real de síntese de voz.")
    parser.add_argument("--device", default="auto", choices=("auto", "cuda", "mps", "cpu"))
    parser.add_argument("--output", type=Path, default=Path("tts_validation_out.wav"))
    parser.add_argument("--allow-download", action="store_true", help="Explicitly permit downloading model weights (~2 GB).")
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    if not args.allow_download:
        report: Dict[str, Any] = {
            "status": "BLOCKED",
            "reason": "Auto-download disabled. Re-run with --allow-download on a machine with authorized runtime/weights.",
            "mode": args.mode,
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 2

    try:
        import torch  # type: ignore
        import torchaudio  # type: ignore
        from chatterbox.tts import ChatterboxTTS  # type: ignore
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS  # type: ignore
    except ImportError as exc:
        print(json.dumps({"status": "BLOCKED", "reason": f"Missing runtime dependency: {exc}"}, indent=2))
        return 2

    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else ("mps" if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available() else "cpu")

    t_load0 = time.perf_counter()
    if args.mode == "multilingual":
        model = ChatterboxMultilingualTTS.from_pretrained(device=device)
        load_s = round(time.perf_counter() - t_load0, 3)
        t_gen0 = time.perf_counter()
        wav = model.generate(args.text, language_id=args.language_id)
        gen_s = round(time.perf_counter() - t_gen0, 3)
    else:
        model = ChatterboxTTS.from_pretrained(device=device)
        load_s = round(time.perf_counter() - t_load0, 3)
        t_gen0 = time.perf_counter()
        wav = model.generate(args.text)
        gen_s = round(time.perf_counter() - t_gen0, 3)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    torchaudio.save(str(args.output), wav, model.sr)
    qa = audio_qa.analyze_wav(args.output, reference_text=args.text, generation_seconds=gen_s)
    report = {
        "status": "PASS",
        "mode": args.mode,
        "device": device,
        "sample_rate": int(model.sr),
        "load_seconds": load_s,
        "inference_seconds": gen_s,
        "output_wav": str(args.output.resolve()),
        "audio_qa": qa,
        "human_listening_status": "UNVERIFIED",
    }
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
