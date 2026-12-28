#!/usr/bin/env python3
"""Audio Quality Lab — objective PCM WAV signal analyzer & A/B comparator.

Uses Python stdlib (`wave`, `struct`, `math`). Reports ONLY measurable signal
properties — never fabricates subjective MOS/naturalness scores.
"""

from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def _read_pcm_wav_mono_float(path: Path) -> Tuple[List[float], int, int, int]:
    """Read 16-bit or 24-bit or 8-bit or 32-bit PCM WAV into normalized [-1, 1] mono samples."""
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)

    if channels <= 0 or sr <= 0:
        raise ValueError(f"Invalid WAV header in {path}: channels={channels}, sr={sr}")

    samples_interleaved: List[float] = []
    if sampwidth == 1:
        samples_interleaved = [(b - 128) / 128.0 for b in raw]
    elif sampwidth == 2:
        count = len(raw) // 2
        vals = struct.unpack(f"<{count}h", raw[: count * 2])
        samples_interleaved = [v / 32768.0 for v in vals]
    elif sampwidth == 3:
        for i in range(0, len(raw) - 2, 3):
            b0, b1, b2 = raw[i], raw[i + 1], raw[i + 2]
            val = b0 | (b1 << 8) | (b2 << 16)
            if val & 0x800000:
                val -= 0x1000000
            samples_interleaved.append(val / 8388608.0)
    elif sampwidth == 4:
        count = len(raw) // 4
        vals = struct.unpack(f"<{count}i", raw[: count * 4])
        samples_interleaved = [v / 2147483648.0 for v in vals]
    else:
        raise ValueError(f"Unsupported PCM sample width ({sampwidth} bytes) in {path}")

    if channels == 1:
        mono = samples_interleaved
    else:
        mono = [
            sum(samples_interleaved[i : i + channels]) / channels
            for i in range(0, len(samples_interleaved) - channels + 1, channels)
        ]
    return mono, sr, channels, sampwidth * 8


def _to_dbfs(value: float) -> Optional[float]:
    if value <= 1e-12:
        return None
    return round(20.0 * math.log10(value), 2)


def analyze_wav(
    path: Path,
    reference_text: Optional[str] = None,
    generation_seconds: Optional[float] = None,
    silence_dbfs: float = -45.0,
) -> Dict[str, Any]:
    mono, sr, channels, bit_depth = _read_pcm_wav_mono_float(path)
    n = len(mono)
    duration = n / sr if sr > 0 else 0.0
    if n == 0:
        return {
            "path": str(path),
            "sample_rate": sr,
            "channels": channels,
            "bit_depth": bit_depth,
            "duration_seconds": 0.0,
            "flags": ["empty_audio"],
        }

    abs_vals = [abs(x) for x in mono]
    peak = max(abs_vals)
    rms = math.sqrt(sum(x * x for x in mono) / n)
    dc_offset = sum(mono) / n
    clipped_count = sum(1 for v in abs_vals if v >= 0.999)
    clipped_ratio = clipped_count / n

    peak_db = _to_dbfs(peak)
    rms_db = _to_dbfs(rms)
    crest_db = round(peak_db - rms_db, 2) if (peak_db is not None and rms_db is not None) else None

    sil_thresh = 10.0 ** (silence_dbfs / 20.0)
    win = max(1, int(sr * 0.02))  # 20 ms window
    silent_windows = 0
    total_windows = 0
    first_active_idx: Optional[int] = None
    last_active_idx: Optional[int] = None
    for i in range(0, n, win):
        chunk = mono[i : i + win]
        w_rms = math.sqrt(sum(x * x for x in chunk) / len(chunk))
        total_windows += 1
        if w_rms < sil_thresh:
            silent_windows += 1
        else:
            if first_active_idx is None:
                first_active_idx = i
            last_active_idx = min(n, i + len(chunk))

    leading_sil_ms = round((first_active_idx / sr) * 1000.0, 1) if first_active_idx is not None else round(duration * 1000.0, 1)
    trailing_sil_ms = round(((n - last_active_idx) / sr) * 1000.0, 1) if last_active_idx is not None else 0.0

    flags: List[str] = []
    if peak < 1e-4:
        flags.append("near_silent_output")
    if clipped_count > 0:
        flags.append("clipping_detected")
    if abs(dc_offset) >= 0.01:
        flags.append("dc_offset_high")
    if leading_sil_ms > 500 or trailing_sil_ms > 800:
        flags.append("excessive_edge_silence")

    chars_per_sec: Optional[float] = None
    if reference_text and duration > 0:
        chars_per_sec = round(len(reference_text.strip()) / duration, 2)
        if chars_per_sec < 6.0:
            flags.append("possible_runaway_or_slow_tail")
        elif chars_per_sec > 30.0:
            flags.append("possible_truncated_audio")

    rtf: Optional[float] = None
    if generation_seconds is not None and duration > 0:
        rtf = round(generation_seconds / duration, 3)

    return {
        "path": str(path),
        "sample_rate": sr,
        "channels": channels,
        "bit_depth": bit_depth,
        "duration_seconds": round(duration, 4),
        "peak_amplitude": round(peak, 5),
        "peak_dbfs": peak_db,
        "rms_dbfs": rms_db,
        "crest_factor_db": crest_db,
        "dc_offset": round(dc_offset, 6),
        "clipped_samples": clipped_count,
        "clipped_percent": round(clipped_ratio * 100.0, 4),
        "silence_ratio": round(silent_windows / total_windows, 3) if total_windows else 0.0,
        "leading_silence_ms": leading_sil_ms,
        "trailing_silence_ms": trailing_sil_ms,
        "chars_per_second": chars_per_sec,
        "generation_seconds": generation_seconds,
        "rtf": rtf,
        "flags": flags,
        "subjective_score_note": "Objective signal metrics only. Pair with blind native human listening for clarity/naturalness.",
    }


def compare_ab(path_a: Path, path_b: Path) -> Dict[str, Any]:
    a = analyze_wav(path_a)
    b = analyze_wav(path_b)
    warnings: List[str] = []
    if a["sample_rate"] != b["sample_rate"]:
        warnings.append(f"Sample rate mismatch: A={a['sample_rate']} Hz vs B={b['sample_rate']} Hz.")
    if a["channels"] != b["channels"]:
        warnings.append(f"Channel mismatch: A={a['channels']} vs B={b['channels']}.")
    delta_rms = (
        round(b["rms_dbfs"] - a["rms_dbfs"], 2)
        if (a.get("rms_dbfs") is not None and b.get("rms_dbfs") is not None)
        else None
    )
    return {
        "a": a,
        "b": b,
        "deltas_b_minus_a": {
            "duration_seconds": round(b["duration_seconds"] - a["duration_seconds"], 4),
            "rms_dbfs": delta_rms,
            "silence_ratio": round(b["silence_ratio"] - a["silence_ratio"], 3),
            "clipped_samples": b["clipped_samples"] - a["clipped_samples"],
        },
        "warnings": warnings,
        "note": "No winner declared automatically — objective deltas support blind human A/B evaluation.",
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Objective PCM WAV analyzer and A/B comparator.")
    parser.add_argument("wav_a", type=Path)
    parser.add_argument("--compare", type=Path, default=None, help="Second WAV file for A/B comparison.")
    parser.add_argument("--text", default=None, help="Optional script text for chars/sec sanity check.")
    parser.add_argument("--gen-seconds", type=float, default=None, help="Optional measured generation time for RTF.")
    args = parser.parse_args(argv)

    result = compare_ab(args.wav_a, args.compare) if args.compare else analyze_wav(args.wav_a, args.text, args.gen_seconds)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
