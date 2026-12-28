#!/usr/bin/env python3
"""Safe SHA-256 backup & rollback guard — never silently overwrite working code.

Prerequisites:
    - Python 3.9+ standard library only.
    - Write permission to the chosen backup or target directory.

Safety guarantees:
    - Computes SHA-256 hashes for every archived file and the final ZIP.
    - Rollback defaults to ``dry_run=True`` and verifies archive SHA-256 before
      restoring any file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

IGNORED_PARTS = {"__pycache__", ".git", ".venv", "venv"}


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def create_verified_backup(source_dir: Path, backup_dir: Path, label: str = "backup") -> Dict[str, Any]:
    """Create a ZIP backup of ``source_dir`` plus a SHA-256 manifest JSON."""
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    zip_path = backup_dir / f"{source_dir.name}-{label}-{ts}.zip"
    file_hashes: Dict[str, str] = {}

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(source_dir.rglob("*")):
            if not item.is_file():
                continue
            rel = item.relative_to(source_dir)
            if any(p in IGNORED_PARTS for p in rel.parts) or item.suffix == ".pyc":
                continue
            arcname = f"{source_dir.name}/{rel.as_posix()}"
            zf.write(item, arcname=arcname)
            file_hashes[arcname] = sha256_file(item)

    archive_sha = sha256_file(zip_path)
    manifest_path = zip_path.with_suffix(".manifest.json")
    manifest = {
        "created_at_utc": ts,
        "source_dir": str(source_dir.resolve()),
        "archive_path": str(zip_path.resolve()),
        "archive_sha256": archive_sha,
        "file_count": len(file_hashes),
        "files_sha256": file_hashes,
        "manifest_path": str(manifest_path.resolve()),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def verify_backup(manifest_path: Path) -> bool:
    """Verify that the backup archive exists and matches its recorded SHA-256."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    zip_path = Path(manifest["archive_path"])
    if not zip_path.is_file():
        return False
    return sha256_file(zip_path) == manifest["archive_sha256"]


def list_backups(backup_dir: Path) -> List[Dict[str, Any]]:
    """List backup manifests in ``backup_dir`` with live SHA-256 verification status."""
    if not backup_dir.is_dir():
        return []
    entries: List[Dict[str, Any]] = []
    for mp in sorted(backup_dir.glob("*.manifest.json"), reverse=True):
        try:
            data = json.loads(mp.read_text(encoding="utf-8"))
            entries.append(
                {
                    "manifest_path": str(mp.resolve()),
                    "archive_path": data.get("archive_path"),
                    "created_at_utc": data.get("created_at_utc"),
                    "file_count": data.get("file_count"),
                    "archive_sha256": data.get("archive_sha256"),
                    "sha256_valid": verify_backup(mp),
                }
            )
        except (OSError, json.JSONDecodeError) as exc:
            entries.append({"manifest_path": str(mp.resolve()), "sha256_valid": False, "error": str(exc)})
    return entries


def rollback_from_backup(
    manifest_path: Path,
    target_dir: Path,
    dry_run: bool = True,
) -> Dict[str, Any]:
    """Safely restore a verified backup archive into ``target_dir``.

    Defaults to ``dry_run=True`` so nothing is overwritten without explicit confirmation.
    """
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    if not verify_backup(manifest_path):
        return {
            "status": "FAIL",
            "reason": "SHA-256 verification failed or backup archive is missing. Rollback aborted.",
            "dry_run": dry_run,
        }

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    zip_path = Path(manifest["archive_path"])
    restored: List[str] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        members = zf.namelist()
        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
            resolved_target = target_dir.resolve()
            for member in members:
                if member.endswith("/"):
                    continue
                parts = Path(member).parts
                rel = Path(*parts[1:]) if len(parts) > 1 else Path(member)
                dest = (target_dir / rel).resolve()
                if not str(dest).startswith(str(resolved_target)):
                    raise ValueError(f"Unsafe path in archive: {member}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(zf.read(member))
                restored.append(rel.as_posix())
        else:
            for member in members:
                if member.endswith("/"):
                    continue
                parts = Path(member).parts
                rel = Path(*parts[1:]) if len(parts) > 1 else Path(member)
                restored.append(rel.as_posix())

    return {
        "status": "PASS",
        "dry_run": dry_run,
        "manifest_path": str(manifest_path.resolve()),
        "target_dir": str(target_dir.resolve()),
        "file_count": len(restored),
        "files": restored,
        "note": "Dry run only — pass dry_run=False / --execute to write files." if dry_run else "Rollback completed.",
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Create, verify, list, or rollback a SHA-256 backup.")
    parser.add_argument("source_dir", type=Path, nargs="?", default=None)
    parser.add_argument("--backup-dir", type=Path, default=Path("backups"))
    parser.add_argument("--label", default="pre-update")
    parser.add_argument("--list", action="store_true", help="List backups in --backup-dir.")
    parser.add_argument("--verify", type=Path, default=None, help="Verify a manifest JSON file.")
    parser.add_argument("--rollback", type=Path, default=None, help="Manifest JSON to rollback from.")
    parser.add_argument("--target-dir", type=Path, default=None, help="Destination directory for rollback.")
    parser.add_argument("--execute", action="store_true", help="Actually overwrite files during --rollback.")
    args = parser.parse_args(argv)

    if args.list:
        print(json.dumps(list_backups(args.backup_dir), indent=2, ensure_ascii=False))
        return 0
    if args.verify:
        ok = verify_backup(args.verify)
        print(json.dumps({"manifest": str(args.verify), "sha256_valid": ok}, indent=2))
        return 0 if ok else 1
    if args.rollback:
        if not args.target_dir:
            parser.error("--rollback requires --target-dir")
        res = rollback_from_backup(args.rollback, args.target_dir, dry_run=not args.execute)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "PASS" else 1
    if not args.source_dir:
        parser.error("source_dir is required when creating a backup")
    manifest = create_verified_backup(args.source_dir, args.backup_dir, label=args.label)
    print(
        json.dumps(
            {
                "archive_path": manifest["archive_path"],
                "manifest_path": manifest["manifest_path"],
                "archive_sha256": manifest["archive_sha256"],
                "file_count": manifest["file_count"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
