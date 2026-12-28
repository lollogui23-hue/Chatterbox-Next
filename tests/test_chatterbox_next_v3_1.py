#!/usr/bin/env python3
"""Unit & integration tests for Chatterbox Next v3.1 additions."""

from __future__ import annotations

import datetime as dt
import math
import re
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from modules.creator_lab import pipeline  # noqa: E402
from modules.hardware_lab import diagnostics  # noqa: E402
from modules.model_discovery import discovery  # noqa: E402
from modules.testing import inference_engine  # noqa: E402
from modules.update_intelligence import backup_guard, monitor  # noqa: E402


def _write_sine_wav(path: Path, sr: int = 16000, duration_s: float = 0.5, freq: float = 440.0) -> None:
    n = int(sr * duration_s)
    frames = bytearray()
    for i in range(n):
        s = int(0.4 * 32767 * math.sin(2.0 * math.pi * freq * i / sr))
        frames.extend(struct.pack("<h", s))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))


class TestModelDiscoveryV31(unittest.TestCase):
    def test_catalog_has_v31_provenance_and_categories(self) -> None:
        cat = discovery.load_catalog()
        self.assertGreaterEqual(tuple(int(x) for x in cat["catalog_version"].split(".")), (3, 1, 0))
        for m in cat["models"]:
            self.assertIn("developer", m)
            self.assertIn("confidence_level", m)
            self.assertIn("category", m)
            self.assertIn("provenance", m)
            self.assertTrue(len(m["provenance"]) >= 1)

    def test_compare_models_and_missing(self) -> None:
        res = discovery.compare_models("chatterbox-original-0.1.2", "chatterbox-multilingual-pt-br")
        self.assertEqual(res["status"], "PASS")
        self.assertGreater(res["differences_count"], 0)
        self.assertIn("languages", res["differing_fields"])

        bad = discovery.compare_models("chatterbox-original-0.1.2", "does-not-exist")
        self.assertEqual(bad["status"], "FAIL")

    def test_detect_unmaintained(self) -> None:
        rep = discovery.detect_unmaintained(reference_date=dt.date(2026, 12, 27), stale_days=180)
        self.assertGreaterEqual(rep["flagged_count"], 1)
        flagged_ids = {m["id"] for m in rep["flagged_models"]}
        self.assertIn("chatterbox-original-0.1.2", flagged_ids)


class TestUpdateMonitorV31(unittest.TestCase):
    def test_api_diff_and_compatibility_report(self) -> None:
        api_diff = monitor.detect_api_changes(
            {"ChatterboxTTS.generate": "(text, audio_prompt_path)", "OldHelper": "()"},
            {"ChatterboxTTS.generate": "(text, audio_prompt_path, language_id)", "NewHelper": "()"},
        )
        self.assertTrue(api_diff["has_breaking_api_changes"])
        self.assertIn("OldHelper", api_diff["removed"])
        self.assertIn("ChatterboxTTS.generate", api_diff["modified"])

        rep = monitor.generate_compatibility_report(
            current_version="0.1.2",
            target_version="0.1.7",
            old_deps={"torch": "2.6.0", "oldlib": "1.0"},
            new_deps={"torch": "2.7.0"},
            old_apis={"Fn": "(a)"},
            new_apis={"Fn": "(a, b)"},
            online=False,
        )
        self.assertEqual(rep["risk_level"], "HIGH")
        self.assertTrue(rep["approval_required_before_applying"])
        self.assertIn("dependency_removals", rep["approval_reasons"])
        self.assertIn("api_signature_changes", rep["approval_reasons"])
        self.assertEqual(rep["live_probe"]["status"], "BLOCKED")

    def test_backup_list_and_rollback_dry_run_and_execute(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "proj"
            src.mkdir()
            (src / "a.txt").write_text("v1", encoding="utf-8")
            backup_dir = tmp_path / "backups"
            manifest = backup_guard.create_verified_backup(src, backup_dir, label="unit")
            listed = backup_guard.list_backups(backup_dir)
            self.assertEqual(len(listed), 1)
            self.assertTrue(listed[0]["sha256_valid"])

            # Mutate source and verify dry-run does not overwrite
            (src / "a.txt").write_text("v2", encoding="utf-8")
            dry = backup_guard.rollback_from_backup(Path(manifest["manifest_path"]), src, dry_run=True)
            self.assertEqual(dry["status"], "PASS")
            self.assertTrue(dry["dry_run"])
            self.assertEqual((src / "a.txt").read_text(encoding="utf-8"), "v2")

            # Execute real rollback
            real = backup_guard.rollback_from_backup(Path(manifest["manifest_path"]), src, dry_run=False)
            self.assertEqual(real["status"], "PASS")
            self.assertFalse(real["dry_run"])
            self.assertEqual((src / "a.txt").read_text(encoding="utf-8"), "v1")


class TestHardwareLabCrossPlatformV31(unittest.TestCase):
    def test_ram_dispatch_unsupported_os_and_macos_mock(self) -> None:
        unk = diagnostics._read_ram_gb("FreeBSD")
        self.assertIsNone(unk["total_gb"])
        self.assertEqual(unk["measurement_type"], "unverified")

        fake_sysctl = mock.Mock(returncode=0, stdout="17179869184\n")  # 16 GiB
        fake_vmstat = mock.Mock(
            returncode=0,
            stdout="Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages free: 10000.\nPages inactive: 20000.\n",
        )
        with mock.patch("subprocess.run", side_effect=[fake_sysctl, fake_vmstat]):
            mac_ram = diagnostics._read_ram_gb("Darwin")
            self.assertEqual(mac_ram["total_gb"], 16.0)
            self.assertIsNotNone(mac_ram["available_gb"])
            self.assertEqual(mac_ram["method"], "sysctl+vm_stat")

    def test_compatibility_estimate_is_labeled_estimated(self) -> None:
        snap = diagnostics.collect_snapshot(SKILL_ROOT)
        est = diagnostics.estimate_model_compatibility(snap, params_hint="~500M")
        self.assertEqual(est["measurement_type"], "estimated")
        self.assertIn("estimated_tier", est)


class TestInferenceEngineV31(unittest.TestCase):
    def test_tts_blocked_without_runtime_and_pass_with_loader(self) -> None:
        blocked = inference_engine.test_tts_inference(model_id="chatterbox-original-0.1.2")
        self.assertEqual(blocked["status"], "BLOCKED")

        with tempfile.TemporaryDirectory() as tmp:
            out_wav = Path(tmp) / "out.wav"

            def _mock_loader(model_id: str, text: str, dest: Path) -> dict:
                _write_sine_wav(dest, sr=16000, duration_s=0.4)
                return {"mock": True, "model_id": model_id}

            passed = inference_engine.test_tts_inference(
                model_id="chatterbox-original-0.1.2",
                text="Ola mundo",
                output_wav=out_wav,
                backend_loader=_mock_loader,
            )
            self.assertEqual(passed["status"], "PASS")
            self.assertIn("audio_qa", passed)

    def test_vc_blocks_without_consent_or_support(self) -> None:
        no_vc = inference_engine.test_voice_conversion(model_id="chatterbox-original-0.1.2", authorized_consent=True)
        self.assertEqual(no_vc["status"], "BLOCKED")

        no_consent = inference_engine.test_voice_conversion(model_id="chatterbox-vc-0.1.2", authorized_consent=False)
        self.assertEqual(no_consent["status"], "BLOCKED")

    def test_watermark_never_assumed_for_unknown_or_verify_models(self) -> None:
        unk = inference_engine.test_watermark_support("nonexistent-model")
        self.assertEqual(unk["status"], "UNVERIFIED")

        verify_card = inference_engine.test_watermark_support("dramabox-ltx23")
        self.assertEqual(verify_card["status"], "UNVERIFIED")


class TestIntegrationAndClaudeSkillSpec(unittest.TestCase):
    def test_pipeline_runs_end_to_end_offline(self) -> None:
        rep = pipeline.run_workflow(
            model_id="chatterbox-multilingual-pt-br",
            language="pt-BR",
            text="Dr. João testou o fluxo integrado.",
            online=False,
        )
        self.assertEqual(rep["workflow_version"], "3.1.0")
        self.assertEqual(rep["studio_status"], "architecture_blueprint_only")
        self.assertIn("1_model_discovery", rep["stages"])
        self.assertIn("6_audio_quality_lab", rep["stages"])
        self.assertEqual(rep["stages"]["5_inference_engine"]["status"], "BLOCKED")

    def test_skill_md_frontmatter_and_relative_links(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"), "SKILL.md must begin with YAML frontmatter")
        m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
        self.assertIsNotNone(m, "Invalid YAML frontmatter block")
        fm = m.group(1)
        self.assertIn("name: chatterbox-next", fm)
        self.assertIn("description:", fm)
        # Check referenced local .md files exist
        for ref in re.findall(r"`((?:references/|[A-Z_]+\.md)[^`]*)`", text):
            target = ref.strip()
            if target.endswith(".md"):
                self.assertTrue((SKILL_ROOT / target).is_file(), f"Broken SKILL.md reference: {target}")


if __name__ == "__main__":
    unittest.main()
