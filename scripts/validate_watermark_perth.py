#!/usr/bin/env python3
"""PerTh Watermark runtime validator (Chatterbox Next v3.2).

Checks whether ``resemble-perth`` / ``perth`` is installed and specifically
detects the known ``setuptools >= 82`` bug where ``pkg_resources`` removal
causes ``perth.PerthImplicitWatermarker`` to silently become ``None``.
"""

from __future__ import annotations

import json
from importlib import metadata
from typing import Any, Dict, Optional


def _pkg_version(name: str) -> Optional[str]:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def check_perth_runtime() -> Dict[str, Any]:
    setuptools_ver = _pkg_version("setuptools")
    perth_ver = _pkg_version("resemble-perth") or _pkg_version("perth")

    warning = None
    if setuptools_ver:
        major_str = setuptools_ver.split(".", 1)[0]
        if major_str.isdigit() and int(major_str) >= 82:
            warning = (
                f"setuptools={setuptools_ver} (>=82) removed pkg_resources; "
                "resemble-perth 1.0.1 silently sets PerthImplicitWatermarker=None (issue #480 / Perth #23). "
                "Fix: pip install 'setuptools<82' or install Perth from GitHub master."
            )

    if not perth_ver:
        return {
            "status": "BLOCKED",
            "perth_version": None,
            "setuptools_version": setuptools_ver,
            "watermarker_callable": False,
            "warning": warning,
            "evidence": "resemble-perth/perth is not installed in this Python environment.",
        }

    try:
        import perth  # type: ignore

        wm_cls = getattr(perth, "PerthImplicitWatermarker", None)
        callable_ok = callable(wm_cls)
        return {
            "status": "PASS" if callable_ok else "FAIL",
            "perth_version": perth_ver,
            "setuptools_version": setuptools_ver,
            "watermarker_callable": callable_ok,
            "warning": warning,
            "evidence": (
                "PerthImplicitWatermarker is callable."
                if callable_ok
                else f"PerthImplicitWatermarker is None/not callable: {_import_error()}"
            ),
        }
    except Exception as exc:
        return {
            "status": "FAIL",
            "perth_version": perth_ver,
            "setuptools_version": setuptools_ver,
            "watermarker_callable": False,
            "warning": warning,
            "evidence": f"Importing perth raised: {exc}",
        }


def _import_error() -> str:
    """perth swallows the ImportError; re-import the submodule to surface it."""
    try:
        import perth.perth_net.perth_net_implicit.perth_watermarker  # type: ignore  # noqa: F401
    except Exception as exc:
        return repr(exc)
    return "cause unknown"


if __name__ == "__main__":
    res = check_perth_runtime()
    print(json.dumps(res, indent=2, ensure_ascii=False))
    raise SystemExit(0 if res["status"] == "PASS" else 1)
