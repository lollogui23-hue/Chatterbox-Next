# Hardware, Performance & Audio Measurement Methodology

See `HARDWARE_GUIDE.md` for user-facing recommendations.

## Automated probing

Run `python3 -m modules.hardware_lab.diagnostics` to probe **only real system facts**:
- Operating system / kernel / architecture / CPU logical count
- Python version & virtual environment indicator
- Installed packages (`chatterbox-tts`, `torch`, `torchaudio`, `transformers`, `diffusers`, `safetensors`, `resemble-perth`, `perth`, `soundfile`, `librosa`, `onnxruntime`, `mlx`)
- `torch.cuda.is_available()`, device name, VRAM total/free (when PyTorch + CUDA are present)
- Apple Silicon MPS availability (`torch.backends.mps.is_available()`)
- RAM total/available (via `/proc/meminfo` on Linux or OS APIs when available)
- Free disk space on target directory
- `ffmpeg` availability

If a metric cannot be read in the current environment, report `unknown` / `unavailable` — **never estimate or invent hardware numbers**.

## Benchmarking rules

- Always distinguish **vendor-reported figures** (e.g., Resemble's published V3 CER or Nano CPU speed) from **locally measured benchmarks**.
- Report cold load time, warm inference Real-Time Factor (`RTF = inference_s / audio_s`), peak RAM/VRAM, dtype (`fp32`/`fp16`/`bf16`), device, OS, Python, PyTorch, CUDA, model repo, commit SHA, and seed.
- Do 1 warm-up run + >= 5 timed runs when hardware permits.

## Objective audio QA (`modules/audio_quality/analyzer.py`)

Measured strictly from PCM WAV samples (no invented subjective MOS scores!):
- Sample rate, channels, bit depth, duration (seconds)
- Peak amplitude & peak dBFS
- RMS amplitude & RMS dBFS
- Crest factor (`peak_dbfs - rms_dbfs`)
- DC offset (`mean(samples)`)
- Clipped sample count & percentage (`|x| >= 0.999`)
- Silence ratio (frames below threshold, e.g., `-45 dBFS`) & estimated leading/trailing silence (ms)
- Optional speaking-rate sanity flag (`chars_per_second` vs. text length to catch runaway/hallucinated tails or truncated audio)
- Objective A/B comparison deltas between two WAV files (warns on mismatched sample rates/channels)
