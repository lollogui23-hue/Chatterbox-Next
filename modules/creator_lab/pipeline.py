#!/usr/bin/env python3
"""Cross-module workflow orchestrator for Chatterbox Next v3.1.

Connects:
    1. Live Model Discovery (candidate verification & comparison)
    2. Live Update Monitor (version & compatibility risk check)
    3. Cross-Platform Hardware Lab (environment readiness & estimate)
    4. Multilingual Lab 2.0 (language support check + normalization/chunking)
    5. Creator Lab Manifest (optional project/consent check)
    6. Real Inference Testing Engine (executes only when runtime & consent exist)
    7. Audio Quality Lab (analyzes real WAV output when produced)

Prerequisites:
    - Python 3.9+ standard library only.
    - Never downloads model weights or runs destructive changes automatically.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from modules.audio_quality import analyzer as audio_qa  # noqa: E402
from modules.hardware_lab import diagnostics  # noqa: E402
from modules.model_discovery import discovery  # noqa: E402
from modules.multilingual_lab import language_check, normalizer  # noqa: E402
from modules.testing import inference_engine  # noqa: E402
from modules.update_intelligence import monitor  # noqa: E402


def run_workflow(
    model_id: str,
    language: str,
    text: str,
    current_version: str = "0.1.2",
    target_version: str = "0.1.7",
    online: bool = False,
    lexicon_path: Optional[Path] = None,
    output_wav: Optional[Path] = None,
    tts_loader: Optional[Callable[[str, str, Path], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Execute the integrated v3.1 pipeline safely and return a unified JSON report."""
    # 1. Model Discovery
    cat = discovery.load_catalog()
    model_entry = discovery.get_model_by_id(model_id, cat)
    discovery_check = discovery.assess_name_only_risk(model_id, cat)

    # 2. Update Monitor
    update_report = monitor.generate_compatibility_report(
        current_version=current_version,
        target_version=target_version,
        online=online,
    )

    # 3. Hardware Lab
    hw_snapshot = diagnostics.collect_snapshot(SKILL_ROOT)
    params_hint = str(model_entry.get("params") if model_entry else "~500M")
    compat_est = diagnostics.estimate_model_compatibility(hw_snapshot, params_hint=params_hint)

    # 4. Multilingual Lab 2.0
    lang_res = language_check.check_language_support(model_id, language, cat)
    text_prep = normalizer.analyze_and_chunk(text, language=language, lexicon_path=lexicon_path)

    # 5. Real Inference Testing Engine
    inference_res = inference_engine.test_tts_inference(
        model_id=model_id,
        text=text_prep["normalized"],
        output_wav=output_wav,
        allow_download=False,
        backend_loader=tts_loader,
    )

    # 6. Audio Quality Lab (only when real WAV produced)
    audio_report: Optional[Dict[str, Any]] = None
    if inference_res.get("status") == "PASS" and output_wav and Path(output_wav).is_file():
        audio_report = audio_qa.analyze_wav(
            Path(output_wav),
            reference_text=text_prep["normalized"],
            generation_seconds=inference_res.get("inference_seconds"),
        )

    return {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "workflow_version": "3.1.0",
        "inputs": {
            "model_id": model_id,
            "language": language,
            "current_version": current_version,
            "target_version": target_version,
            "online": online,
        },
        "stages": {
            "1_model_discovery": discovery_check,
            "2_update_monitor": {
                "risk_level": update_report["risk_level"],
                "upgrade_available": update_report["upgrade_available"],
                "approval_required": update_report["approval_required_before_applying"],
                "approval_reasons": update_report["approval_reasons"],
            },
            "3_hardware_lab": {
                "os": hw_snapshot["os"]["system"],
                "profile": hw_snapshot["execution_guidance"]["profile"],
                "compatibility_estimate": compat_est,
            },
            "4_multilingual_lab": {
                "language_support": lang_res,
                "chunk_count": text_prep["chunk_count"],
                "warnings": text_prep["warnings"],
                "chunks": text_prep["chunks"],
            },
            "5_inference_engine": inference_res,
            "6_audio_quality_lab": audio_report
            or {"status": "BLOCKED", "reason": "No WAV output generated in this run."},
        },
        "studio_status": "architecture_blueprint_only",
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Chatterbox Next v3.1 integrated cross-module pipeline.")
    parser.add_argument("--model", default="chatterbox-multilingual-pt-br")
    parser.add_argument("--language", default="pt-BR")
    parser.add_argument("--text", required=True)
    parser.add_argument("--current", default="0.1.2")
    parser.add_argument("--target", default="0.1.7")
    parser.add_argument("--lexicon", type=Path, default=None)
    parser.add_argument("--online", action="store_true")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    report = run_workflow(
        model_id=args.model,
        language=args.language,
        text=args.text,
        current_version=args.current,
        target_version=args.target,
        online=args.online,
        lexicon_path=args.lexicon,
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
