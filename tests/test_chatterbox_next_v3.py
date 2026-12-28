#!/usr/bin/env python3
"""Automated unit tests for Chatterbox Next v3.0 modules (Python stdlib only)."""

from __future__ import annotations

import copy
import datetime as dt
import json
import math
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT))

from modules.audio_quality import analyzer  # noqa: E402
from modules.creator_lab import manifest as creator_manifest  # noqa: E402
from modules.creator_lab import studio_spec  # noqa: E402
from modules.hardware_lab import diagnostics  # noqa: E402
from modules.model_discovery import checkpoint_diff, discovery  # noqa: E402
from modules.multilingual_lab import language_check, normalizer  # noqa: E402
from modules.update_intelligence import backup_guard, monitor  # noqa: E402


def _write_fake_safetensors(path: Path, tensors: dict) -> None:
    hdr = json.dumps(tensors).encode("utf-8")
    with path.open("wb") as f:
        f.write(struct.pack("<Q", len(hdr)))
        f.write(hdr)


def _write_pcm16_wav(path: Path, samples: list[float], sr: int = 24000) -> None:
    clamped = [max(-32768, min(32767, int(round(s * 32767.0)))) for s in samples]
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *clamped))


class TestModelDiscovery(unittest.TestCase):
    def test_catalog_filter_ptbr_and_vc_and_community(self) -> None:
        cat = discovery.load_catalog()
        ptbr = discovery.filter_models(cat, language="pt-BR", origin="official")
        ids = {m["id"] for m in ptbr}
        self.assertIn("chatterbox-multilingual-pt-br", ids)
        self.assertNotIn("chatterbox-multilingual-pt-pt", ids)
        self.assertNotIn("chatterbox-original-0.1.2", ids)

        vc = discovery.filter_models(cat, task="vc")
        self.assertTrue(any(m["id"] == "chatterbox-vc-0.1.2" for m in vc))

        comm = discovery.filter_models(cat, origin="community")
        self.assertGreaterEqual(len(comm), 2)

    def test_unknown_chatterbox_name_stays_unverified(self) -> None:
        cat = discovery.load_catalog()
        res = discovery.assess_name_only_risk("randomuser/chatterbox-super-pro-99", cat)
        self.assertFalse(res["known_in_catalog"])
        self.assertEqual(res["compatibility_status"], "UNVERIFIED")

    def test_checkpoint_diff_safetensors_and_pickle_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.safetensors"
            b = Path(tmp) / "b.safetensors"
            pt = Path(tmp) / "x.pt"
            _write_fake_safetensors(a, {"t3.emb": {"dtype": "F16", "shape": [2454, 1024], "data_offsets": [0, 8]}})
            _write_fake_safetensors(b, {"t3.emb": {"dtype": "F16", "shape": [704, 1024], "data_offsets": [0, 8]}})
            pt.write_bytes(b"fake")

            diff_same = checkpoint_diff.compare_metadata(checkpoint_diff.read_safetensors_meta(a), checkpoint_diff.read_safetensors_meta(a))
            self.assertTrue(diff_same["compatible_strict"])
            diff_bad = checkpoint_diff.compare_metadata(checkpoint_diff.read_safetensors_meta(a), checkpoint_diff.read_safetensors_meta(b))
            self.assertFalse(diff_bad["compatible_strict"])
            self.assertEqual(len(diff_bad["shape_mismatches"]), 1)

            with self.assertRaises(ValueError):
                checkpoint_diff.read_checkpoint_meta(pt, allow_torch=False)


class TestUpdateIntelligence(unittest.TestCase):
    def test_semver_changelog_and_dep_diff(self) -> None:
        rep = monitor.compare_changelogs("0.1.2", "0.1.7")
        self.assertTrue(rep["upgrade_available"])
        self.assertEqual(rep["risk_level"], "HIGH")
        self.assertGreater(len(rep["breaking_changes"]), 0)

        dd = monitor.diff_dependency_maps(
            {"torch": "2.6.0", "oldpkg": "1.0"},
            {"torch": "2.7.0", "safetensors": "0.5.0"},
        )
        self.assertEqual(dd["added"], {"safetensors": "0.5.0"})
        self.assertEqual(dd["removed"], {"oldpkg": "1.0"})
        self.assertEqual(dd["changed"]["torch"], {"from": "2.6.0", "to": "2.7.0"})

    def test_backup_guard_roundtrip_and_sha256(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            bak = Path(tmp) / "bak"
            src.mkdir()
            (src / "a.txt").write_text("hello v2", encoding="utf-8")
            manifest = backup_guard.create_verified_backup(src, bak, label="test")
            manifest_path = Path(manifest["archive_path"]).with_suffix(".manifest.json")
            self.assertTrue(backup_guard.verify_backup(manifest_path))
            Path(manifest["archive_path"]).write_bytes(b"corrupted")
            self.assertFalse(backup_guard.verify_backup(manifest_path))


class TestHardwareLab(unittest.TestCase):
    def test_collect_snapshot_structure(self) -> None:
        snap = diagnostics.collect_snapshot(SKILL_ROOT)
        self.assertIn("os", snap)
        self.assertIn("python", snap)
        self.assertIn("execution_guidance", snap)
        self.assertFalse(snap["benchmarks_executed"])
        self.assertIn(snap["execution_guidance"]["profile"], {"cpu_only", "nvidia_cuda", "nvidia_cuda_limited", "apple_mps"})


class TestMultilingualLab2(unittest.TestCase):
    def test_language_check_blocks_silent_dialect_fallback(self) -> None:
        ok = language_check.check_language_support("chatterbox-multilingual-pt-br", "pt-BR")
        self.assertTrue(ok["supported"])
        self.assertEqual(ok["priority_tier"], 1)

        bad_pt = language_check.check_language_support("chatterbox-multilingual-pt-pt", "pt-BR")
        self.assertFalse(bad_pt["supported"])
        self.assertEqual(bad_pt["status"], "FAIL")

        base_only = language_check.check_language_support("chatterbox-multilingual-v3", "pt-BR")
        self.assertEqual(base_only["match_type"], "base_language_only")
        self.assertEqual(base_only["status"], "UNVERIFIED")

    def test_normalizer_ptbr_lexicon_phonetic_lint_and_es_warning(self) -> None:
        res = normalizer.analyze_and_chunk(
            "O Dr. João pagou R$ 1.234,56 em 26/12/2026 via PIX depois de sentir sede na sede.",
            language="pt-BR",
            max_chars=120,
            lexicon_path=SKILL_ROOT / "modules/multilingual_lab/lexicon_ptbr.example.json",
        )
        self.assertTrue(any("pics" in c for c in res["chunks"]))
        self.assertFalse(any(c.endswith("Dr.") for c in res["chunks"]))
        self.assertIsNotNone(res["lexicon_hash"])
        self.assertTrue(any("homograph" in w for w in res["warnings"]))

        es_res = normalizer.analyze_and_chunk("Cuando llegaste?", language="es", max_chars=120)
        self.assertTrue(any("¿" in w for w in es_res["warnings"]))

    def test_regression_suite_chunks_all_languages(self) -> None:
        suite = json.loads((SKILL_ROOT / "modules/multilingual_lab/regression_suite.json").read_text(encoding="utf-8"))
        for case in suite["cases"]:
            chunks = normalizer.chunk_text(case["text"], language=case["language"], max_chars=220)
            self.assertGreaterEqual(len(chunks), 1)
            self.assertTrue(all(len(c) <= 220 for c in chunks))


class TestCreatorLab2AndStudio(unittest.TestCase):
    def setUp(self) -> None:
        self.example = json.loads((SKILL_ROOT / "modules/creator_lab/project_example.json").read_text(encoding="utf-8"))

    def test_example_valid_and_deterministic_cache_key(self) -> None:
        errs, warns = creator_manifest.validate_manifest(self.example, today=dt.date(2026, 12, 26))
        self.assertEqual(errs, [])
        self.assertTrue(any("estimated timing" in w for w in warns))

        seg = self.example["segments"][0]
        bcfg = self.example["backends"][seg["backend_id"]]
        k1 = creator_manifest.compute_segment_cache_key(seg, bcfg, lexicon_hash="abc")
        k2 = creator_manifest.compute_segment_cache_key(seg, bcfg, lexicon_hash="abc")
        k3 = creator_manifest.compute_segment_cache_key(seg, bcfg, lexicon_hash="xyz")
        self.assertEqual(k1, k2)
        self.assertNotEqual(k1, k3)

    def test_blocks_unauthorized_expired_vc_rights_and_bad_tag(self) -> None:
        bad = copy.deepcopy(self.example)
        bad["template"] = "voice_conversion"
        bad["speakers"][0]["consent"]["status"] = "denied"
        bad["speakers"][1]["consent"]["expires_at"] = "2026-01-01"
        bad["segments"][0]["text"] = "Teste [laugh] proibido"
        errs, _ = creator_manifest.validate_manifest(bad, today=dt.date(2026, 12, 26))
        self.assertTrue(any("unauthorized" in e for e in errs))
        self.assertTrue(any("expired" in e for e in errs))
        self.assertTrue(any("inline tag" in e for e in errs))
        self.assertTrue(any("source_rights_confirmed" in e for e in errs))

    def test_studio_spec_covers_10_panels_and_local_bind(self) -> None:
        spec = studio_spec.export_studio_spec()
        self.assertEqual(len(spec["panels"]), 10)
        self.assertEqual(spec["default_bind_host"], "127.0.0.1")
        self.assertTrue(spec["decoupled_from_engine"])
        self.assertFalse(spec["replaces_skill"])


class TestAudioQualityLab(unittest.TestCase):
    def test_real_wav_analysis_clipping_dc_and_ab_compare(self) -> None:
        sr = 16000
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.wav"
            bad = Path(tmp) / "bad.wav"
            sine = [0.5 * math.sin(2.0 * math.pi * 440.0 * i / sr) for i in range(sr)]
            clipped_dc = [max(-1.0, min(1.0, 1.5 * math.sin(2.0 * math.pi * 440.0 * i / sr) + 0.2)) for i in range(sr)]
            _write_pcm16_wav(clean, sine, sr=sr)
            _write_pcm16_wav(bad, clipped_dc, sr=sr)

            res_clean = analyzer.analyze_wav(clean, reference_text="Teste simples.", generation_seconds=0.5)
            self.assertEqual(res_clean["flags"], [])
            self.assertEqual(res_clean["rtf"], 0.5)
            self.assertAlmostEqual(res_clean["duration_seconds"], 1.0, places=3)

            res_bad = analyzer.analyze_wav(bad)
            self.assertIn("clipping_detected", res_bad["flags"])
            self.assertIn("dc_offset_high", res_bad["flags"])

            ab = analyzer.compare_ab(clean, bad)
            self.assertGreater(ab["deltas_b_minus_a"]["clipped_samples"], 0)
            self.assertGreater(ab["deltas_b_minus_a"]["rms_dbfs"], 0)


if __name__ == "__main__":
    unittest.main()
