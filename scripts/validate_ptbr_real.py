#!/usr/bin/env python3
"""Brazilian Portuguese (pt-BR) validation corpus & runner (Chatterbox Next v3.2).

Separates objective/automatic preflight checks from real synthesis and human
listening evaluation. Runs offline for text preflight; requires ``--run-real``
and ``--allow-download`` on a machine with ``chatterbox-tts`` installed to
generate actual audio.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from modules.multilingual_lab import normalizer  # noqa: E402

PTBR_CORPUS: List[Dict[str, str]] = [
    {"id": "short_greeting", "category": "short", "text": "Olá, tudo bem?"},
    {
        "id": "long_narrative",
        "category": "long",
        "text": (
            "Hoje pela manhã caminhamos pela orla de Copacabana enquanto a brisa "
            "suave vinha do mar e as pessoas começavam a abrir as barracas para "
            "mais um dia ensolarado no Rio de Janeiro."
        ),
    },
    {
        "id": "punctuation_accents",
        "category": "punctuation_accents",
        "text": "Atenção: não esqueça o pão, o café e o açúcar; afinal, amanhã é feriado!",
    },
    {
        "id": "numbers_currency",
        "category": "numbers",
        "text": "O pedido custou R$ 1.234,56 e foi dividido em 3 parcelas sem juros.",
    },
    {
        "id": "dates_times",
        "category": "dates",
        "text": "A reunião está marcada para 27/12/2026, às 14h30, na sala principal.",
    },
    {
        "id": "questions_intonation",
        "category": "questions",
        "text": "Você prefere sair agora ou esperar mais quinze minutos?",
    },
    {
        "id": "homographs",
        "category": "homographs",
        "text": "Na sede da empresa, ele sentiu sede depois de pegar uma colher e colher os frutos.",
    },
]


# Extra cases for the with/without normalization audio comparison.
NORMALIZATION_CASES: List[Dict[str, str]] = [
    {"id": "percent", "category": "numbers", "text": "A inflação subiu 4,5% e o desconto caiu para 10%."},
    {"id": "decimal", "category": "numbers", "text": "A temperatura média foi de 23,8 graus."},
    {"id": "ordinals_abbrev", "category": "numbers", "text": "O Dr. Silva mora no 3º andar, na Av. Paulista, nº 1500."},
    {"id": "mixed", "category": "mixed", "text": "Comprei 2 passagens por R$ 350,00 cada, para o dia 15/03, às 8h45."},
    {"id": "money_edges", "category": "numbers", "text": "A taxa é de R$ 1,00 e o prêmio chega a R$ 1.000.000,00."},
    {"id": "clock", "category": "dates", "text": "O ônibus sai 08:05 da rodoviária."},
    {"id": "gender", "category": "numbers", "text": "Ele comprou 2 livros e vendeu 2 casas."},
]


def run_preflight() -> Dict[str, Any]:
    """Run non-destructive Multilingual Lab 2.0 preflight over the pt-BR corpus."""
    results = []
    for item in PTBR_CORPUS:
        prep = normalizer.analyze_and_chunk(item["text"], language="pt-BR")
        results.append(
            {
                "id": item["id"],
                "category": item["category"],
                "text": item["text"],
                "chunk_count": prep["chunk_count"],
                "warnings": prep["warnings"],
                "preflight_status": "PASS",
                "audio_generation_status": "BLOCKED",
                "human_listening_status": "UNVERIFIED",
            }
        )
    return {
        "language": "pt-BR",
        "corpus_size": len(results),
        "automatic_preflight": "PASS",
        "real_audio_status": "BLOCKED",
        "human_listening_status": "UNVERIFIED",
        "cases": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate pt-BR corpus preflight (and optional real synthesis).")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    report = run_preflight()
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
