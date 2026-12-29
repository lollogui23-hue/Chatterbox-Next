#!/usr/bin/env python3
"""Install chatterbox-tts 0.1.2 on Intel macOS, where its torch==2.6.0 pin has no wheel.

Uses torch/torchaudio 2.2.2 (the last x86_64 macOS wheels) and numpy<2, which that torch was built against.
"""
import platform
import re
import subprocess
import sys
from importlib import metadata

OVERRIDES = {"torch": "torch==2.2.2", "torchaudio": "torchaudio==2.2.2", "numpy": "numpy<2"}


def pip(*args):
    subprocess.check_call([sys.executable, "-m", "pip", "install", *args])


if __name__ == "__main__":
    if (platform.system(), platform.machine()) != ("Darwin", "x86_64"):
        sys.exit("Only for Intel macOS; elsewhere use: pip install chatterbox-tts==0.1.2")
    pip("--no-deps", "chatterbox-tts==0.1.2")
    deps = {}
    for req in metadata.requires("chatterbox-tts"):
        if "extra ==" not in req:
            name = re.match(r"[A-Za-z0-9_.-]+", req).group().lower()
            deps[name] = req
    deps.update(OVERRIDES)
    # perth needs librosa and pkg_resources but does not declare them.
    pip("--prefer-binary", "--only-binary=numba,llvmlite", "setuptools<82", "librosa", *deps.values())
