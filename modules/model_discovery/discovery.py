#!/usr/bin/env python3
"""Live Model Discovery Engine for Chatterbox Next v3.1.

Prerequisites:
    - Python 3.9+ standard library only (zero external dependencies).
    - Optional live internet access when passing ``--online``.

Inputs:
    - Local catalog (``modules/model_discovery/catalog.json``).
    - Optional filters: language (BCP-47), origin, category, task.
    - Optional pair of model IDs for side-by-side comparison.

Outputs:
    - Structured JSON or human-readable summary with provenance, confidence
      level, maintenance status, and explicit official/community/experimental/
      deprecated classification.

Error handling:
    - Offline-safe by default; network failures return ``status="BLOCKED"``
      with the concrete error string and never fabricate online metadata.
    - Unknown model names always return ``compatibility_status="UNVERIFIED"``.
    - Never simulates background monitoring: online discovery runs strictly
      on demand.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_CATALOG = Path(__file__).resolve().parent / "catalog.json"

LIVE_ENDPOINTS = {
    "pypi_chatterbox_tts": "https://pypi.org/pypi/chatterbox-tts/json",
    "github_resemble_chatterbox": "https://api.github.com/repos/resemble-ai/chatterbox",
    "github_resemble_releases": "https://api.github.com/repos/resemble-ai/chatterbox/releases?per_page=10",
    "github_resemble_tags": "https://api.github.com/repos/resemble-ai/chatterbox/tags?per_page=10",
    "hf_resemble_models": "https://huggingface.co/api/models?author=ResembleAI&search=chatterbox&limit=25",
}


def load_catalog(path: Path = DEFAULT_CATALOG) -> Dict[str, Any]:
    """Load the JSON model catalog from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def get_model_by_id(model_id: str, catalog: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """Find a catalog entry by exact ID or repository (case-insensitive)."""
    cat = catalog or load_catalog()
    target = model_id.strip().lower()
    for entry in cat.get("models", []):
        if target in {entry.get("id", "").lower(), entry.get("repository", "").lower()}:
            return entry
    return None


def filter_models(
    catalog: Dict[str, Any],
    language: Optional[str] = None,
    origin: Optional[str] = None,
    task: Optional[str] = None,
    category: Optional[str] = None,
    include_incompatible: bool = True,
) -> List[Dict[str, Any]]:
    """Filter catalog entries by language, origin, task, category, and compatibility."""
    results: List[Dict[str, Any]] = []
    for entry in catalog.get("models", []):
        if origin and entry.get("origin") != origin:
            continue
        if category and entry.get("category") != category:
            continue
        if task and task not in (entry.get("tasks") or []):
            continue
        if (
            not include_incompatible
            and entry.get("compatibility_status") == "incompatible_architecture_separate_adapter_required"
        ):
            continue
        if language:
            langs = entry.get("languages") or []
            norm_lang = language.lower()
            exact = any(l.lower() == norm_lang for l in langs)
            base_match = any(l.lower() == norm_lang.split("-")[0] for l in langs)
            if not (exact or (base_match and not entry.get("dialect_specific", False))):
                continue
        results.append(entry)
    return results


def assess_name_only_risk(model_name: str, verified_catalog: Dict[str, Any]) -> Dict[str, Any]:
    """Never treat a name containing 'chatterbox' as proof of compatibility."""
    lower = model_name.lower()
    for entry in verified_catalog.get("models", []):
        if lower in {entry["id"].lower(), entry["repository"].lower(), entry["name"].lower()}:
            return {
                "query": model_name,
                "known_in_catalog": True,
                "origin": entry["origin"],
                "category": entry.get("category"),
                "status": entry["status"],
                "license": entry["license"],
                "confidence_level": entry.get("confidence_level", "unverified"),
                "compatibility_status": entry["compatibility_status"],
            }
    return {
        "query": model_name,
        "known_in_catalog": False,
        "compatibility_status": "UNVERIFIED",
        "confidence_level": "none",
        "reason": (
            "Name alone never proves compatibility. Verify architecture, tokenizer/S3 vocab, "
            "tensor shapes, sample rate, license, and provenance."
        ),
    }


def compare_models(
    model_id_a: str,
    model_id_b: str,
    catalog: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Produce a structured side-by-side comparison of two catalog entries."""
    cat = catalog or load_catalog()
    a = get_model_by_id(model_id_a, cat)
    b = get_model_by_id(model_id_b, cat)
    if a is None or b is None:
        missing = [mid for mid, obj in ((model_id_a, a), (model_id_b, b)) if obj is None]
        return {
            "status": "FAIL",
            "error": f"Model(s) not found in catalog: {missing}",
            "note": "Use an exact catalog ID or repository name.",
        }

    compared_fields = [
        "origin",
        "category",
        "status",
        "maintenance_status",
        "version",
        "last_updated",
        "params",
        "tasks",
        "languages",
        "dialect_specific",
        "license",
        "watermark",
        "min_hardware",
        "dependencies",
        "confidence_level",
        "compatibility_status",
    ]
    rows: List[Dict[str, Any]] = []
    differences: List[str] = []
    for field in compared_fields:
        va = a.get(field)
        vb = b.get(field)
        same = va == vb
        if not same:
            differences.append(field)
        rows.append({"field": field, "a": va, "b": vb, "same": same})

    return {
        "status": "PASS",
        "model_a": {"id": a["id"], "name": a.get("name"), "source_url": a.get("source_url")},
        "model_b": {"id": b["id"], "name": b.get("name"), "source_url": b.get("source_url")},
        "differences_count": len(differences),
        "differing_fields": differences,
        "comparison": rows,
        "note": "Metadata comparison from local catalog; verify runtime compatibility before switching models.",
    }


def detect_unmaintained(
    catalog: Optional[Dict[str, Any]] = None,
    reference_date: Optional[dt.date] = None,
    stale_days: int = 180,
) -> Dict[str, Any]:
    """Identify archived, deprecated, or apparently stale models."""
    cat = catalog or load_catalog()
    ref = reference_date or dt.date.today()
    flagged: List[Dict[str, Any]] = []
    unverified_dates: List[str] = []

    for entry in cat.get("models", []):
        status = entry.get("status", "")
        maint = entry.get("maintenance_status", "")
        raw_date = str(entry.get("last_updated") or "")
        reasons: List[str] = []

        if status in {"archived_research", "deprecated"} or maint in {"archived_research", "deprecated"}:
            reasons.append(f"marked_{status or maint}")

        parsed_date: Optional[dt.date] = None
        if len(raw_date) >= 10:
            try:
                parsed_date = dt.date.fromisoformat(raw_date[:10])
            except ValueError:
                parsed_date = None
        elif len(raw_date) == 7:
            try:
                y, m = raw_date.split("-")
                parsed_date = dt.date(int(y), int(m), 1)
            except ValueError:
                parsed_date = None

        age_days: Optional[int] = None
        if parsed_date is not None:
            age_days = (ref - parsed_date).days
            if age_days >= stale_days:
                reasons.append(f"last_updated_{age_days}_days_ago")
        else:
            unverified_dates.append(entry["id"])

        if reasons:
            flagged.append(
                {
                    "id": entry["id"],
                    "origin": entry.get("origin"),
                    "category": entry.get("category"),
                    "last_updated": raw_date or "unverified",
                    "age_days_estimate": age_days,
                    "reasons": reasons,
                }
            )

    return {
        "reference_date": ref.isoformat(),
        "stale_threshold_days": stale_days,
        "flagged_count": len(flagged),
        "flagged_models": flagged,
        "unverified_date_models": unverified_dates,
    }


def _fetch_json(url: str, timeout: float = 8.0) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "chatterbox-next-skill/3.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def probe_online_sources(timeout: float = 8.0) -> Dict[str, Any]:
    """Attempt read-only on-demand metadata checks. Never sends tokens or local data."""
    report: Dict[str, Any] = {}
    for key, url in LIVE_ENDPOINTS.items():
        try:
            payload = _fetch_json(url, timeout=timeout)
            if key == "pypi_chatterbox_tts":
                info = payload.get("info", {})
                report[key] = {
                    "status": "PASS",
                    "url": url,
                    "latest_version": info.get("version"),
                    "requires_python": info.get("requires_python"),
                    "license": info.get("license"),
                }
            elif key == "github_resemble_chatterbox":
                report[key] = {
                    "status": "PASS",
                    "url": url,
                    "archived": payload.get("archived"),
                    "default_branch": payload.get("default_branch"),
                    "pushed_at": payload.get("pushed_at"),
                    "license": (payload.get("license") or {}).get("spdx_id"),
                }
            elif key == "github_resemble_releases":
                rels = [
                    {"tag": r.get("tag_name"), "published_at": r.get("published_at")}
                    for r in payload
                    if isinstance(r, dict)
                ] if isinstance(payload, list) else []
                report[key] = {"status": "PASS", "url": url, "release_count": len(rels), "releases": rels[:10]}
            elif key == "github_resemble_tags":
                tags = [t.get("name") for t in payload if isinstance(t, dict)] if isinstance(payload, list) else []
                report[key] = {"status": "PASS", "url": url, "tag_count": len(tags), "tags": tags[:10]}
            elif key == "hf_resemble_models":
                ids = [item.get("id") for item in payload if isinstance(item, dict)] if isinstance(payload, list) else []
                report[key] = {"status": "PASS", "url": url, "model_count": len(ids), "models": ids[:25]}
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            report[key] = {"status": "BLOCKED", "error": str(exc), "url": url}
    return report


def build_discovery_report(
    language: Optional[str] = None,
    origin: Optional[str] = None,
    task: Optional[str] = None,
    category: Optional[str] = None,
    online: bool = False,
) -> Dict[str, Any]:
    """Build a discovery report with origin, category, maintenance, and provenance counts."""
    catalog = load_catalog()
    matched = filter_models(catalog, language=language, origin=origin, task=task, category=category)
    return {
        "catalog_version": catalog.get("catalog_version"),
        "snapshot_date": catalog.get("snapshot_date"),
        "upstream_notice": catalog.get("upstream_notice"),
        "filters": {"language": language, "origin": origin, "task": task, "category": category},
        "total_catalog_entries": len(catalog.get("models", [])),
        "matched_count": len(matched),
        "official_count": sum(1 for m in matched if m.get("origin") == "official"),
        "community_count": sum(1 for m in matched if m.get("origin") == "community"),
        "experimental_count": sum(1 for m in matched if m.get("category") == "experimental"),
        "archived_or_deprecated_count": sum(
            1 for m in matched if m.get("status") in {"archived_research", "deprecated"} or m.get("category") == "deprecated"
        ),
        "models": matched,
        "online_probe": (
            probe_online_sources()
            if online
            else {"status": "BLOCKED", "reason": "Offline mode (pass --online to query official APIs on demand)."}
        ),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Chatterbox Next v3.1 Live Model Discovery Engine.")
    parser.add_argument("--language", default=None, help="Filter by BCP-47 language tag (e.g., pt-BR, en, es).")
    parser.add_argument("--origin", default=None, choices=("official", "official_sibling", "community"))
    parser.add_argument("--category", default=None, choices=("official", "community", "experimental", "deprecated"))
    parser.add_argument("--task", default=None, choices=("tts", "vc"))
    parser.add_argument("--check-name", default=None, help="Check a candidate repo/model name strictly.")
    parser.add_argument("--compare", nargs=2, metavar=("MODEL_A", "MODEL_B"), help="Compare two catalog model IDs.")
    parser.add_argument("--stale-report", action="store_true", help="Report archived, deprecated, or stale models.")
    parser.add_argument("--online", action="store_true", help="Attempt read-only live queries to PyPI/GitHub/HF.")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output path.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    args = parser.parse_args(argv)

    catalog = load_catalog()
    if args.check_name:
        res = assess_name_only_risk(args.check_name, catalog)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("known_in_catalog") else 1

    if args.compare:
        res = compare_models(args.compare[0], args.compare[1], catalog)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "PASS" else 1

    if args.stale_report:
        res = detect_unmaintained(catalog)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    report = build_discovery_report(
        language=args.language,
        origin=args.origin,
        task=args.task,
        category=args.category,
        online=args.online,
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json or not args.out:
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(
                f"Catalog v{report['catalog_version']} (snapshot {report['snapshot_date']}): "
                f"{report['matched_count']}/{report['total_catalog_entries']} matched"
            )
            for m in report["models"]:
                print(
                    f"  - [{m['origin']} | {m.get('category', 'unknown')} | {m['status']} | "
                    f"{m['license']} | conf={m.get('confidence_level', 'unverified')}] "
                    f"{m['id']} -> {m['repository']} ({m['compatibility_status']})"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
