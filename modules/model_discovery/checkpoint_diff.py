#!/usr/bin/env python3
"""Safe checkpoint tensor key/shape comparator (.safetensors stdlib + opt-in torch weights_only)."""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

MAX_SAFETENSORS_HEADER = 100 * 1024 * 1024


def read_safetensors_meta(path: Path) -> Dict[str, Dict[str, Any]]:
    with path.open("rb") as f:
        raw_len = f.read(8)
        if len(raw_len) != 8:
            raise ValueError(f"Invalid safetensors file (too short): {path}")
        (header_len,) = struct.unpack("<Q", raw_len)
        if header_len <= 0 or header_len > MAX_SAFETENSORS_HEADER:
            raise ValueError(f"Suspicious safetensors header length ({header_len}) in {path}")
        header_bytes = f.read(header_len)
        if len(header_bytes) != header_len:
            raise ValueError(f"Truncated safetensors header in {path}")
    header = json.loads(header_bytes.decode("utf-8"))
    return {
        k: {"dtype": v.get("dtype"), "shape": list(v.get("shape", []))}
        for k, v in header.items()
        if k != "__metadata__"
    }


def read_torch_meta(path: Path) -> Dict[str, Dict[str, Any]]:
    try:
        import torch  # type: ignore
    except ImportError as exc:
        raise RuntimeError("PyTorch not installed; inspect as .safetensors or run inside Chatterbox venv.") from exc
    obj = torch.load(str(path), map_location="cpu", weights_only=True)
    if isinstance(obj, dict) and isinstance(obj.get("state_dict"), dict):
        obj = obj["state_dict"]
    if not isinstance(obj, dict):
        raise ValueError(f"Object in {path} is not a state dict mapping.")
    return {
        str(k): {"dtype": str(v.dtype), "shape": list(v.shape)}
        for k, v in obj.items()
        if hasattr(v, "shape") and hasattr(v, "dtype")
    }


def read_checkpoint_meta(path: Path, allow_torch: bool = False) -> Dict[str, Dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix == ".safetensors":
        return read_safetensors_meta(path)
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return {k: {"dtype": v.get("dtype"), "shape": list(v.get("shape", []))} for k, v in data.items()}
    if suffix in {".pt", ".pth", ".bin"}:
        if not allow_torch:
            raise ValueError(
                f"Refusing to load pickle/PyTorch file '{path}' without --allow-torch (uses weights_only=True)."
            )
        return read_torch_meta(path)
    raise ValueError(f"Unsupported checkpoint format: {path}")


def compare_metadata(ref_meta: Dict[str, Dict[str, Any]], cand_meta: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    ref_keys, cand_keys = set(ref_meta), set(cand_meta)
    common = sorted(ref_keys & cand_keys)
    missing = sorted(ref_keys - cand_keys)
    unexpected = sorted(cand_keys - ref_keys)
    shape_mismatches: List[Dict[str, Any]] = []
    dtype_mismatches: List[Dict[str, Any]] = []
    for key in common:
        if ref_meta[key].get("shape") != cand_meta[key].get("shape"):
            shape_mismatches.append(
                {"key": key, "reference_shape": ref_meta[key].get("shape"), "candidate_shape": cand_meta[key].get("shape")}
            )
        rd, cd = ref_meta[key].get("dtype"), cand_meta[key].get("dtype")
        if rd and cd and rd != cd:
            dtype_mismatches.append({"key": key, "reference_dtype": rd, "candidate_dtype": cd})
    strict = not missing and not unexpected and not shape_mismatches
    return {
        "compatible_strict": strict,
        "reference_key_count": len(ref_keys),
        "candidate_key_count": len(cand_keys),
        "matched_key_count": len(common) - len(shape_mismatches),
        "missing_in_candidate": missing,
        "unexpected_in_candidate": unexpected,
        "shape_mismatches": shape_mismatches,
        "dtype_mismatches": dtype_mismatches,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Compare tensor keys and shapes between two checkpoints safely.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--allow-torch", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        diff = compare_metadata(
            read_checkpoint_meta(args.reference, allow_torch=args.allow_torch),
            read_checkpoint_meta(args.candidate, allow_torch=args.allow_torch),
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(diff, indent=2, ensure_ascii=False))
    else:
        print("Status:", "COMPATIBLE (strict)" if diff["compatible_strict"] else "INCOMPATIBLE")
        print(f"Keys: ref={diff['reference_key_count']} cand={diff['candidate_key_count']} matched={diff['matched_key_count']}")
    return 0 if diff["compatible_strict"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
