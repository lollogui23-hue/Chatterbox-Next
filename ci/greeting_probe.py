"""Repeated synthesis of the pt-BR greeting under fixed conditions; asr_quality.py transcribes it."""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

VARIANTS = {"greet_plain": "Olá, tudo bem?",
            "greet_carrier": "Olá, tudo bem com você? Espero que o seu dia esteja ótimo.",
            "greet_morning": "Bom dia, pessoal!",
            "greet_thanks": "Muito obrigado."}
# The pt-BR pack swaps two parts; the two mixed configs tell which one matters.
MODELS = ("multilingual", "ptbr", "ptbr_t3_only", "ptbr_s3gen_only")
SEEDS = range(10)
# Officially exposed generate() arguments, one changed at a time; the default run is the plain job.
SETTINGS = {"cfg0.3": {"cfg_weight": 0.3}, "cfg0.7": {"cfg_weight": 0.7},
            "temp0.4": {"temperature": 0.4}, "exag0.3": {"exaggeration": 0.3}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=MODELS, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--setting", choices=SETTINGS)
    args = parser.parse_args()
    kwargs = SETTINGS.get(args.setting, {})

    import torch, torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS as Model
    from validate_tts_real import _load_ptbr

    if args.model.startswith("ptbr") and args.model != "ptbr_s3gen_only":
        model = _load_ptbr(Model, torch, "cpu", s3gen_v3=args.model == "ptbr")[0]
    else:
        model = Model.from_pretrained(device="cpu")
        if args.model == "ptbr_s3gen_only":
            from huggingface_hub import hf_hub_download

            path = hf_hub_download("ResembleAI/Chatterbox-Multilingual-pt-br", "s3gen_v3.pt")
            model.s3gen.load_state_dict(torch.load(path, map_location="cpu", weights_only=True), strict=False)
            model.s3gen.eval()
    args.out.mkdir(parents=True, exist_ok=True)
    outputs = []
    # Seed 0 of the plain greeting runs twice to see whether the same seed reproduces the same audio.
    runs = [(k, s, "") for k in VARIANTS for s in SEEDS] + [("greet_plain", 0, "_repeat")]
    if args.setting:
        runs = [(k, s, "") for k in ("greet_plain", "greet_carrier") for s in SEEDS]
    for case_id, seed, suffix in runs:
        torch.manual_seed(seed)
        wav = model.generate(VARIANTS[case_id], language_id="pt", **kwargs)
        path = args.out / f"{case_id}_s{seed}{suffix}.wav"
        torchaudio.save(str(path), wav, model.sr, encoding="PCM_S", bits_per_sample=16)
        outputs.append({"id": case_id, "text": VARIANTS[case_id], "seed": seed, "wav": path.name,
                        "repeat": bool(suffix), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "seconds": round(wav.shape[-1] / model.sr, 2)})
        print(json.dumps(outputs[-1], ensure_ascii=False), flush=True)
    (args.out / "tts.json").write_text(json.dumps(
        {"model": args.model, "settings": kwargs, "stages": {"inference": {"outputs": outputs}}}, indent=2, ensure_ascii=False),
        encoding="utf-8")


if __name__ == "__main__":
    main()
