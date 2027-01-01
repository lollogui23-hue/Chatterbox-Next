#!/usr/bin/env python3
"""Reproducible real TTS inference validator (Chatterbox Next v3.2.1).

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
import platform
import shutil
import sys
import tempfile
import time
from importlib import metadata
from pathlib import Path
from typing import Any, Dict

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from modules.audio_quality import analyzer as audio_qa  # noqa: E402
from modules.multilingual_lab import ptbr_text  # noqa: E402


def _version(name: str):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def _load_ptbr(model_cls, torch, device: str, s3gen_v3: bool = True):
    """Official pt-BR pack: its T3 and S3Gen v3 over the base voice encoder and tokenizer."""
    from huggingface_hub import hf_hub_download

    base = {n: hf_hub_download("ResembleAI/chatterbox", n)
            for n in ("ve.pt", "s3gen.pt", "conds.pt", "grapheme_mtl_merged_expanded_v1.json")}
    pack = "ResembleAI/Chatterbox-Multilingual-pt-br"
    with tempfile.TemporaryDirectory() as tmp:
        for name, src in base.items():
            shutil.copy(src, Path(tmp) / name)
        shutil.copy(hf_hub_download(pack, "t3_pt_br.safetensors"), Path(tmp) / "t3_pt_br.safetensors")
        model = model_cls.from_local(tmp, device, t3_model="t3_pt_br.safetensors")
    if not s3gen_v3:  # diagnosis only: pack T3 over the generic S3Gen
        return model, {"model_pack": pack, "s3gen": "generic"}
    state = torch.load(hf_hub_download(pack, "s3gen_v3.pt"), map_location="cpu", weights_only=True)
    # The official pt-BR Space loads S3Gen v3 non-strictly; report what did not match.
    result = model.s3gen.load_state_dict(state, strict=False)
    model.s3gen.to(device).eval()
    return model, {"model_pack": pack, "s3gen_missing_keys": len(result.missing_keys),
                   "s3gen_unexpected_keys": len(result.unexpected_keys)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate real Chatterbox TTS inference.")
    parser.add_argument("--mode", choices=("original", "multilingual", "turbo", "ptbr"), default="original")
    parser.add_argument("--language-id", default="pt", help="Language ID for multilingual mode (e.g., pt, en, es).")
    parser.add_argument("--text", default="Olá, este é um teste real de síntese de voz.")
    parser.add_argument("--device", default="auto", choices=("auto", "cuda", "mps", "cpu"))
    parser.add_argument("--output", type=Path, default=Path("tts_validation_out.wav"))
    parser.add_argument("--allow-download", action="store_true", help="Explicitly permit downloading model weights (~2 GB).")
    parser.add_argument("--corpus", action="store_true", help="Synthesize every pt-BR corpus case (ptbr mode).")
    parser.add_argument("--no-normalize", action="store_true", help="ptbr mode: send numbers to the model as written.")
    parser.add_argument("--seed", type=int, default=0)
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

    stages: Dict[str, Any] = {"import": {"status": "BLOCKED"}, "inference": {"status": "BLOCKED"},
                              "quality": {"human_listening_status": "UNVERIFIED"}}

    def finish(status: str, code: int, **extra: Any) -> int:
        report = {"status": status, "mode": args.mode, "stages": stages,
                  "human_listening_status": "UNVERIFIED",
                  "environment": {"system": platform.system(), "machine": platform.machine(),
                                  "python": platform.python_version()}, **extra}
        text = json.dumps(report, indent=2, ensure_ascii=False)
        if args.out_json:
            args.out_json.parent.mkdir(parents=True, exist_ok=True)
            args.out_json.write_text(text + "\n", encoding="utf-8")
        print(text)
        return code

    # Import only what the mode needs: 0.1.2 has no multilingual module.
    try:
        import torch  # type: ignore
        import torchaudio  # type: ignore

        if args.mode in ("multilingual", "ptbr"):
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS as Model  # type: ignore
        elif args.mode == "turbo":
            from chatterbox.tts_turbo import ChatterboxTurboTTS as Model  # type: ignore
        else:
            from chatterbox.tts import ChatterboxTTS as Model  # type: ignore
    except ImportError as exc:
        stages["import"] = {"status": "BLOCKED", "reason": str(exc)}
        return finish("BLOCKED", 2, reason=f"Missing runtime dependency: {exc}")
    stages["import"] = {"status": "PASS", "torch": torch.__version__, "torchaudio": torchaudio.__version__,
                        "packages": {n: _version(n) for n in ("chatterbox-tts", "numpy", "librosa", "numba", "transformers")}}

    from modules.hardware_lab.diagnostics import resolve_device

    device, fallback = resolve_device(args.device)
    if fallback:
        print(f"WARNING: {fallback}", file=sys.stderr)
        stages["import"]["device_fallback"] = fallback

    if args.corpus and args.mode == "ptbr":
        from validate_ptbr_real import NORMALIZATION_CASES, PTBR_CORPUS

        cases = [(c["id"], c["text"], args.output.with_name(f"{args.output.stem}_{c['id']}.wav")) for c in PTBR_CORPUS + NORMALIZATION_CASES]
    else:
        cases = [("single", args.text, args.output)]

    outputs = []
    try:
        t0 = time.perf_counter()
        extra: Dict[str, Any] = {}
        if args.mode == "ptbr":
            model, extra = _load_ptbr(Model, torch, device)
        else:
            model = Model.from_pretrained(device=device)
        load_s = round(time.perf_counter() - t0, 3)
        kwargs = {}
        if args.mode in ("multilingual", "ptbr"):
            kwargs["language_id"] = "pt" if args.mode == "ptbr" else args.language_id
        for case_id, text, path in cases:
            torch.manual_seed(args.seed)
            spoken = ptbr_text.normalize(text, enabled=args.mode == "ptbr" and not args.no_normalize)
            t0 = time.perf_counter()
            wav = model.generate(spoken, **kwargs)
            gen_s = round(time.perf_counter() - t0, 3)
            path.parent.mkdir(parents=True, exist_ok=True)
            torchaudio.save(str(path), wav, model.sr, encoding="PCM_S", bits_per_sample=16)
            qa = audio_qa.analyze_wav(path, reference_text=text, generation_seconds=gen_s)
            if qa["peak_dbfs"] < -40:
                raise RuntimeError(f"{case_id}: output is silent (peak {qa['peak_dbfs']} dBFS)")
            outputs.append({"id": case_id, "text": text, "spoken_text": spoken, "seed": args.seed, "wav": path.name, "inference_seconds": gen_s, "audio_qa": qa})
    except Exception as exc:
        stages["inference"] = {"status": "FAIL", "reason": repr(exc), "completed": outputs}
        return finish("FAIL", 1, device=device)
    stages["inference"] = {"status": "PASS", "device": device, "load_seconds": load_s,
                           "sample_rate": int(model.sr), "outputs": outputs, **extra}
    return finish("PASS", 0, device=device)


if __name__ == "__main__":
    raise SystemExit(main())
