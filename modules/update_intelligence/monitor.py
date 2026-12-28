#!/usr/bin/env python3
"""Live Update Monitor for Chatterbox Next v3.1 (offline-first, non-destructive).

Prerequisites:
    - Python 3.9+ standard library only.
    - Optional live internet access when passing ``--online``.

Inputs:
    - ``current_version`` / ``target_version`` strings (semver or label).
    - Optional dependency maps and API symbol maps for diff analysis.

Outputs:
    - Structured compatibility report with risk rating, breaking changes,
      API/dependency deltas, approval-required action flags, and backup advice.

Error handling & safety:
    - Never replaces files automatically.
    - On-demand checks only: continuous background monitoring requires
      external scheduling infrastructure.
    - Network errors return ``status="BLOCKED"`` without fabricating results.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HISTORY_FILE = Path(__file__).resolve().parent / "version_history.json"


def parse_semver(version: str) -> Optional[Tuple[int, int, int]]:
    """Parse a semantic version string (e.g. 'v0.1.7' -> (0, 1, 7))."""
    m = re.match(r"^\s*v?(\d+)\.(\d+)\.(\d+)", version or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def diff_dependency_maps(old_deps: Dict[str, str], new_deps: Dict[str, str]) -> Dict[str, Any]:
    """Compare two dependency dictionaries and return added, removed, and changed items."""
    added = {k: new_deps[k] for k in sorted(set(new_deps) - set(old_deps))}
    removed = {k: old_deps[k] for k in sorted(set(old_deps) - set(new_deps))}
    changed = {
        k: {"from": old_deps[k], "to": new_deps[k]}
        for k in sorted(set(old_deps) & set(new_deps))
        if old_deps[k] != new_deps[k]
    }
    return {"added": added, "removed": removed, "changed": changed}


def detect_api_changes(old_apis: Dict[str, str], new_apis: Dict[str, str]) -> Dict[str, Any]:
    """Compare exported API symbol->signature maps to detect removed or modified APIs."""
    removed = {k: old_apis[k] for k in sorted(set(old_apis) - set(new_apis))}
    added = {k: new_apis[k] for k in sorted(set(new_apis) - set(old_apis))}
    modified = {
        k: {"from": old_apis[k], "to": new_apis[k]}
        for k in sorted(set(old_apis) & set(new_apis))
        if old_apis[k] != new_apis[k]
    }
    breaking = bool(removed or modified)
    return {
        "added": added,
        "removed": removed,
        "modified": modified,
        "has_breaking_api_changes": breaking,
    }


def _fetch_json(url: str, timeout: float = 8.0) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "chatterbox-next-skill/3.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def probe_live_updates(
    repo: str = "resemble-ai/chatterbox",
    pypi_package: str = "chatterbox-tts",
    timeout: float = 8.0,
) -> Dict[str, Any]:
    """Check GitHub Releases, Tags, Commits, and PyPI on demand (read-only)."""
    endpoints = {
        "github_releases": f"https://api.github.com/repos/{repo}/releases?per_page=10",
        "github_tags": f"https://api.github.com/repos/{repo}/tags?per_page=10",
        "github_commits": f"https://api.github.com/repos/{repo}/commits?per_page=5",
        "pypi_package": f"https://pypi.org/pypi/{pypi_package}/json",
    }
    results: Dict[str, Any] = {}
    for key, url in endpoints.items():
        try:
            payload = _fetch_json(url, timeout=timeout)
            if key == "github_releases" and isinstance(payload, list):
                results[key] = {
                    "status": "PASS",
                    "url": url,
                    "count": len(payload),
                    "latest": [
                        {"tag": r.get("tag_name"), "published_at": r.get("published_at"), "name": r.get("name")}
                        for r in payload[:5]
                        if isinstance(r, dict)
                    ],
                }
            elif key == "github_tags" and isinstance(payload, list):
                results[key] = {
                    "status": "PASS",
                    "url": url,
                    "count": len(payload),
                    "tags": [t.get("name") for t in payload[:10] if isinstance(t, dict)],
                }
            elif key == "github_commits" and isinstance(payload, list):
                results[key] = {
                    "status": "PASS",
                    "url": url,
                    "latest": [
                        {
                            "sha": (c.get("sha") or "")[:12],
                            "date": ((c.get("commit") or {}).get("author") or {}).get("date"),
                            "message": (((c.get("commit") or {}).get("message") or "").splitlines() or [""])[0],
                        }
                        for c in payload[:5]
                        if isinstance(c, dict)
                    ],
                }
            elif key == "pypi_package" and isinstance(payload, dict):
                info = payload.get("info", {})
                results[key] = {
                    "status": "PASS",
                    "url": url,
                    "latest_version": info.get("version"),
                    "requires_python": info.get("requires_python"),
                }
            else:
                results[key] = {"status": "UNVERIFIED", "url": url, "reason": "Unexpected payload shape."}
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            results[key] = {"status": "BLOCKED", "url": url, "error": str(exc)}
    return results


def compare_changelogs(
    current_version: str,
    target_version: str,
    history: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Compare installed version against target version using local history timeline."""
    hist = history or json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    cur_t = parse_semver(current_version)
    tgt_t = parse_semver(target_version)

    upgrade_available = False
    if cur_t and tgt_t:
        upgrade_available = tgt_t > cur_t

    breaking_notes: List[str] = []
    highlights: List[str] = []
    for entry in hist.get("timeline", []):
        if entry.get("version") == "0.1.2" and current_version.startswith("0.1.2"):
            continue
        highlights.extend(entry.get("highlights", []))
        breaking_notes.extend(entry.get("breaking_changes", []))

    risk = "HIGH" if breaking_notes else ("MEDIUM" if upgrade_available else "LOW")
    return {
        "current_version": current_version,
        "target_version": target_version,
        "upgrade_available": upgrade_available,
        "risk_level": risk,
        "highlights_count": len(highlights),
        "highlights": highlights,
        "breaking_changes": breaking_notes,
        "recommendation": (
            "Create a verified SHA-256 backup via backup_guard.py, test in an isolated venv, "
            "and compare checkpoints before overwriting any working installation."
            if (upgrade_available or breaking_notes)
            else "Current version matches target; keep monitoring pinned revisions."
        ),
        "external_access_required_for_live_check": True,
        "background_monitoring_note": "On-demand checks only; continuous monitoring requires external scheduling.",
    }


def generate_compatibility_report(
    current_version: str,
    target_version: str,
    old_deps: Optional[Dict[str, str]] = None,
    new_deps: Optional[Dict[str, str]] = None,
    old_apis: Optional[Dict[str, str]] = None,
    new_apis: Optional[Dict[str, str]] = None,
    online: bool = False,
) -> Dict[str, Any]:
    """Generate a full compatibility & approval-gate report."""
    base = compare_changelogs(current_version, target_version)
    dep_diff = diff_dependency_maps(old_deps, new_deps) if (old_deps is not None and new_deps is not None) else None
    api_diff = detect_api_changes(old_apis, new_apis) if (old_apis is not None and new_apis is not None) else None

    approvals_required: List[str] = []
    if base["breaking_changes"]:
        approvals_required.append("structural_or_breaking_changes")
    if dep_diff and dep_diff["removed"]:
        approvals_required.append("dependency_removals")
    if api_diff and api_diff["has_breaking_api_changes"]:
        approvals_required.append("api_signature_changes")
    if base["upgrade_available"]:
        approvals_required.append("model_or_package_upgrade")

    risk = base["risk_level"]
    if (dep_diff and dep_diff["removed"]) or (api_diff and api_diff["has_breaking_api_changes"]):
        risk = "HIGH"

    return {
        **base,
        "risk_level": risk,
        "dependency_diff": dep_diff,
        "api_diff": api_diff,
        "approval_required_before_applying": bool(approvals_required),
        "approval_reasons": approvals_required,
        "live_probe": (
            probe_live_updates()
            if online
            else {"status": "BLOCKED", "reason": "Offline mode (pass --online to query GitHub/PyPI on demand)."}
        ),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Chatterbox Next v3.1 Live Update Monitor.")
    parser.add_argument("--current", default="0.1.2", help="Current installed chatterbox-tts version.")
    parser.add_argument("--target", default="0.1.7", help="Target version to compare against.")
    parser.add_argument("--old-deps", type=Path, default=None, help="Optional JSON file mapping old dependency pins.")
    parser.add_argument("--new-deps", type=Path, default=None, help="Optional JSON file mapping new dependency pins.")
    parser.add_argument("--online", action="store_true", help="Attempt read-only live checks on GitHub/PyPI.")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    old_deps = json.loads(args.old_deps.read_text(encoding="utf-8")) if args.old_deps else None
    new_deps = json.loads(args.new_deps.read_text(encoding="utf-8")) if args.new_deps else None
    report = generate_compatibility_report(
        current_version=args.current,
        target_version=args.target,
        old_deps=old_deps,
        new_deps=new_deps,
        online=args.online,
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json or not args.out:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
