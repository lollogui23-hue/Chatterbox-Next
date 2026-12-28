#!/usr/bin/env python3
"""Creator Lab 2.0 manifest validator, cache key builder & project organizer."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VALID_TEMPLATES = {"game_dialogue", "narration", "short_video", "multi_speaker", "dubbing", "voice_conversion"}
VALID_CONSENT = {"self_owned", "authorized", "unknown", "denied"}
ALLOWED_CONSENT = {"self_owned", "authorized"}
VALID_TASKS = {"tts", "vc"}
VALID_STATUS = {"pending", "running", "done", "failed", "skipped"}
VALID_TIMING = {"none", "measured", "estimated"}
INLINE_TAG_RE = re.compile(r"\[(laugh|chuckle|cough|sigh|whisper|gasp|groan|snicker|yawn)\]", re.IGNORECASE)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def compute_segment_cache_key(segment: Dict[str, Any], backend_cfg: Dict[str, Any], lexicon_hash: Optional[str] = None) -> str:
    payload = {
        "backend_id": segment.get("backend_id"),
        "model_id": backend_cfg.get("model_id"),
        "model_revision": backend_cfg.get("model_revision"),
        "task": segment.get("task"),
        "language": segment.get("language"),
        "text": segment.get("text"),
        "speaker_id": segment.get("speaker_id"),
        "generation_settings": segment.get("generation_settings") or {},
        "seed": segment.get("seed"),
        "lexicon_hash": lexicon_hash,
    }
    canon = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def organize_by_scene_and_speaker(manifest: Dict[str, Any]) -> Dict[str, Any]:
    scenes: Dict[str, List[str]] = {}
    speakers: Dict[str, List[str]] = {}
    for seg in manifest.get("segments") or []:
        sid = seg.get("id", "<missing>")
        scenes.setdefault(seg.get("scene_id") or "default", []).append(sid)
        speakers.setdefault(seg.get("speaker_id") or "unknown", []).append(sid)
    return {"scenes": scenes, "speakers": speakers, "total_segments": len(manifest.get("segments") or [])}


def validate_manifest(data: Dict[str, Any], today: Optional[dt.date] = None) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    ref_date = today or dt.date.today()

    if not isinstance(data, dict):
        return ["Manifest root must be a JSON object."], []

    for req in ("schema_version", "project_id", "title", "default_language", "template", "speakers", "segments"):
        if req not in data:
            errors.append(f"Missing required field: '{req}'.")

    template = data.get("template")
    if template not in VALID_TEMPLATES:
        errors.append(f"Invalid template '{template}'.")
    if data.get("watermark_required") is False:
        warnings.append("watermark_required is false; verify synthetic disclosure / EU AI Act Art. 50 obligations.")

    backends: Dict[str, Dict[str, Any]] = data.get("backends") or {}
    speakers_by_id: Dict[str, Dict[str, Any]] = {}
    for idx, spk in enumerate(data.get("speakers") or []):
        sid = spk.get("id")
        if not sid:
            errors.append(f"speakers[{idx}] missing 'id'.")
            continue
        if sid in speakers_by_id:
            errors.append(f"Duplicate speaker id: '{sid}'.")
        speakers_by_id[sid] = spk

        consent = spk.get("consent") or {}
        st = consent.get("status")
        if st not in VALID_CONSENT:
            errors.append(f"Speaker '{sid}': invalid consent.status '{st}'.")
        elif st not in ALLOWED_CONSENT:
            errors.append(f"Speaker '{sid}': unauthorized voice consent.status '{st}'.")
        for f in ("holder", "scope", "recorded_at"):
            if not consent.get(f):
                errors.append(f"Speaker '{sid}': missing consent.{f}.")
        exp = consent.get("expires_at")
        if exp:
            if not DATE_RE.match(str(exp)):
                errors.append(f"Speaker '{sid}': invalid consent.expires_at format '{exp}'.")
            else:
                try:
                    if dt.date.fromisoformat(exp) < ref_date:
                        errors.append(f"Speaker '{sid}': voice consent expired on {exp}.")
                except ValueError:
                    errors.append(f"Speaker '{sid}': invalid date consent.expires_at '{exp}'.")

    seen = set()
    est_count = 0
    for idx, seg in enumerate(data.get("segments") or []):
        seg_id = seg.get("id")
        label = f"segment '{seg_id}'" if seg_id else f"segments[{idx}]"
        if not seg_id:
            errors.append(f"{label}: missing 'id'.")
        elif seg_id in seen:
            errors.append(f"{label}: duplicate id.")
        else:
            seen.add(seg_id)

        spk_id = seg.get("speaker_id")
        if spk_id not in speakers_by_id:
            errors.append(f"{label}: unknown speaker_id '{spk_id}'.")
        task = seg.get("task")
        if task not in VALID_TASKS:
            errors.append(f"{label}: invalid task '{task}'.")
        if seg.get("status") not in VALID_STATUS:
            errors.append(f"{label}: invalid status '{seg.get('status')}'.")
        lang = seg.get("language")
        text = seg.get("text", "")
        if not lang:
            errors.append(f"{label}: missing 'language'.")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{label}: empty text.")

        backend_id = seg.get("backend_id") or (
            speakers_by_id[spk_id].get("default_backend_id") if spk_id in speakers_by_id else None
        )
        if backends:
            if not backend_id or backend_id not in backends:
                errors.append(f"{label}: unknown or missing backend_id '{backend_id}'.")
            else:
                bcfg = backends[backend_id]
                if lang and lang not in (bcfg.get("supported_languages") or []):
                    errors.append(f"{label}: backend '{backend_id}' does not support language '{lang}'.")
                if task and task not in (bcfg.get("tasks") or []):
                    errors.append(f"{label}: backend '{backend_id}' does not support task '{task}'.")
                if isinstance(text, str) and INLINE_TAG_RE.search(text) and not bcfg.get("supports_paralinguistic_tags", False):
                    errors.append(f"{label}: inline tag used on backend '{backend_id}' without supports_paralinguistic_tags=true.")

        if template in {"dubbing", "voice_conversion"} and seg.get("source_rights_confirmed") is not True:
            errors.append(f"{label}: template '{template}' requires source_rights_confirmed=true.")

        timing = seg.get("timing")
        if timing is not None:
            ts = timing.get("timing_source")
            if ts not in VALID_TIMING:
                errors.append(f"{label}: invalid timing_source '{ts}'.")
            elif ts == "estimated":
                est_count += 1
            s_ms, e_ms = timing.get("target_start_ms"), timing.get("target_end_ms")
            if s_ms is not None and e_ms is not None and e_ms < s_ms:
                errors.append(f"{label}: target_end_ms < target_start_ms.")

    if est_count:
        warnings.append(f"{est_count} segment(s) use estimated timing; label exports/subtitles explicitly.")
    return errors, warnings


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Creator Lab 2.0 project manifest.")
    parser.add_argument("manifest_path", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    data = json.loads(args.manifest_path.read_text(encoding="utf-8"))
    errors, warnings = validate_manifest(data)
    summary = organize_by_scene_and_speaker(data)
    out = {"valid": not errors, "errors": errors, "warnings": warnings, "summary": summary}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
