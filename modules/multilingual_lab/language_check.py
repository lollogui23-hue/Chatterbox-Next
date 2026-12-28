#!/usr/bin/env python3
"""Explicit backend language & dialect checker (never allows silent pt-PT/en fallback)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_CATALOG = Path(__file__).resolve().parent.parent / "model_discovery" / "catalog.json"

PRIORITY_TIERS = {
    "pt-BR": 1,
    "en": 2,
    "es": 3,
    "es-MX": 3,
    "es-ES": 3,
}


def check_language_support(model_id: str, language: str, catalog: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    cat = catalog or json.loads(DEFAULT_CATALOG.read_text(encoding="utf-8"))
    entry = next((m for m in cat.get("models", []) if m.get("id") == model_id), None)
    if entry is None:
        return {"supported": False, "status": "UNVERIFIED", "reason": f"Unknown model_id '{model_id}' in catalog."}

    langs = entry.get("languages") or []
    exact = any(l.lower() == language.lower() for l in langs)
    base = language.split("-")[0].lower()
    base_match = any(l.lower() == base for l in langs)
    dialect_specific = bool(entry.get("dialect_specific", False))

    if exact:
        return {
            "supported": True,
            "match_type": "exact",
            "status": "PASS",
            "priority_tier": PRIORITY_TIERS.get(language, 4),
            "model_id": model_id,
            "language": language,
            "compatibility_status": entry.get("compatibility_status"),
        }
    if base_match and not dialect_specific:
        return {
            "supported": True,
            "match_type": "base_language_only",
            "status": "UNVERIFIED",
            "priority_tier": PRIORITY_TIERS.get(language, 4),
            "model_id": model_id,
            "language": language,
            "warning": f"Model '{model_id}' lists base '{base}', not dialect-specific '{language}'. Verify accent/pronunciation by ear.",
        }
    return {
        "supported": False,
        "match_type": "none",
        "status": "FAIL",
        "model_id": model_id,
        "language": language,
        "declared_languages": langs,
        "reason": f"Refusing silent fallback: '{model_id}' does not support '{language}'.",
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Verify explicit language/dialect support against model catalog.")
    parser.add_argument("--model", required=True, help="Catalog model id (e.g., chatterbox-multilingual-pt-br).")
    parser.add_argument("--language", required=True, help="BCP-47 language tag (e.g., pt-BR, en, es-MX).")
    args = parser.parse_args(argv)
    res = check_language_support(args.model, args.language)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("supported") else 1


if __name__ == "__main__":
    raise SystemExit(main())
