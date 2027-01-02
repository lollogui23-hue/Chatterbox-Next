#!/usr/bin/env python3
"""Real Inference Testing Engine for Chatterbox Next v3.1.

Prerequisites:
    - Python 3.9+ standard library only for the harness itself.
    - Actual TTS/VC/Watermark execution requires installed runtime packages
      (``chatterbox-tts``, ``torch``, ``resemble-perth``) and local weights.

Safety rules:
    - Never downloads large model weights automatically (``allow_download=False``
      is enforced by default).
    - Never treats package installation alone as proof of working inference.
    - Never assumes every model supports Voice Conversion or PerTh watermarking.
    - Every test strictly returns ``PASS``, ``FAIL``, ``BLOCKED``, or ``UNVERIFIED``.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from modules.audio_quality import analyzer as audio_qa  # noqa: E402
from modules.hardware_lab import diagnostics  # noqa: E402
from modules.model_discovery import discovery  # noqa: E402

VALID_STATUSES = {"PASS", "FAIL", "BLOCKED", "UNVERIFIED"}


def _result(
    test_name: str,
    status: str,
    evidence: str,
    **extra: Any,
) -> Dict[str, Any]:
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {status}")
    payload: Dict[str, Any] = {
        "test": test_name,
        "status": status,
        "evidence": evidence,
    }
    payload.update(extra)
    return payload


def _verify_wav_output(wav_path: Path, text: Optional[str], gen_seconds: Optional[float]) -> Dict[str, Any]:
    if not wav_path.is_file():
        return {"ok": False, "error": f"Output WAV does not exist: {wav_path}"}
    if wav_path.stat().st_size < 44:
        return {"ok": False, "error": f"Output WAV is too small ({wav_path.stat().st_size} bytes)."}
    try:
        qa = audio_qa.analyze_wav(wav_path, reference_text=text, generation_seconds=gen_seconds)
    except Exception as exc:
        return {"ok": False, "error": f"Invalid WAV file: {exc}"}
    if qa.get("duration_seconds", 0.0) <= 0.0:
        return {"ok": False, "error": "WAV duration is 0.0 seconds.", "audio_qa": qa}
    return {"ok": True, "audio_qa": qa}


def generate_with_reference_voice(model: Any, text: str, reference_wav: Path,
                                  authorized_consent: bool = False, **kwargs: Any) -> Any:
    """Generate with an authorized reference voice, then restore the model's previous voice, even on error.

    Upstream ``generate(audio_prompt_path=...)`` otherwise keeps the cloned voice for every later call.
    Not thread-safe: do not share one model between concurrent requests.
    """
    if authorized_consent is not True:
        raise PermissionError("voice cloning needs explicit consent from the owner of the reference voice")
    # Shallow copy: upstream also reassigns ``conds.t3`` in place when exaggeration changes.
    voice = copy.copy(model.conds)
    try:
        return model.generate(text, audio_prompt_path=str(reference_wav), **kwargs)
    finally:
        model.conds = voice


def test_tts_inference(
    model_id: str = "chatterbox-original-0.1.2",
    text: str = "Teste de sintese de voz no Chatterbox Next.",
    output_wav: Optional[Path] = None,
    allow_download: bool = False,
    weights_path: Optional[Path] = None,
    backend_loader: Optional[Callable[[str, str, Path], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Test real TTS model loading, generation, output file, duration, format, and timing."""
    hw = diagnostics.collect_snapshot(SKILL_ROOT)
    pkgs = hw["packages"]
    model_entry = discovery.get_model_by_id(model_id)

    if model_entry is not None and "tts" not in (model_entry.get("tasks") or []):
        return _result(
            "tts_inference",
            "FAIL",
            f"Model '{model_id}' does not declare TTS support (tasks={model_entry.get('tasks')}).",
            model_id=model_id,
        )

    if backend_loader is None:
        missing: List[str] = []
        if not pkgs.get("chatterbox-tts"):
            missing.append("chatterbox-tts")
        if not hw["accelerator"]["torch_installed"]:
            missing.append("torch")
        if weights_path is None and not allow_download:
            missing.append("local_weights_path (auto-download disabled)")
        if missing:
            return _result(
                "tts_inference",
                "BLOCKED",
                f"Cannot execute real TTS inference. Missing prerequisites: {', '.join(missing)}.",
                model_id=model_id,
                missing_prerequisites=missing,
                allow_download=allow_download,
            )
        return _result(
            "tts_inference",
            "UNVERIFIED",
            "Runtime packages detected, but no explicit inference runner/loader was supplied in this CLI invocation.",
            model_id=model_id,
        )

    if output_wav is None:
        return _result(
            "tts_inference",
            "BLOCKED",
            "output_wav path is required when invoking a backend_loader.",
            model_id=model_id,
        )

    output_wav = Path(output_wav)
    output_wav.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    try:
        meta = backend_loader(model_id, text, output_wav)
        elapsed = round(time.perf_counter() - t0, 4)
    except Exception as exc:
        elapsed = round(time.perf_counter() - t0, 4)
        return _result(
            "tts_inference",
            "FAIL",
            f"TTS inference raised exception: {exc}",
            model_id=model_id,
            inference_seconds=elapsed,
        )

    check = _verify_wav_output(output_wav, text=text, gen_seconds=elapsed)
    if not check["ok"]:
        return _result(
            "tts_inference",
            "FAIL",
            check["error"],
            model_id=model_id,
            inference_seconds=elapsed,
            backend_meta=meta,
        )

    qa = check["audio_qa"]
    return _result(
        "tts_inference",
        "PASS",
        f"Generated valid WAV ({qa['duration_seconds']}s, {qa['sample_rate']}Hz, RTF={qa.get('rtf')}) in {elapsed}s.",
        model_id=model_id,
        inference_seconds=elapsed,
        audio_qa=qa,
        backend_meta=meta,
        subjective_note="Technical execution PASS does not verify pronunciation, naturalness, or emotion.",
    )


def test_voice_conversion(
    model_id: str = "chatterbox-vc-0.1.2",
    source_wav: Optional[Path] = None,
    target_wav: Optional[Path] = None,
    output_wav: Optional[Path] = None,
    authorized_consent: bool = False,
    backend_loader: Optional[Callable[[str, Path, Path, Path], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Verify real VC support and execute only when authorized and requirements exist."""
    model_entry = discovery.get_model_by_id(model_id)
    if model_entry is None:
        return _result(
            "voice_conversion",
            "UNVERIFIED",
            f"Model '{model_id}' not found in catalog; cannot confirm Voice Conversion support.",
            model_id=model_id,
        )
    if "vc" not in (model_entry.get("tasks") or []):
        return _result(
            "voice_conversion",
            "BLOCKED",
            f"Model '{model_id}' does not declare VC support (tasks={model_entry.get('tasks')}).",
            model_id=model_id,
        )
    if not authorized_consent:
        return _result(
            "voice_conversion",
            "BLOCKED",
            "Voice Conversion requires explicit recorded consent (authorized_consent=True).",
            model_id=model_id,
        )

    if backend_loader is None:
        hw = diagnostics.collect_snapshot(SKILL_ROOT)
        missing: List[str] = []
        if not hw["packages"].get("chatterbox-tts"):
            missing.append("chatterbox-tts")
        if not hw["accelerator"]["torch_installed"]:
            missing.append("torch")
        if source_wav is None or not Path(source_wav).is_file():
            missing.append("source_wav")
        if target_wav is None or not Path(target_wav).is_file():
            missing.append("target_wav")
        return _result(
            "voice_conversion",
            "BLOCKED" if missing else "UNVERIFIED",
            (
                f"Cannot execute Voice Conversion. Missing: {', '.join(missing)}."
                if missing
                else "Inputs and runtime present, but no VC backend_loader was invoked."
            ),
            model_id=model_id,
            missing_prerequisites=missing,
        )

    if not source_wav or not target_wav or not output_wav:
        return _result(
            "voice_conversion",
            "BLOCKED",
            "source_wav, target_wav, and output_wav are required for VC testing.",
            model_id=model_id,
        )

    t0 = time.perf_counter()
    try:
        meta = backend_loader(model_id, Path(source_wav), Path(target_wav), Path(output_wav))
        elapsed = round(time.perf_counter() - t0, 4)
    except Exception as exc:
        elapsed = round(time.perf_counter() - t0, 4)
        return _result("voice_conversion", "FAIL", f"VC failed: {exc}", model_id=model_id, inference_seconds=elapsed)

    check = _verify_wav_output(Path(output_wav), text=None, gen_seconds=elapsed)
    if not check["ok"]:
        return _result("voice_conversion", "FAIL", check["error"], model_id=model_id, inference_seconds=elapsed)

    return _result(
        "voice_conversion",
        "PASS",
        f"VC produced valid WAV ({check['audio_qa']['duration_seconds']}s) in {elapsed}s.",
        model_id=model_id,
        inference_seconds=elapsed,
        audio_qa=check["audio_qa"],
        backend_meta=meta,
    )


def test_watermark_support(
    model_id: str = "chatterbox-original-0.1.2",
    audio_wav: Optional[Path] = None,
    watermark_checker: Optional[Callable[[Path], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Never assume every model has watermarking — verify catalog metadata and runtime."""
    model_entry = discovery.get_model_by_id(model_id)
    if model_entry is None:
        return _result(
            "watermark_support",
            "UNVERIFIED",
            f"Model '{model_id}' not found in catalog; watermark support cannot be assumed.",
            model_id=model_id,
        )

    wm_meta = str(model_entry.get("watermark") or "").lower()
    if "verify" in wm_meta or not wm_meta:
        return _result(
            "watermark_support",
            "UNVERIFIED",
            f"Catalog marks watermark as '{model_entry.get('watermark')}' for '{model_id}'; requires direct model-card/runtime check.",
            model_id=model_id,
        )

    hw = diagnostics.collect_snapshot(SKILL_ROOT)
    has_perth = bool(hw["packages"].get("resemble-perth") or hw["packages"].get("perth"))
    if watermark_checker is None:
        if not has_perth:
            return _result(
                "watermark_support",
                "BLOCKED",
                f"Model declares '{model_entry.get('watermark')}', but resemble-perth/perth is not installed in this environment.",
                model_id=model_id,
            )
        return _result(
            "watermark_support",
            "UNVERIFIED",
            f"PerTh package installed, but no audio verification check executed for '{model_id}'.",
            model_id=model_id,
        )

    if audio_wav is None or not Path(audio_wav).is_file():
        return _result("watermark_support", "BLOCKED", "audio_wav file is required for watermark verification.", model_id=model_id)

    try:
        wm_res = watermark_checker(Path(audio_wav))
        detected = bool(wm_res.get("detected"))
        return _result(
            "watermark_support",
            "PASS" if detected else "FAIL",
            f"Watermark checker returned detected={detected} for '{model_id}'.",
            model_id=model_id,
            watermark_result=wm_res,
        )
    except Exception as exc:
        return _result("watermark_support", "FAIL", f"Watermark check raised exception: {exc}", model_id=model_id)


def run_inference_test_plan(
    tts_model_id: str = "chatterbox-original-0.1.2",
    vc_model_id: str = "chatterbox-vc-0.1.2",
    text: str = "Teste de sintese de voz no Chatterbox Next.",
    output_wav: Optional[Path] = None,
    source_wav: Optional[Path] = None,
    target_wav: Optional[Path] = None,
    authorized_consent: bool = False,
    allow_download: bool = False,
    tts_loader: Optional[Callable[[str, str, Path], Dict[str, Any]]] = None,
    vc_loader: Optional[Callable[[str, Path, Path, Path], Dict[str, Any]]] = None,
    watermark_checker: Optional[Callable[[Path], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Run TTS, VC, and Watermark checks and return an honest structured report."""
    hw = diagnostics.collect_snapshot(SKILL_ROOT)
    tts_res = test_tts_inference(
        model_id=tts_model_id,
        text=text,
        output_wav=output_wav,
        allow_download=allow_download,
        backend_loader=tts_loader,
    )
    vc_res = test_voice_conversion(
        model_id=vc_model_id,
        source_wav=source_wav,
        target_wav=target_wav,
        output_wav=output_wav,
        authorized_consent=authorized_consent,
        backend_loader=vc_loader,
    )
    wm_res = test_watermark_support(
        model_id=tts_model_id,
        audio_wav=output_wav if tts_res["status"] == "PASS" else None,
        watermark_checker=watermark_checker,
    )
    tests = [tts_res, vc_res, wm_res]
    counts = {s: sum(1 for t in tests if t["status"] == s) for s in ("PASS", "FAIL", "BLOCKED", "UNVERIFIED")}
    return {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "engine_version": "3.1.0",
        "environment": {
            "os": hw["os"]["system"],
            "python": hw["python"]["version"],
            "profile": hw["execution_guidance"]["profile"],
            "chatterbox_tts": hw["packages"].get("chatterbox-tts"),
            "torch": hw["accelerator"].get("torch_version"),
            "perth": bool(hw["packages"].get("resemble-perth") or hw["packages"].get("perth")),
        },
        "summary_counts": counts,
        "tests": tests,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Chatterbox Next v3.1 Real Inference Testing Engine.")
    parser.add_argument("--tts-model", default="chatterbox-original-0.1.2")
    parser.add_argument("--vc-model", default="chatterbox-vc-0.1.2")
    parser.add_argument("--text", default="Teste de sintese de voz no Chatterbox Next.")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    report = run_inference_test_plan(tts_model_id=args.tts_model, vc_model_id=args.vc_model, text=args.text)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["summary_counts"]["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
