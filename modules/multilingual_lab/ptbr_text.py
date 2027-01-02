#!/usr/bin/env python3
"""Brazilian Portuguese numeric and abbreviation normalization before TTS (stdlib only).

Conservative by design: what is ambiguous (unknown noun gender after 1, 2 or hundreds, phone
numbers, codes, dot decimals, dd/mm without "dia") is left as written.
"""

from __future__ import annotations

import argparse
import datetime
import re
from typing import List, Optional

UNITS = ("zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze "
         "dezesseis dezessete dezoito dezenove").split()
TENS = "_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
HUNDREDS = ("_ cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos "
            "oitocentos novecentos").split()
MONTHS = ("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro").split()
ORD_UNITS = "_ primeiro segundo terceiro quarto quinto sexto sétimo oitavo nono".split()
ORD_TENS = ("_ décimo vigésimo trigésimo quadragésimo quinquagésimo sexagésimo septuagésimo "
            "octogésimo nonagésimo").split()
ORD_HUNDREDS = ("_ centésimo ducentésimo trecentésimo quadringentésimo quingentésimo sexcentésimo "
                "septingentésimo octingentésimo noningentésimo").split()

FEMININE = set("parcela parcelas hora horas vez vezes pessoa pessoas casa casas semana semanas página "
               "páginas vaga vagas unidade unidades loja lojas sala salas peça peças mulher mulheres "
               "criança crianças noite noites tarde tardes manhã manhãs equipe equipes fase fases parte "
               "partes chave chaves ponte pontes mensagem mensagens viagem viagens passagem passagens imagem imagens "
               "xícara xícaras colher colheres mão mãos foto fotos moto motos".split())
MASCULINE = set("dia dias mês meses real reais problema problemas mapa mapas programa programas sistema "
                "sistemas idioma idiomas clima tema temas livro livros ano anos minuto minutos segundo "
                "segundos gol gols item itens animal animais lugar lugares par pares".split())
# Words that do not tell the gender and normally leave the number in its default form.
NEUTRAL = set("e ou de do da dos das em no na nos nas a à às ao para por com sem que se são é foi mais "
              "menos até entre sobre quando como mas".split())

ABBREVIATIONS = (("Profa.", "professora"), ("Prof.", "professor"), ("Dra.", "doutora"), ("Dr.", "doutor"),
                 ("Sras.", "senhoras"), ("Srs.", "senhores"), ("Sra.", "senhora"), ("Sr.", "senhor"),
                 ("Av.", "avenida"), ("pág.", "página"), ("tel.", "telefone"), ("obs.", "observação"))

INT = r"(?:\d{1,3}(?:\.\d{3})+|\d+)"
# Not glued to letters, other digits, or separators used by codes, phones, fractions and versions.
LEFT = r"(?<![\w.,/:\-−$+])(?<!\d )(?<![$€£] )"
RIGHT = r"(?![\wºª°]|[.,/:\-−]\d|-\w|\)? \d)"
# A number right after one of these labels (optionally "... é", ":", "número") is an identifier, not a quantity.
# shortcut: a fixed label list, so "ele conta 3 histórias" also keeps its digit; extend the list on real misses.
ID_LABEL = re.compile(
    r"\b(?:telefone|fone|celular|whatsapp|ligue|ramal|código|protocolo|senha|pin|cpf|cnpj|cep|rg|versão|conta|agência"
    r"|chave|nota fiscal|nf|pedido)(?: de [^\W\d]+)?(?:\s?:| número| é| era| será)* $", re.IGNORECASE)


def cardinal(n: int, feminine: bool = False) -> str:
    if n < 20:
        word = UNITS[n]
        return {"um": "uma", "dois": "duas"}.get(word, word) if feminine else word
    if n < 100:
        return TENS[n // 10] + (f" e {cardinal(n % 10, feminine)}" if n % 10 else "")
    if n == 100:
        return "cem"
    if n < 1000:
        head = HUNDREDS[n // 100]
        if feminine and n >= 200:
            head = head[:-2] + "as"
        return head + (f" e {cardinal(n % 100, feminine)}" if n % 100 else "")
    for size, one, many in ((10**9, "um bilhão", "bilhões"), (10**6, "um milhão", "milhões"), (1000, "mil", "mil")):
        if n >= size:
            q, r = divmod(n, size)
            fem = feminine and size == 1000
            head = one if q == 1 else f"{cardinal(q, fem)} {many}"
            if not r:
                return head
            joint = " e " if r < 100 or (r < 1000 and r % 100 == 0) else " "
            return head + joint + cardinal(r, feminine)
    raise ValueError(n)


def ordinal(n: int, feminine: bool = False) -> str:
    words = [w for w in (ORD_HUNDREDS[n // 100] if n >= 100 else "", ORD_TENS[n // 10 % 10] if n // 10 % 10 else "",
                         ORD_UNITS[n % 10] if n % 10 else "") if w]
    return " ".join(w[:-1] + "a" if feminine else w for w in words)


def _int(text: str) -> int:
    return int(text.replace(".", ""))


def _decimal(integer: str, fraction: Optional[str]) -> str:
    out = cardinal(_int(integer))
    if fraction:
        zeros = len(fraction) - len(fraction.lstrip("0"))
        rest = fraction[zeros:]
        tail = ["zero"] * zeros + ([cardinal(int(rest))] if rest and len(rest) <= 3 else [UNITS[int(d)] for d in rest])
        out += " vírgula " + " ".join(tail)
    return out


def _too_big(integer: str) -> bool:
    return _int(integer) >= 10**12


def _money(m: "re.Match[str]") -> str:
    integer, cents, scale = m.group(1), m.group(2), m.group(3)
    if _too_big(integer):
        return m.group()
    if scale:
        word = scale.lower()
        of = "" if word == "mil" else "de "
        return f"{_decimal(integer, cents)} {scale} {of}reais"
    if cents and len(cents) != 2:
        return m.group()
    reais, centavos = _int(integer), int(cents or 0)
    parts = []
    if reais or not centavos:
        of = "de " if reais and reais % 10**6 == 0 else ""
        parts.append(f"{cardinal(reais)} {of}{'real' if reais == 1 else 'reais'}")
    if centavos:
        parts.append(f"{cardinal(centavos)} {'centavo' if centavos == 1 else 'centavos'}")
    return " e ".join(parts)


def _time(hour: int, minute: int) -> str:
    out = f"{cardinal(hour, True)} {'hora' if hour < 2 else 'horas'}"
    if minute:
        out += f" e {cardinal(minute)} {'minuto' if minute == 1 else 'minutos'}"
    return out


def _date(day: str, month: str, year: int) -> Optional[str]:
    try:
        datetime.date(year, int(month), int(day))
    except ValueError:
        return None
    return f"{'primeiro' if int(day) == 1 else cardinal(int(day))} de {MONTHS[int(month) - 1]}"


def _full_date(m: "re.Match[str]") -> str:
    spoken = _date(m.group(1), m.group(2), int(m.group(3)))
    return f"{spoken} de {cardinal(int(m.group(3)))}" if spoken else m.group()


def _day_month(m: "re.Match[str]") -> str:
    spoken = _date(m.group(2), m.group(3), 2000)
    return f"{m.group(1)} {spoken}" if spoken else m.group()


def _gender(word: str) -> Optional[bool]:
    """True feminine, False masculine, None unknown."""
    w = word.lower()
    if w in FEMININE or w.endswith(("ção", "ções", "dade", "dades", "são", "sões") if len(w) > 3 else ("ção",)):
        return True
    if w in MASCULINE or w in NEUTRAL or w.endswith(("o", "os")):
        return False
    return None


def _bare_integer(m: "re.Match[str]") -> str:
    raw, mil, noun = m.group(1), m.group(2) or "", m.group(3)
    if ID_LABEL.search(m.string[:m.start()]):
        return m.group()
    digits = raw.replace(".", "")
    # Leading zeros, ungrouped 7+ digits and 4+ groups look like identifiers, phones or IPs.
    if (len(digits) > 1 and digits[0] == "0") or ("." not in raw and len(digits) > 6) or raw.count(".") > 2:
        return m.group()
    n = int(digits)
    ends_1_2 = lambda k: k % 10 in (1, 2) and k % 100 not in (11, 12)
    gendered = ends_1_2(n) or (n % 1000) // 100 >= 2 or (n >= 1000 and ends_1_2(n // 1000 % 1000))
    feminine = False
    if noun and gendered:
        feminine = _gender(noun)
        if feminine is None:
            # A year after "em", "desde" or "ano" needs no agreement with the next word.
            if 1900 <= n <= 2099 and re.search(r"\b(?:[Ee]m|[Dd]esde|[Aa]no) $", m.string[:m.start()]):
                feminine = False
            else:
                return m.group()
    words = cardinal(n, bool(feminine))
    return words + mil + (f" {noun}" if noun else "")


def normalize(text: str, enabled: bool = True) -> str:
    """Return the spoken form of ``text``; the caller's string is never modified."""
    if not enabled:
        return text
    out = text
    for abbr, full in ABBREVIATIONS:
        out = re.sub(rf"(?<!\w){re.escape(abbr)}(?=\s+\w)",
                     lambda m: full.capitalize() if m.group()[0].isupper() else full, out, flags=re.IGNORECASE)
    out = re.sub(r"(?<!\w)etc\.(?=\s+[a-zà-ú]|\s*[,;:)])", "etcétera", out)
    out = re.sub(r"(?<!\w)etc\.", "etcétera.", out)
    out = re.sub(r"(?<!\w)[Nn][º°]\.?\s*(?=\d)", "número ", out)
    out = re.sub(rf"(?<![\w\-−])R\$\s?({INT})(?:,(\d+))?(?:\s(mil|milhão|milhões|bilhão|bilhões)\b)?(?![\d]|[.,\-−–]\d)",
                 _money, out)
    out = re.sub(r"(?<![\w/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\w/])", _full_date, out)
    out = re.sub(r"\b([Dd]ia) (\d{1,2})/(\d{1,2})(?![\w/])", _day_month, out)
    out = re.sub(r"(?<![\w.,:])([01]?\d|2[0-3])h([0-5]\d)?(?:min)?(?![\w:])",
                 lambda m: _time(int(m.group(1)), int(m.group(2) or 0)), out)
    out = re.sub(r"\b([Àà]s|[Dd]as|[Aa]té as) ([01]?\d|2[0-3]):([0-5]\d)(?![\d:])",
                 lambda m: f"{m.group(1)} {_time(int(m.group(2)), int(m.group(3)))}", out)
    # Without "às", only a zero-padded hour is unambiguously a clock time (not a verse or ratio).
    out = re.sub(r"(?<![\w.,:/\-])(0\d):([0-5]\d)(?![\w]|[:.,/\-]\d)",
                 lambda m: _time(int(m.group(1)), int(m.group(2))), out)
    out = re.sub(rf"{LEFT}({INT})(?:,(\d+))?\s?%(?![-−–]\d)",
                 lambda m: m.group() if _too_big(m.group(1)) else _decimal(m.group(1), m.group(2)) + " por cento", out)
    out = re.sub(r"(?<![\w.,])([1-9]\d{0,2})\.?([ºª])(?!\w)",
                 lambda m: ordinal(int(m.group(1)), m.group(2) == "ª"), out)
    out = re.sub(rf"{LEFT}({INT}),(\d+){RIGHT}",
                 lambda m: m.group() if _too_big(m.group(1)) else _decimal(m.group(1), m.group(2)), out)
    out = re.sub(rf"{LEFT}({INT}){RIGHT}(?!\s?%)( mil\b)?(?: ([^\W\d_]+))?",
                 lambda m: m.group() if _too_big(m.group(1)) else _bare_integer(m), out)
    return out


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Spoken form of pt-BR text.")
    parser.add_argument("--text", required=True)
    parser.add_argument("--no-normalize", action="store_true")
    args = parser.parse_args(argv)
    print(normalize(args.text, enabled=not args.no_normalize))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
