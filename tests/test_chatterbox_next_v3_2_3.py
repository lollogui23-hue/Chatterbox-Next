"""Chatterbox Next v3.2.3: normalizer cases, neutral ASR metric and skill structure."""
import re
import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(SKILL_ROOT), str(SKILL_ROOT / "ci"), str(SKILL_ROOT / "scripts")]

import asr_quality  # noqa: E402
import validate_ptbr_real  # noqa: E402
from greeting_probe import VARIANTS  # noqa: E402
from modules.multilingual_lab.ptbr_text import normalize  # noqa: E402

CASES = {
    "R$ 1,00": "um real",
    "R$ 1.234,56": "mil duzentos e trinta e quatro reais e cinquenta e seis centavos",
    "R$ 1.000.000,00": "um milhão de reais",
    "14h30": "quatorze horas e trinta minutos",
    "08:05": "oito horas e cinco minutos",
    "Saímos 00:30.": "Saímos zero hora e trinta minutos.",
    "às 08:05": "às oito horas e cinco minutos",
    "12,5%": "doze vírgula cinco por cento",
    "2 livros e 2 casas": "dois livros e duas casas",
}

UNCHANGED = [
    "versão 3.2.2", "v3.2.3", "Python 3.9", "versão 12", "(11) 98765-4321", "+55 11 98765-4321",
    "ramal 204", "Ligue 190", "código 4521", "protocolo número 98765", "senha: 1234", "CEP 01310-100",
    "João 3:16", "placar de 10:05", "duração 01:02:03", "proporção 1:50",
    "Eu gosto do gosto dessa fruta.", "O jogo começa quando eu jogo a bola.", "A forma da forma é redonda.",
]


class TestNormalizerV323(unittest.TestCase):
    def test_conversions_on_and_off(self):
        for source, spoken in CASES.items():
            with self.subTest(source=source):
                self.assertEqual(normalize(source), spoken)
                self.assertEqual(normalize(source, enabled=False), source)

    def test_identifiers_versions_and_homographs_untouched(self):
        for source in UNCHANGED:
            with self.subTest(source=source):
                self.assertEqual(normalize(source), source)


class TestNeutralMetric(unittest.TestCase):
    def test_every_corpus_case_has_a_reference(self):
        ids = [c["id"] for c in validate_ptbr_real.PTBR_CORPUS + validate_ptbr_real.NORMALIZATION_CASES]
        for case_id in ids + list(VARIANTS):
            with self.subTest(case_id=case_id):
                # The reference must not be the normalizer's own output only: source spelling is accepted too.
                self.assertIn(case_id, asr_quality.REFERENCES)

    def test_scoring(self):
        template = "às {quatorze e trinta|duas e meia}"
        self.assertEqual(asr_quality.score(template, "Às catorze e trinta."), (0.0, 0.0))
        self.assertEqual(asr_quality.score(template, "às duas e meia"), (0.0, 0.0))
        self.assertGreater(asr_quality.score(template, "às 14h30")[0], 0)
        money = asr_quality.REFERENCES["numbers_currency"]
        right = "O pedido custou R$ 1.234,56 e foi dividido em 3 parcelas sem juros."
        self.assertEqual(asr_quality.score(money, right), (0.0, 0.0))
        self.assertGreater(asr_quality.score(money, right.replace("1.234", "1.224"))[0], 0)


class TestSkillStructure(unittest.TestCase):
    def test_frontmatter_and_internal_paths(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        front = re.match(r"---\n(.*?)\n---\n", skill, re.S).group(1)
        self.assertRegex(front, r"(?m)^name: chatterbox-next$")
        description = re.search(r"(?m)^description: (.+)$", front).group(1)
        self.assertLessEqual(len(description), 1024)
        paths = re.findall(r"\b((?:modules|references|scripts|ci|reports|tests)/[\w./-]*\.(?:py|md|json)|[A-Z_]+\.md)\b", skill)
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((SKILL_ROOT / path).exists())


if __name__ == "__main__":
    unittest.main()
