#!/usr/bin/env python3
"""Unit & structural tests for Chatterbox Next v3.2 additions."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from modules.model_discovery import discovery  # noqa: E402


def _load_script_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, SKILL_ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class TestChatterboxNextV32(unittest.TestCase):
    def test_catalog_v32_ptbr_verified_checkpoint_metadata(self) -> None:
        cat = discovery.load_catalog()
        self.assertEqual(cat["catalog_version"], "3.2.0")
        ptbr = discovery.get_model_by_id("chatterbox-multilingual-pt-br", cat)
        self.assertIsNotNone(ptbr)
        meta = ptbr["verified_checkpoint_metadata"]
        self.assertEqual(meta["source_step"], 137400)
        self.assertEqual(meta["tensor_count"], 292)
        self.assertEqual(meta["size_bytes"], 2143990296)
        self.assertEqual(len(meta["sha256"]), 64)

    def test_v32_reports_and_scripts_exist(self) -> None:
        required = [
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
        for rel in required:
            self.assertTrue((SKILL_ROOT / rel).is_file(), f"Missing v3.2 file: {rel}")

    def test_ptbr_validation_corpus_covers_all_required_categories(self) -> None:
        mod = _load_script_module("validate_ptbr_real", "scripts/validate_ptbr_real.py")
        rep = mod.run_preflight()
        self.assertEqual(rep["language"], "pt-BR")
        self.assertEqual(rep["automatic_preflight"], "PASS")
        self.assertEqual(rep["real_audio_status"], "BLOCKED")
        self.assertEqual(rep["human_listening_status"], "UNVERIFIED")
        cats = {c["category"] for c in rep["cases"]}
        for expected in ("short", "long", "punctuation_accents", "numbers", "dates", "questions", "homographs"):
            self.assertIn(expected, cats)

    def test_watermark_validator_detects_setuptools_82_risk(self) -> None:
        mod = _load_script_module("validate_watermark_perth", "scripts/validate_watermark_perth.py")
        with mock.patch.object(mod, "_pkg_version", side_effect=lambda n: "82.0.0" if n == "setuptools" else None):
            res = mod.check_perth_runtime()
            self.assertEqual(res["status"], "BLOCKED")
            self.assertIsNotNone(res["warning"])
            self.assertIn("setuptools=82.0.0", res["warning"])


if __name__ == "__main__":
    unittest.main()
