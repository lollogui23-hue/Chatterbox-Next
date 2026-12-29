#!/usr/bin/env python3
"""Multilingual Lab 2.0 non-destructive normalizer, lexicon, phonetic lint & chunker.

Prioritizes pt-BR (1), en (2), es (3), preserving diacritics and never silently
rewriting or translating source scripts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import ptbr_text

ABBREVIATIONS = {
    "pt-BR": ("sr.", "sra.", "srs.", "sras.", "dr.", "dra.", "prof.", "profa.", "av.", "r.", "etc.", "pág.", "pag.", "vol.", "num.", "tel.", "cel.", "obs."),
    "es": ("sr.", "sra.", "dr.", "dra.", "prof.", "av.", "etc.", "pág.", "vol.", "núm.", "tel.", "ej."),
    "en": ("mr.", "mrs.", "ms.", "dr.", "prof.", "st.", "ave.", "etc.", "vs.", "e.g.", "i.e.", "fig."),
}

PTBR_HOMOGRAPHS = ("sede", "colher", "acordo", "gosto", "jogo", "molho", "começo", "governo")
DOT_PLACEHOLDER = "\u2024"


def normalize_nfc(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"[ \t]+", " ", text).strip()


def apply_lexicon(text: str, lexicon_path: Optional[Path]) -> Tuple[str, List[Dict[str, Any]], Optional[str]]:
    if lexicon_path is None:
        return text, [], None
    raw_bytes = lexicon_path.read_bytes()
    lex_hash = hashlib.sha256(raw_bytes).hexdigest()[:16]
    data = json.loads(raw_bytes.decode("utf-8"))
    out = text
    applied: List[Dict[str, Any]] = []
    for entry in data.get("entries", []):
        term = entry.get("term", "")
        repl = entry.get("replacement", "")
        if not term:
            continue
        flags = 0 if entry.get("match_case", True) else re.IGNORECASE
        pat = rf"(?<!\w){re.escape(term)}(?!\w)" if entry.get("whole_word", True) else re.escape(term)
        new_out, count = re.subn(pat, repl, out, flags=flags)
        if count:
            applied.append({"term": term, "replacement": repl, "count": count})
            out = new_out
    return out, applied, lex_hash


def detect_phonetic_and_formatting_risks(text: str, language: str = "pt-BR") -> List[str]:
    warnings: List[str] = []
    base = language.split("-")[0].lower()

    if re.search(r"R\$\s*\d", text):
        warnings.append("Currency (R$) detected: verify natural reais/centavos expansion.")
    if re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", text):
        warnings.append("Date pattern detected: verify day/month order matches target locale.")
    if re.search(r"\b\d{1,2}h\d{2}\b", text):
        warnings.append("Time pattern (e.g., 14h30) detected: verify spoken horas/minutos.")
    if base == "pt":
        if re.search(r"\b\d+,\d+", text):
            warnings.append("Comma decimal detected: confirm pt-BR normalizer does not pause at ','.")
        if re.search(r"\b\d+°", text):
            warnings.append("Degree symbol '°' near number: verify whether ordinal 'º' was intended.")
        found_homo = [w for w in PTBR_HOMOGRAPHS if re.search(rf"(?<!\w){w}(?!\w)", text, flags=re.IGNORECASE)]
        if found_homo:
            warnings.append(f"Potential pt-BR homograph(s) requiring listening check: {', '.join(found_homo)}.")
        if re.search(r"\b(upload|deploy|feedback|software|login|streaming)\b", text, flags=re.IGNORECASE):
            warnings.append("English loanword(s) detected: listen for accent bleed or add lexicon override.")
    if base == "es" and ("?" in text and "¿" not in text):
        warnings.append("Spanish question missing opening '¿' — intonation may degrade.")
    if re.search(r"\[(?!\s*\])([a-zA-Z_-]+)\]", text):
        warnings.append("Inline bracket tag detected: only supported on Turbo/Nano (verify issue #557 per tag).")
    if re.search(r"https?://|www\.|@", text):
        warnings.append("URL or email detected: review spoken expansion before batch rendering.")
    return warnings


def _protect_periods(text: str, language: str) -> str:
    protected = re.sub(r"(?<=\d)\.(?=\d)", DOT_PLACEHOLDER, text)
    abbr_key = "pt-BR" if language.lower().startswith("pt") else ("es" if language.lower().startswith("es") else "en")
    for abbr in ABBREVIATIONS.get(abbr_key, ()):
        stem = re.escape(abbr[:-1])
        protected = re.sub(
            rf"(?<!\w)({stem})\.(?=\s|$|[,;:])",
            lambda m: m.group(1) + DOT_PLACEHOLDER,
            protected,
            flags=re.IGNORECASE,
        )
    return re.sub(r"(?<!\w)([A-ZÁÉÍÓÚÂÊÔÃÕÇÑ])\.(?=\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇÑ])", rf"\1{DOT_PLACEHOLDER}", protected)


def _split_long(seg: str, max_chars: int) -> List[str]:
    if len(seg) <= max_chars:
        return [seg]
    parts = re.split(r"(?<=[;:,—])\s+", seg)
    if len(parts) == 1:
        chunks, cur = [], ""
        for w in seg.split():
            cand = f"{cur} {w}".strip()
            if len(cand) <= max_chars or not cur:
                cur = cand
            else:
                chunks.append(cur)
                cur = w
        if cur:
            chunks.append(cur)
        return chunks
    chunks, cur = [], ""
    for p in parts:
        cand = f"{cur} {p}".strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                chunks.append(cur)
            if len(p) > max_chars:
                chunks.extend(_split_long(p, max_chars))
                cur = ""
            else:
                cur = p
    if cur:
        chunks.append(cur)
    return chunks


def chunk_text(text: str, language: str = "pt-BR", max_chars: int = 260) -> List[str]:
    if max_chars < 40:
        raise ValueError("max_chars must be >= 40.")
    out: List[str] = []
    for para in [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]:
        protected = _protect_periods(para, language)
        sents = [s.replace(DOT_PLACEHOLDER, ".").strip() for s in re.split(r"(?<=[.!?…])\s+", protected) if s.strip()]
        cur = ""
        for sent in sents:
            if len(sent) > max_chars:
                if cur:
                    out.append(cur)
                    cur = ""
                out.extend(_split_long(sent, max_chars))
                continue
            cand = f"{cur} {sent}".strip()
            if len(cand) <= max_chars:
                cur = cand
            else:
                if cur:
                    out.append(cur)
                cur = sent
        if cur:
            out.append(cur)
    return out


def analyze_and_chunk(text: str, language: str = "pt-BR", max_chars: int = 260, lexicon_path: Optional[Path] = None,
                      expand_numbers: bool = True) -> Dict[str, Any]:
    cleaned = normalize_nfc(text)
    warnings = detect_phonetic_and_formatting_risks(cleaned, language=language)
    transformed, applied, lex_hash = apply_lexicon(cleaned, lexicon_path)
    transformed = ptbr_text.normalize(transformed, enabled=expand_numbers and language.lower() == "pt-br")
    chunks = chunk_text(transformed, language=language, max_chars=max_chars)
    return {
        "language": language,
        "original": text,
        "normalized": transformed,
        "lexicon_hash": lex_hash,
        "lexicon_applied": applied,
        "warnings": warnings,
        "chunk_count": len(chunks),
        "chunks": chunks,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Multilingual Lab 2.0 non-destructive text preflight.")
    parser.add_argument("--language", default="pt-BR")
    parser.add_argument("--text", required=True)
    parser.add_argument("--lexicon", type=Path, default=None)
    parser.add_argument("--max-chars", type=int, default=260)
    parser.add_argument("--no-expand-numbers", action="store_true", help="Keep pt-BR numbers as written.")
    args = parser.parse_args(argv)
    print(json.dumps(analyze_and_chunk(args.text, args.language, args.max_chars, args.lexicon,
                                       not args.no_expand_numbers), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
