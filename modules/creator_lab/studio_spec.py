"""Modular architecture contract for the future complementary Chatterbox Studio GUI.

The Studio is an optional front-end that communicates with core/API modules only.
It MUST NEVER replace the skill, CLI, or import PyTorch directly in UI views.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import List


@dataclass(frozen=True)
class StudioPanelSpec:
    panel_id: str
    title: str
    responsibility: str
    core_module_dependency: str
    requires_gpu: bool = False


STUDIO_PANELS: List[StudioPanelSpec] = [
    StudioPanelSpec("dashboard", "Main Dashboard", "Active backend, hardware profile, watermark status, recent projects.", "modules.hardware_lab.diagnostics"),
    StudioPanelSpec("model_selector", "Model Selection", "Verified official/community badges, license warning (MIT vs LTX-2), language filter.", "modules.model_discovery.discovery"),
    StudioPanelSpec("voice_config", "Voice Configuration", "Authorized voice profiles, consent/expiration badges, reference clip QA, TTS vs VC switch.", "modules.creator_lab.manifest"),
    StudioPanelSpec("text_input", "Text Input & Preflight", "pt-BR/en/es selector, non-destructive lexicon preview, safe chunks, inline tag checks.", "modules.multilingual_lab.normalizer"),
    StudioPanelSpec("generation", "Generation Controls", "Backend-declared parameters only, chunk/token limits, progress & cancel.", "core.registry (runtime adapter)", requires_gpu=False),
    StudioPanelSpec("playback", "Playback & A/B Compare", "Waveform playback, Take A vs Take B comparison, objective signal metrics.", "modules.audio_quality.analyzer"),
    StudioPanelSpec("history", "History & Take Approval", "Deterministic cache_key, seed, model revision, draft/approved/rejected workflow.", "modules.creator_lab.manifest"),
    StudioPanelSpec("export", "Export Manager", "Atomic WAV export, optional LUFS master copy, sidecar metadata, subtitles labeled measured/estimated.", "modules.audio_quality.analyzer"),
    StudioPanelSpec("diagnostics", "Diagnostics", "Live OS/Python/PyTorch/CUDA/VRAM/RAM/disk probe, PerTh check, PASS/FAIL/BLOCKED/UNVERIFIED.", "modules.testing.runner"),
    StudioPanelSpec("projects", "Project Manager", "Characters, scenes, branching game dialogue, batch queue, independent segment retry.", "modules.creator_lab.manifest"),
]


def export_studio_spec() -> dict:
    return {
        "component": "Chatterbox Studio",
        "status": "architecture_blueprint_only",
        "default_bind_host": "127.0.0.1",
        "decoupled_from_engine": True,
        "replaces_skill": False,
        "panels": [asdict(p) for p in STUDIO_PANELS],
    }


if __name__ == "__main__":
    print(json.dumps(export_studio_spec(), indent=2, ensure_ascii=False))
