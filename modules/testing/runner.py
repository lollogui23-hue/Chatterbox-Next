#!/usr/bin/env python3
"""Testing & Validation Engine (v3.1) reporting strict PASS / FAIL / BLOCKED / UNVERIFIED."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SKILL_ROOT))

from modules.hardware_lab import diagnostics  # noqa: E402
from modules.model_discovery import discovery  # noqa: E402
from modules.testing import inference_engine  # noqa: E402


def _add_check(checks: List[Dict[str, Any]], check_id: str, category: str, status: str, evidence: str) -> None:
    if status not in {"PASS", "FAIL", "BLOCKED", "UNVERIFIED"}:
        raise ValueError(f"Invalid status: {status}")
    checks.append({"id": check_id, "category": category, "status": status, "evidence": evidence})


def run_validation_suite(skill_root: Path = SKILL_ROOT, repo_path: Optional[Path] = None) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    # 1. Structure & required docs (v3.0 + v3.1)
    required_paths = [
        "SKILL.md",
        "README.md",
        "CHANGELOG.md",
        "COMPATIBILITY.md",
        "MODEL_CATALOG.md",
        "HARDWARE_GUIDE.md",
        "TEST_REPORT.md",
        "MIGRATION_GUIDE.md",
        "references/architecture.md",
        "references/models.md",
        "references/compatibility.md",
        "references/hardware.md",
        "references/security.md",
        "references/baseline-0.1.2.md",
        "references/model-integration-checklist.md",
        "references/multilingual-lab.md",
        "references/creator-lab.md",
        "references/claude-skills-env.md",
        "modules/testing/inference_engine.py",
        "modules/creator_lab/pipeline.py",
        "PTBR_VALIDATION_REPORT.md",
        "CROSS_PLATFORM_TEST_REPORT.md",
        "UPSTREAM_INTEGRATION_REPORT.md",
        "INFERENCE_REPORT.md",
        "VOICE_CONVERSION_REPORT.md",
        "WATERMARK_REPORT.md",
        "scripts/validate_tts_real.py",
        "scripts/validate_ptbr_real.py",
        "scripts/validate_watermark_perth.py",
    ]
    missing = [p for p in required_paths if not (skill_root / p).exists()]
    _add_check(
        checks,
        "skill_structure_and_docs",
        "structure",
        "PASS" if not missing else "FAIL",
        "All required v3.2 files present." if not missing else f"Missing: {missing}",
    )

    # 2. Hardware & dependencies probe (cross-platform)
    hw = diagnostics.collect_snapshot(skill_root)
    pkgs = hw["packages"]
    _add_check(
        checks,
        "environment_hardware_probe",
        "installation_and_env",
        "PASS",
        f"OS={hw['os']['system']} Python={hw['python']['version']} profile={hw['execution_guidance']['profile']} ram_method={hw['ram'].get('method')}",
    )
    has_chatterbox = bool(pkgs.get("chatterbox-tts"))
    has_torch = bool(hw["accelerator"]["torch_installed"])
    has_perth = bool(pkgs.get("resemble-perth") or pkgs.get("perth"))
    _add_check(
        checks,
        "dependencies_chatterbox_runtime",
        "dependencies",
        "PASS" if (has_chatterbox and has_torch) else "BLOCKED",
        f"chatterbox-tts={pkgs.get('chatterbox-tts')}, torch={hw['accelerator']['torch_version']}, perth={has_perth}",
    )

    # 3. Real Inference Testing Engine checks (honest PASS/FAIL/BLOCKED/UNVERIFIED)
    inf_report = inference_engine.run_inference_test_plan()
    for t in inf_report["tests"]:
        _add_check(
            checks,
            f"inference_engine_{t['test']}",
            "real_inference",
            t["status"],
            t["evidence"],
        )

    _add_check(
        checks,
        "live_upstream_api_poll",
        "update_intelligence",
        "BLOCKED",
        "Live Python urllib check not executed in offline validation suite; pass --online to discovery/monitor on demand.",
    )

    # 4. Run actual unit tests (v3.0 + v3.1)
    loader = unittest.TestLoader()
    suite = loader.discover(str(skill_root / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    ut_status = "PASS" if result.wasSuccessful() and result.testsRun > 0 else "FAIL"
    _add_check(
        checks,
        "automated_unit_tests",
        "multilingual_creator_audio_regressions",
        ut_status,
        f"Ran {result.testsRun} tests; failures={len(result.failures)}, errors={len(result.errors)}.",
    )

    # 5. Optional target repo scan
    if repo_path is not None:
        if repo_path.is_dir():
            _add_check(checks, "target_repo_present", "compatibility", "PASS", f"Target repo directory found: {repo_path}")
        else:
            _add_check(checks, "target_repo_present", "compatibility", "BLOCKED", f"Target repo not found: {repo_path}")
    else:
        _add_check(checks, "target_repo_integration", "compatibility", "BLOCKED", "No Chatterbox source repo attached to this workspace.")

    # 6. Native human listening check
    _add_check(
        checks,
        "native_human_listening_ptbr_en_es",
        "audio_quality",
        "UNVERIFIED",
        "Requires real synthesized audio reviewed by native speakers.",
    )

    # 7. Catalog sanity
    cat = discovery.load_catalog()
    _add_check(
        checks,
        "model_catalog_loaded",
        "model_discovery",
        "PASS" if len(cat.get("models", [])) >= 10 else "FAIL",
        f"Loaded {len(cat.get('models', []))} catalog entries (catalog v{cat.get('catalog_version')}, snapshot {cat.get('snapshot_date')}).",
    )

    counts = {s: sum(1 for c in checks if c["status"] == s) for s in ("PASS", "FAIL", "BLOCKED", "UNVERIFIED")}
    return {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "skill_version": "3.2.3",
        "summary_counts": counts,
        "unit_tests_run": result.testsRun,
        "checks": checks,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run Chatterbox Next v3.2 validation suite.")
    parser.add_argument("--repo", type=Path, default=None, help="Optional local Chatterbox repository path.")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    report = run_validation_suite(repo_path=args.repo)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["summary_counts"]["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
