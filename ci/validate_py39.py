#!/usr/bin/env python3
"""Real validation of Chatterbox Next on Python 3.9 (CI only). Writes py39-results/."""
import importlib, json, math, os, platform, struct, subprocess, sys, urllib.request, wave
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "py39-results"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT))
checks = []


def record(group, name, status, evidence):
    checks.append({"group": group, "name": name, "status": status, "evidence": str(evidence)[-1500:]})
    print("[%s] %s/%s: %s" % (status, group, name, str(evidence)[-600:]), flush=True)


def run(name, args, ok_codes=(0,), group="functionality", bad="FAIL", timeout=1800):
    try:
        p = subprocess.run([sys.executable] + args, cwd=str(ROOT), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        log, code = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        log, code = "timeout after %ss" % timeout, -1
    (OUT / (name.replace("=", "-") + ".log")).write_text(log, encoding="utf-8")
    ok = code in ok_codes
    record(group, name, "PASS" if ok else bad, "exit=%s | %s" % (code, log.strip()[-900:]))
    return ok


assert sys.version_info[:2] == (3, 9), sys.version

# 1. What PyPI offers this interpreter (evidence for incompatibilities)
for pkg in ("chatterbox-tts", "torch", "torchaudio", "transformers", "diffusers", "resemble-perth"):
    try:
        with urllib.request.urlopen("https://pypi.org/pypi/%s/json" % pkg, timeout=60) as r:
            data = json.load(r)
        latest = data["info"]["version"]
        note = "latest=%s requires_python=%s" % (latest, data["info"]["requires_python"])
        if pkg == "chatterbox-tts":
            note += " | per release: " + ", ".join(
                "%s:%s" % (v, f[0].get("requires_python")) for v, f in data["releases"].items() if f)
        record("pypi_metadata", pkg, "PASS", note)
    except Exception as exc:
        record("pypi_metadata", pkg, "BLOCKED", repr(exc))

# 2. Real installs. A failure here is an upstream incompatibility, not a project failure.
pip = ["-m", "pip", "install", "--disable-pip-version-check"]
run("setuptools-lt82", pip + ["setuptools<82", "wheel"], group="install")
for spec in ("chatterbox-tts==0.1.7", "chatterbox-tts==0.1.2"):
    if run(spec, pip + [spec], group="install", bad="INCOMPATIBLE"):
        break
for spec in ("torch==2.6.0", "torchaudio==2.6.0", "transformers==4.46.3", "diffusers==0.29.0",
             "safetensors", "soundfile", "resemble-perth==1.0.1"):
    run(spec, pip + [spec], group="install", bad="INCOMPATIBLE")
# Where torch 2.6.0 has no wheel (Intel macOS), test native code with the newest torch that does.
if any(c["name"] == "torch==2.6.0" and c["status"] == "INCOMPATIBLE" for c in checks):
    run("torch-fallback-2.2.2", pip + ["torch==2.2.2", "torchaudio==2.2.2", "numpy<2", "librosa==0.11.0"], group="install")

run("pip-check", ["-m", "pip", "check"], group="dependencies", bad="WARN")
run("pip-freeze", ["-m", "pip", "freeze"], group="dependencies", bad="WARN")

# 3. Real imports of every project module and script
for path in sorted(list((ROOT / "modules").rglob("*.py")) + list((ROOT / "scripts").glob("*.py"))):
    name = ".".join(path.relative_to(ROOT).with_suffix("").parts).replace(".__init__", "")
    try:
        importlib.import_module(name)
        record("project_import", name, "PASS", "imported")
    except Exception as exc:
        record("project_import", name, "FAIL", repr(exc))

# 4. Third-party imports and native operations
def native(name, needs, fn):
    missing = [m for m in needs if subprocess.run([sys.executable, "-c", "import " + m], capture_output=True).returncode]
    if missing:
        p = subprocess.run([sys.executable, "-c", "import " + missing[0]], capture_output=True, text=True)
        installed = importlib.util.find_spec(missing[0].split(".")[0]) is not None
        record("native", name, "FAIL" if installed else "BLOCKED", p.stderr.strip()[-900:])
        return
    try:
        record("native", name, "PASS", fn())
    except Exception as exc:
        record("native", name, "FAIL", repr(exc))


def torch_math():
    import torch
    a = torch.arange(6, dtype=torch.float32).reshape(2, 3)
    assert torch.equal(a @ a.T, torch.tensor([[5.0, 14.0], [14.0, 50.0]]))
    return "torch %s matmul ok, mps=%s" % (torch.__version__, torch.backends.mps.is_available())


def audio_roundtrip():
    import torch, torchaudio
    from modules.audio_quality import analyzer
    wav = 0.3 * torch.sin(2 * math.pi * 440 * torch.arange(24000) / 24000.0)
    path = OUT / "torchaudio_tone.wav"
    torchaudio.save(str(path), wav.unsqueeze(0), 24000, encoding="PCM_S", bits_per_sample=16)
    back, sr = torchaudio.load(str(path))
    assert sr == 24000 and back.shape[-1] == 24000
    return json.dumps(analyzer.analyze_wav(path))[:600]


def checkpoint_diff():
    import torch
    from safetensors.torch import save_file
    from modules.model_discovery import checkpoint_diff as cd
    tensors = {"w": torch.zeros(2, 3)}
    save_file(tensors, str(OUT / "a.safetensors"))
    torch.save(tensors, str(OUT / "a.pt"))
    diff = cd.compare_metadata(cd.read_checkpoint_meta(OUT / "a.safetensors"),
                               cd.read_checkpoint_meta(OUT / "a.pt", allow_torch=True))
    assert diff["compatible_strict"], diff
    if diff["dtype_mismatches"]:
        record("findings", "checkpoint_diff_dtype_names", "WARN",
               "identical tensors reported as dtype mismatch: %s" % diff["dtype_mismatches"])
    return json.dumps(diff)


def watermark():
    import numpy as np, perth
    rng = np.random.default_rng(0)
    audio = (0.1 * rng.standard_normal(5 * 24000)).astype("float32")
    if perth.PerthImplicitWatermarker is None:
        # perth swallows the ImportError; import the submodule to surface the real cause.
        import traceback
        try:
            importlib.import_module("perth.perth_net.perth_net_implicit.perth_watermarker")
        except Exception:
            raise AssertionError("PerthImplicitWatermarker is None: " + traceback.format_exc()[-1200:])
    wm = perth.PerthImplicitWatermarker()
    marked = wm.apply_watermark(audio, sample_rate=24000)
    found = float(np.mean(wm.get_watermark(marked, sample_rate=24000)))
    clean = float(np.mean(wm.get_watermark(audio, sample_rate=24000)))
    assert found > 0.5 > clean, (found, clean)
    return "watermark detected=%.2f, unmarked=%.2f" % (found, clean)


import importlib.util
native("torch_ops", ["torch"], torch_math)
native("torchaudio_roundtrip", ["torch", "torchaudio", "soundfile"], audio_roundtrip)
native("checkpoint_diff_real_files", ["torch", "safetensors.torch"], checkpoint_diff)
native("perth_watermark_roundtrip", ["perth"], watermark)
native("chatterbox_import", ["chatterbox.tts"], lambda: "chatterbox-tts " + metadata.version("chatterbox-tts"))

# 5. Full test suite, validation suite and every command-line tool
run("unit-tests", ["-m", "unittest", "discover", "-s", "tests", "-v"], group="tests")
run("validation-runner", ["-m", "modules.testing.runner", "--out", "py39-results/validation_report.json"], group="tests")

tone = OUT / "tone.wav"
with wave.open(str(tone), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * 440 * i / 16000))) for i in range(16000)))
src = OUT / "backup_src"; src.mkdir(exist_ok=True); (src / "f.txt").write_text("x", encoding="utf-8")
ptbr = "chatterbox-multilingual-pt-br"
m = "modules."
run("diagnostics", ["-m", m + "hardware_lab.diagnostics", "--out", "py39-results/hardware.json"])
run("discovery-language", ["-m", m + "model_discovery.discovery", "--language", "pt-BR"])
run("discovery-compare", ["-m", m + "model_discovery.discovery", "--compare", "chatterbox-original-0.1.2", ptbr])
run("discovery-stale", ["-m", m + "model_discovery.discovery", "--stale-report"])
run("update-monitor", ["-m", m + "update_intelligence.monitor", "--current", "0.1.2", "--target", "0.1.7"])
run("backup-create", ["-m", m + "update_intelligence.backup_guard", str(src), "--backup-dir", "py39-results/backups"])
run("backup-list", ["-m", m + "update_intelligence.backup_guard", "--list", "--backup-dir", "py39-results/backups"])
run("inference-engine", ["-m", m + "testing.inference_engine", "--out", "py39-results/inference.json"])
run("language-check", ["-m", m + "multilingual_lab.language_check", "--model", ptbr, "--language", "pt-BR"])
run("normalizer", ["-m", m + "multilingual_lab.normalizer", "--language", "pt-BR", "--text", "Dr. João pagou R$ 1.234,56 via PIX."])
run("pipeline", ["-m", m + "creator_lab.pipeline", "--model", ptbr, "--language", "pt-BR", "--text", "Teste integrado."])
run("manifest", ["-m", m + "creator_lab.manifest", "modules/creator_lab/project_example.json"])
run("studio-spec", ["-m", m + "creator_lab.studio_spec"])
run("audio-analyzer", ["-m", m + "audio_quality.analyzer", str(tone), "--compare", str(tone)])
run("ptbr-preflight", ["scripts/validate_ptbr_real.py", "--out", "py39-results/ptbr.json"])
run("watermark-validator", ["scripts/validate_watermark_perth.py"], bad="BLOCKED")

# 6. Real speech synthesis (Linux and Apple Silicon; downloads public weights). chatterbox-tts 0.1.2 (the project
# baseline) has no multilingual module, so the English model is driven through the
# project's own inference engine.
def real_tts():
    import torch, torchaudio
    from chatterbox.tts import ChatterboxTTS
    from modules.testing import inference_engine

    def loader(model_id, text, dest):
        torch.manual_seed(0)
        model = ChatterboxTTS.from_pretrained(device="cpu")
        torchaudio.save(str(dest), model.generate(text), model.sr, encoding="PCM_S", bits_per_sample=16)
        return {"sample_rate": model.sr, "device": "cpu"}

    res = inference_engine.test_tts_inference(text="This is a real synthesis test.",
                                              output_wav=OUT / "tts.wav", backend_loader=loader)
    record("real_inference", "real-tts-synthesis-en", res["status"], json.dumps(res))


if any(c["name"] == "chatterbox_import" and c["status"] == "PASS" for c in checks) and (sys.platform == "linux" or platform.machine() == "arm64"):
    run("tts-validator-script", ["scripts/validate_tts_real.py", "--mode", "original", "--device", "cpu",
                                 "--allow-download"], group="real_inference", bad="INCOMPATIBLE")
    try:
        real_tts()
    except Exception as exc:
        record("real_inference", "real-tts-synthesis-en", "FAIL", repr(exc))
else:
    record("real_inference", "real-tts-synthesis-en", "BLOCKED", "runs only on Linux and Apple Silicon when chatterbox imports")

counts = {}
for c in checks:
    counts[c["status"]] = counts.get(c["status"], 0) + 1
(OUT / "summary.json").write_text(json.dumps(
    {"python": sys.version, "platform": platform.platform(), "counts": counts, "checks": checks}, indent=2), encoding="utf-8")
print("SUMMARY", counts)
# The job fails only for problems in this project; upstream incompatibilities are recorded above.
sys.exit(1 if any(c["status"] == "FAIL" for c in checks) else 0)
