"""Chatterbox Next v3.2.4. Device tests inject availability: they check the logic, not any GPU."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(SKILL_ROOT), str(SKILL_ROOT / "scripts")]

import install_chatterbox_intel_mac as intel  # noqa: E402
from modules.hardware_lab.diagnostics import resolve_device  # noqa: E402
from modules.multilingual_lab.ptbr_text import normalize  # noqa: E402
from modules.testing import inference_engine as engine  # noqa: E402


class TestPtbrBroad(unittest.TestCase):
    def test_conversions(self):
        cases = {
            "3º andar": "terceiro andar", "1ª vez": "primeira vez", "R$ 0,50": "cinquenta centavos",
            "R$ 2,01": "dois reais e um centavo", "R$ 21,00": "vinte e um reais", "23h59":
            "vinte e três horas e cinquenta e nove minutos", "1 hora": "uma hora", "2 mulheres": "duas mulheres",
            "200 páginas": "duzentas páginas", "31/12/2026": "trinta e um de dezembro de dois mil e vinte e seis",
            "Dra. Paula": "Doutora Paula", "Sr. João": "Senhor João", "Av. Brasil": "Avenida Brasil",
            "100%": "cem por cento", "das 8h às 18h": "das oito horas às dezoito horas",
        }
        for source, spoken in cases.items():
            with self.subTest(source=source):
                self.assertEqual(normalize(source), spoken)

    def test_identifiers_stay(self):
        for source in ("código de acesso 4455", "protocolo de atendimento 123456", "senha de acesso: 1234",
                       "Ramal: 22", "protocolo 2026/1234", "0800 123 4567", "(21) 3333-4444", "IP 192.168.0.1",
                       "versão 2.0", "gripe H1N1"):
            with self.subTest(source=source):
                self.assertEqual(normalize(source), source)

    def test_counts_after_label_words_still_convert(self):
        self.assertEqual(normalize("um código de 6 dígitos"), "um código de seis dígitos")


class TestDeviceResolution(unittest.TestCase):
    def test_auto_and_fallback(self):
        self.assertEqual(resolve_device("auto", cuda=False, mps=False), ("cpu", ""))
        self.assertEqual(resolve_device("auto", cuda=False, mps=True), ("mps", ""))
        self.assertEqual(resolve_device("auto", cuda=True, mps=False), ("cuda", ""))
        for requested in ("cuda", "mps"):
            device, note = resolve_device(requested, cuda=False, mps=False)
            self.assertEqual(device, "cpu")
            self.assertIn(requested, note)


class TestGatesAndDependencies(unittest.TestCase):
    def test_voice_conversion_never_runs_without_consent(self):
        calls = []
        res = engine.test_voice_conversion(source_wav=Path("a"), target_wav=Path("b"), output_wav=Path("c"),
                                           backend_loader=lambda *a: calls.append(a))
        self.assertEqual((res["status"], calls), ("BLOCKED", []))

    def test_missing_tts_output_is_a_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = engine.test_tts_inference(output_wav=Path(tmp) / "x.wav", backend_loader=lambda *a: {})
        self.assertEqual(res["status"], "FAIL")

    def test_watermark_not_detected_is_a_failure(self):
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            path = Path(f.name)
        try:
            res = engine.test_watermark_support(audio_wav=path, watermark_checker=lambda p: {"detected": False})
        finally:
            path.unlink()
        self.assertIn(res["status"], ("FAIL", "UNVERIFIED"))

    def test_intel_overrides_are_explicit_and_unchanged(self):
        self.assertEqual(intel.OVERRIDES, {"torch": "torch==2.2.2", "torchaudio": "torchaudio==2.2.2",
                                           "numpy": "numpy<2"})

    def test_skill_name_and_size_limits(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        front = re.match(r"---\n(.*?)\n---\n", skill, re.S).group(1)
        self.assertRegex(front, r"(?m)^name: [a-z0-9-]{1,64}$")
        self.assertLess(len(skill.splitlines()), 500)


if __name__ == "__main__":
    unittest.main()
