import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "ci")]

import blind_kit  # noqa: E402
import greeting_probe  # noqa: E402
from modules.multilingual_lab.ptbr_text import normalize  # noqa: E402
from modules.testing.inference_engine import generate_with_reference_voice  # noqa: E402


class Conds:
    def __init__(self, t3):
        self.t3 = t3


class FakeModel:
    """Simulated: mimics how upstream replaces and mutates ``conds``. Real inference is in CI."""

    def __init__(self):
        self.conds = Conds("default")

    def generate(self, text, audio_prompt_path=None, fail=False):
        if audio_prompt_path:
            self.conds = Conds("cloned")
        self.conds.t3 += ""  # upstream reassigns conds.t3 on an exaggeration change
        if fail:
            raise RuntimeError("inference failed")
        return self.conds.t3


class Identifiers(unittest.TestCase):
    def test_identifiers_stay_as_written(self):
        for text in ("o código é 4455", "a senha é 1234", "o PIN é 4321", "PIN 4321", "meu telefone é 99999",
                     "fone: 190", "conta número 5521", "agência 4410", "chave de acesso 9988", "NF 5566",
                     "protocolo: número 45", "O valor vai de R$ 10-20"):
            self.assertEqual(normalize(text), text)

    def test_quantities_are_still_spoken(self):
        self.assertEqual(normalize("Temos 45 vagas"), "Temos quarenta e cinco vagas")
        self.assertEqual(normalize("R$ 10 por pessoa"), "dez reais por pessoa")

    def test_off_keeps_original(self):
        self.assertEqual(normalize("R$ 10 às 08:05", enabled=False), "R$ 10 às 08:05")


class ReferenceVoice(unittest.TestCase):
    def test_consent_is_required(self):
        model = FakeModel()
        with self.assertRaises(PermissionError):
            generate_with_reference_voice(model, "oi", "ref.wav")
        self.assertEqual(model.generate("oi"), "default")

    def test_voice_is_restored(self):
        model = FakeModel()
        self.assertEqual(generate_with_reference_voice(model, "oi", "ref.wav", authorized_consent=True), "cloned")
        self.assertEqual(model.generate("oi"), "default")

    def test_voice_is_restored_after_an_error(self):
        model = FakeModel()
        with self.assertRaises(RuntimeError):
            generate_with_reference_voice(model, "oi", "ref.wav", authorized_consent=True, fail=True)
        self.assertEqual(model.generate("oi"), "default")


class Listening(unittest.TestCase):
    def test_sheet_is_blind_and_key_is_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "in" / "greeting-ptbr"
            folder.mkdir(parents=True)
            outputs = []
            for seed in (0, 1, 3):
                (folder / f"{seed}.wav").write_bytes(b"RIFF")
                outputs.append({"id": "greet_plain", "text": "Olá, tudo bem?", "seed": seed, "wav": f"{seed}.wav"})
            (folder / "tts.json").write_text(json.dumps(
                {"model": "ptbr", "stages": {"inference": {"outputs": outputs}}}), encoding="utf-8")
            self.assertEqual(blind_kit.build(Path(tmp) / "in", Path(tmp) / "kit", "run"), 2)
            sheet = (Path(tmp) / "kit/audio/ficha.csv").read_text(encoding="utf-8-sig")
            self.assertNotIn("ptbr", sheet)
            self.assertNotIn("tudo bem", sheet)
            rows = list(csv.DictReader(sheet.splitlines()))
            self.assertEqual([r["rodada"] for r in rows], ["1", "2"])
            self.assertTrue(all(not r["naturalidade"] for r in rows))
            self.assertIn("ptbr", (Path(tmp) / "kit/key/chave.csv").read_text(encoding="utf-8-sig"))

    def test_settings_use_only_official_arguments(self):
        used = {k for v in greeting_probe.SETTINGS.values() for k in v}
        self.assertLessEqual(used, {"cfg_weight", "temperature", "exaggeration"})


if __name__ == "__main__":
    unittest.main()
