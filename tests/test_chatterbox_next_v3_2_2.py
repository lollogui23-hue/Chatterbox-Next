"""pt-BR text normalization (Chatterbox Next v3.2.2)."""
import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT))

from modules.multilingual_lab import normalizer  # noqa: E402
from modules.multilingual_lab.ptbr_text import cardinal, normalize  # noqa: E402

CASES = {
    "R$ 1.234,56": "mil duzentos e trinta e quatro reais e cinquenta e seis centavos",
    "R$ 1,00 e R$ 0,01": "um real e um centavo",
    "R$ 0,50": "cinquenta centavos",
    "R$ 2.000.000": "dois milhões de reais",
    "R$ 2,5 milhões": "dois vírgula cinco milhões de reais",
    "às 14h30": "às quatorze horas e trinta minutos",
    "às 1h e às 2h01": "às uma hora e às duas horas e um minuto",
    "às 09:15": "às nove horas e quinze minutos",
    "em 27/12/2026.": "em vinte e sete de dezembro de dois mil e vinte e seis.",
    "em 01/05/2027": "em primeiro de maio de dois mil e vinte e sete",
    "no dia 7/9": "no dia sete de setembro",
    "subiu 12,5% e 1%": "subiu doze vírgula cinco por cento e um por cento",
    "pi é 3,14 e não 3,05": "pi é três vírgula quatorze e não três vírgula zero cinco",
    "a 1ª vez no 23º andar": "a primeira vez no vigésimo terceiro andar",
    "2 casas e 2 livros": "duas casas e dois livros",
    "em 3 parcelas, 2 dias e 201 páginas": "em três parcelas, dois dias e duzentas e uma páginas",
    "2 mil pessoas e 2 mil reais": "duas mil pessoas e dois mil reais",
    "Há 1.234 itens e 1.000.000 de votos": "Há mil duzentos e trinta e quatro itens e um milhão de votos",
    "2 passagens": "duas passagens",
    "22 mãos e 11 páginas": "vinte e duas mãos e onze páginas",
    "Em 1990 havia muitos": "Em mil novecentos e noventa havia muitos",
    "Dr. João e Dra. Ana, Av. Brasil, nº 100": "Doutor João e Doutora Ana, Avenida Brasil, número cem",
    "frutas, pães etc.": "frutas, pães etcétera.",
    "Na sede da empresa, sentiu sede e pegou 2 colheres para colher 15 frutos.":
        "Na sede da empresa, sentiu sede e pegou duas colheres para colher quinze frutos.",
}

UNCHANGED = [
    "ligue 98765-4321", "CPF 123.456.789-09", "IP 192.168.100.200", "versão 3.2.2", "3.14", "MP3, 4K e B2B",
    "código 007", "protocolo 123456789", "João 3:16", "31/02/2026", "3/4 da turma", "27/12/26", "25°", "-5",
    "2 xyz", "25h99", "das 10-15", "+55 11 3333 4444", "US$ 5,00", "€ 3", "10%-15%", "R$5,5", "300 alunas", "(11) 98765-4321",
]


class TestPtbrText(unittest.TestCase):
    def test_conversions(self):
        for source, spoken in CASES.items():
            with self.subTest(source=source):
                self.assertEqual(normalize(source), spoken)

    def test_ambiguous_input_is_left_alone(self):
        for source in UNCHANGED:
            with self.subTest(source=source):
                self.assertEqual(normalize(source), source)

    def test_cardinals(self):
        self.assertEqual(cardinal(1100), "mil e cem")
        self.assertEqual(cardinal(2200, True), "duas mil e duzentas")

    def test_disable_and_original_preserved(self):
        text = "Pague R$ 5,00 às 14h."
        self.assertEqual(normalize(text, enabled=False), text)
        res = normalizer.analyze_and_chunk(text, language="pt-BR")
        self.assertEqual(res["original"], text)
        self.assertIn("cinco reais", res["chunks"][0])
        self.assertIn("R$ 5,00", normalizer.analyze_and_chunk(text, language="pt-BR", expand_numbers=False)["chunks"][0])
        self.assertIn("R$ 5,00", normalizer.analyze_and_chunk(text, language="pt-PT")["chunks"][0])


if __name__ == "__main__":
    unittest.main()
