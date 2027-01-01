#!/usr/bin/env python3
"""Cross-Platform Hardware & Performance Lab diagnostics (Chatterbox Next v3.1).

Prerequisites:
    - Python 3.9+ standard library only.
    - Optional runtime packages (``torch``, ``nvidia-smi``) detected when present.

Supported operating systems:
    - Linux (``/proc/meminfo``)
    - macOS / Darwin (``sysctl -n hw.memsize`` + optional ``vm_stat``)
    - Windows 10 / 11 (``ctypes`` ``GlobalMemoryStatusEx``)

Outputs:
    - Complete JSON snapshot distinguishing ``measured`` vs ``estimated`` vs
      ``unverified`` metrics, detected issues, missing dependencies, estimated
      compatibility tier, bottlenecks, and configuration recommendations.

Honesty guarantee:
    - Never claims a GPU, library, or synthesis benchmark was tested when it
      was not.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path
from typing import Any, Dict, List, Optional

TRACKED_PACKAGES = [
    "chatterbox-tts",
    "chatterbox-flash",
    "torch",
    "torchaudio",
    "transformers",
    "diffusers",
    "safetensors",
    "resemble-perth",
    "perth",
    "soundfile",
    "librosa",
    "onnxruntime",
    "mlx",
    "gradio",
    "fastapi",
]


def resolve_device(requested: str = "auto", cuda: Optional[bool] = None, mps: Optional[bool] = None):
    """Return (device, note). An unavailable GPU falls back to CPU and the note says so.

    cuda/mps override detection for tests; leave them None in real use.
    """
    if cuda is None or mps is None:
        import torch

        cuda = torch.cuda.is_available() if cuda is None else cuda
        backend = getattr(torch.backends, "mps", None)
        mps = bool(backend and backend.is_available()) if mps is None else mps
    available = {"cuda": cuda, "mps": mps, "cpu": True}
    if requested == "auto":
        return ("cuda" if cuda else "mps" if mps else "cpu"), ""
    if available[requested]:
        return requested, ""
    return "cpu", f"{requested} requested but not available; using cpu"


def _read_ram_linux() -> Dict[str, Any]:
    meminfo = Path("/proc/meminfo")
    if not meminfo.is_file():
        return {"total_gb": None, "available_gb": None, "method": "unverified", "measurement_type": "unverified"}
    data: Dict[str, int] = {}
    for line in meminfo.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            data[parts[0].rstrip(":")] = int(parts[1])  # KiB
    total_kb = data.get("MemTotal")
    avail_kb = data.get("MemAvailable")
    return {
        "total_gb": round(total_kb / (1024 * 1024), 2) if total_kb else None,
        "available_gb": round(avail_kb / (1024 * 1024), 2) if avail_kb else None,
        "method": "/proc/meminfo",
        "measurement_type": "measured" if total_kb else "unverified",
    }


def _read_ram_macos() -> Dict[str, Any]:
    total_gb: Optional[float] = None
    avail_gb: Optional[float] = None
    try:
        res = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, timeout=5, check=False)
        if res.returncode == 0 and res.stdout.strip().isdigit():
            total_gb = round(int(res.stdout.strip()) / (1024 ** 3), 2)
    except (OSError, subprocess.SubprocessError):
        pass

    try:
        vm = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=5, check=False)
        if vm.returncode == 0 and vm.stdout:
            page_size = 4096
            m_ps = re.search(r"page size of (\d+) bytes", vm.stdout)
            if m_ps:
                page_size = int(m_ps.group(1))
            free_pages = 0
            for label in ("Pages free", "Pages inactive", "Pages speculative"):
                m = re.search(rf"{label}:\s+(\d+)\.", vm.stdout)
                if m:
                    free_pages += int(m.group(1))
            if free_pages > 0:
                avail_gb = round((free_pages * page_size) / (1024 ** 3), 2)
    except (OSError, subprocess.SubprocessError):
        pass

    return {
        "total_gb": total_gb,
        "available_gb": avail_gb,
        "method": "sysctl+vm_stat" if total_gb is not None else "unverified",
        "measurement_type": "measured_total_estimated_available" if (total_gb is not None and avail_gb is not None) else ("measured" if total_gb is not None else "unverified"),
    }


def _read_ram_windows() -> Dict[str, Any]:
    class _MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    try:
        stat = _MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
        ok = ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))  # type: ignore[attr-defined]
        if ok:
            return {
                "total_gb": round(stat.ullTotalPhys / (1024 ** 3), 2),
                "available_gb": round(stat.ullAvailPhys / (1024 ** 3), 2),
                "method": "GlobalMemoryStatusEx",
                "measurement_type": "measured",
            }
    except (AttributeError, OSError):
        pass
    return {"total_gb": None, "available_gb": None, "method": "unverified", "measurement_type": "unverified"}


def _read_ram_gb(os_name: Optional[str] = None) -> Dict[str, Any]:
    """Cross-platform RAM probe (Linux, macOS, Windows)."""
    sys_name = (os_name or platform.system()).lower()
    if sys_name == "linux":
        return _read_ram_linux()
    if sys_name == "darwin":
        return _read_ram_macos()
    if sys_name == "windows":
        return _read_ram_windows()
    return {"total_gb": None, "available_gb": None, "method": f"unsupported_os:{sys_name}", "measurement_type": "unverified"}


def _probe_disk(path: Path) -> Dict[str, Any]:
    try:
        usage = shutil.disk_usage(path)
        return {
            "path": str(path.resolve()),
            "total_gb": round(usage.total / (1024 ** 3), 2),
            "free_gb": round(usage.free / (1024 ** 3), 2),
            "measurement_type": "measured",
        }
    except OSError as exc:
        return {"path": str(path), "total_gb": None, "free_gb": None, "measurement_type": "unverified", "error": str(exc)}


def _probe_packages() -> Dict[str, Optional[str]]:
    found: Dict[str, Optional[str]] = {}
    for pkg in TRACKED_PACKAGES:
        try:
            found[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            found[pkg] = None
    return found


def _probe_nvidia_smi() -> Optional[List[Dict[str, Any]]]:
    exe = shutil.which("nvidia-smi")
    if not exe:
        return None
    try:
        res = subprocess.run(
            [exe, "--query-gpu=name,memory.total,memory.free,driver_version", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if res.returncode != 0 or not res.stdout.strip():
            return None
        gpus: List[Dict[str, Any]] = []
        for line in res.stdout.strip().splitlines():
            cols = [c.strip() for c in line.split(",")]
            if len(cols) >= 4:
                gpus.append(
                    {
                        "name": cols[0],
                        "vram_total_mb": int(cols[1]) if cols[1].isdigit() else cols[1],
                        "vram_free_mb": int(cols[2]) if cols[2].isdigit() else cols[2],
                        "driver_version": cols[3],
                        "measurement_type": "measured",
                    }
                )
        return gpus or None
    except (OSError, subprocess.SubprocessError):
        return None


def _probe_torch_accelerator() -> Dict[str, Any]:
    try:
        import torch  # type: ignore
    except ImportError:
        return {
            "torch_installed": False,
            "torch_version": None,
            "cuda_available": False,
            "mps_available": False,
            "cuda_version": None,
            "gpus": [],
            "measurement_type": "unverified_torch_missing",
        }
    cuda_ok = bool(torch.cuda.is_available())
    gpus: List[Dict[str, Any]] = []
    if cuda_ok:
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            free_b, total_b = torch.cuda.mem_get_info(i)
            gpus.append(
                {
                    "index": i,
                    "name": props.name,
                    "vram_total_gb": round(total_b / (1024 ** 3), 2),
                    "vram_free_gb": round(free_b / (1024 ** 3), 2),
                    "measurement_type": "measured",
                }
            )
    mps_ok = bool(getattr(torch.backends, "mps", None) and torch.backends.mps.is_available())
    return {
        "torch_installed": True,
        "torch_version": torch.__version__,
        "cuda_available": cuda_ok,
        "mps_available": mps_ok,
        "cuda_version": getattr(torch.version, "cuda", None),
        "gpus": gpus,
        "measurement_type": "measured",
    }


def estimate_model_compatibility(snapshot: Dict[str, Any], params_hint: str = "~500M") -> Dict[str, Any]:
    """Estimate compatibility tier from hardware snapshot (explicitly labeled as estimate)."""
    accel = snapshot.get("accelerator", {})
    ram_avail = snapshot.get("ram", {}).get("available_gb")
    free_disk = snapshot.get("disk", {}).get("free_gb")
    pkgs = snapshot.get("packages", {})

    issues: List[str] = []
    bottlenecks: List[str] = []
    tier = "cpu_slow"

    if not pkgs.get("chatterbox-tts") or not accel.get("torch_installed"):
        issues.append("Runtime packages missing (chatterbox-tts and/or torch).")

    if accel.get("cuda_available") and accel.get("gpus"):
        max_vram = max((g.get("vram_total_gb") or 0) for g in accel["gpus"])
        if max_vram >= 8:
            tier = "compatible_gpu"
        elif max_vram >= 4:
            tier = "limited_gpu"
            bottlenecks.append(f"Moderate/low VRAM ({max_vram} GB); keep batch size = 1 and chunk texts.")
        else:
            tier = "very_limited_gpu"
            bottlenecks.append(f"Low VRAM ({max_vram} GB); prefer Nano (110M) or CPU fallback.")
    elif accel.get("mps_available"):
        tier = "apple_mps_experimental"
        bottlenecks.append("Apple MPS requires operator fallback testing.")
    else:
        tier = "cpu_slow"
        bottlenecks.append("No active GPU accelerator; 500M models run slowly on CPU.")

    if ram_avail is not None and ram_avail < 6.0:
        bottlenecks.append(f"Low available RAM ({ram_avail} GB).")
    if free_disk is not None and free_disk < 10.0:
        issues.append(f"Low free disk space ({free_disk} GB) for model weights and caches.")
    if "3.3B" in params_hint and tier != "compatible_gpu":
        tier = "likely_insufficient_hardware"
        bottlenecks.append("Large sibling model (e.g. DramaBox 3.3B + 12B encoder) typically requires high-VRAM GPU.")

    return {
        "measurement_type": "estimated",
        "params_hint": params_hint,
        "estimated_tier": tier,
        "issues_found": issues,
        "possible_bottlenecks": bottlenecks,
        "note": "Estimate only — real inference compatibility must be confirmed by modules.testing.inference_engine.",
    }


def build_recommendations(snapshot: Dict[str, Any]) -> Dict[str, Any]:
    """Generate profile classification, missing dependencies, and actionable recommendations."""
    accel = snapshot["accelerator"]
    ram_avail = snapshot["ram"].get("available_gb")
    free_disk = snapshot["disk"].get("free_gb")
    pkgs = snapshot["packages"]

    profile = "cpu_only"
    actions: List[str] = []
    missing_deps: List[str] = []
    if accel["cuda_available"] and accel["gpus"]:
        max_vram = max((g.get("vram_total_gb") or 0) for g in accel["gpus"])
        profile = "nvidia_cuda_limited" if max_vram < 6 else "nvidia_cuda"
        actions.append("NVIDIA CUDA detected: use device='cuda'; verify BF16/FP16 stability vs FP32 on short test audio.")
        if max_vram < 6:
            actions.append("VRAM < 6 GB: prefer chunked synthesis, unload unused backends, and consider Nano (110M, EN) or Turbo (350M, EN).")
    elif accel["mps_available"]:
        profile = "apple_mps"
        actions.append("Apple MPS detected: test operator compatibility with CPU fallback enabled; evaluate MLX community ports separately.")
    else:
        actions.append("No active GPU accelerator detected (CPU mode): 500M Multilingual V3 / pt-BR will run slowly; keep chunks short.")
        actions.append("For fast CPU-only English synthesis, consider Chatterbox-Nano (110M). For pt-BR, plan for higher latency or external CUDA host.")

    if ram_avail is not None and ram_avail < 8.0:
        actions.append(f"Available RAM is low ({ram_avail} GB): load only one backend at a time and keep batch size = 1.")
    if free_disk is not None and free_disk < 10.0:
        actions.append(f"Free disk space is low ({free_disk} GB): model weights + WAV caches can fill disk quickly.")
    if not pkgs.get("chatterbox-tts"):
        missing_deps.append("chatterbox-tts")
        actions.append("chatterbox-tts is not installed in this Python env — runtime inference tests will be BLOCKED.")
    if not accel["torch_installed"]:
        missing_deps.append("torch")
    if not (pkgs.get("resemble-perth") or pkgs.get("perth")):
        missing_deps.append("resemble-perth")
        actions.append("PerTh package not detected in this env — verify watermark availability before claiming provenance.")
    if not snapshot["tools"]["ffmpeg"]:
        actions.append("ffmpeg not found on PATH — needed if converting/exporting compressed audio formats (MP3/OGG/M4A).")

    return {
        "profile": profile,
        "missing_dependencies": missing_deps,
        "recommendations": actions,
    }


def collect_snapshot(target_path: Path = Path(".")) -> Dict[str, Any]:
    """Collect a real cross-platform hardware & environment snapshot."""
    ram = _read_ram_gb()
    disk = _probe_disk(target_path)
    nvidia_smi = _probe_nvidia_smi()
    accel = _probe_torch_accelerator()
    pkgs = _probe_packages()

    unverified_fields: List[str] = []
    if ram.get("total_gb") is None:
        unverified_fields.append("ram.total_gb")
    if ram.get("available_gb") is None:
        unverified_fields.append("ram.available_gb")
    if disk.get("free_gb") is None:
        unverified_fields.append("disk.free_gb")
    if nvidia_smi is None:
        unverified_fields.append("nvidia_smi_driver_and_vram")
    if not accel.get("torch_installed"):
        unverified_fields.append("torch_cuda_mps_runtime")

    snap: Dict[str, Any] = {
        "os": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor() or "unverified",
            "platform": platform.platform(),
        },
        "python": {
            "version": sys.version.split()[0],
            "executable": sys.executable,
            "in_venv": sys.prefix != sys.base_prefix,
        },
        "cpu_logical_cores": os.cpu_count(),
        "ram": ram,
        "disk": disk,
        "tools": {"ffmpeg": shutil.which("ffmpeg"), "git": shutil.which("git")},
        "nvidia_smi": nvidia_smi,
        "accelerator": accel,
        "packages": pkgs,
        "unverified_fields": unverified_fields,
        "benchmarks_executed": False,
        "benchmarks_note": "No synthesis benchmarks executed in this diagnostic probe (requires installed runtime + model weights).",
    }
    snap["execution_guidance"] = build_recommendations(snap)
    snap["compatibility_estimate"] = estimate_model_compatibility(snap)
    return snap


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Chatterbox Next v3.1 Cross-Platform Hardware & Performance Lab.")
    parser.add_argument("--path", type=Path, default=Path("."), help="Directory used to probe free disk space.")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    snap = collect_snapshot(args.path)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json or not args.out:
        print(json.dumps(snap, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
