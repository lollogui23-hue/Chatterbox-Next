"""Repeated synthesis of the pt-BR greeting under fixed conditions; asr_quality.py transcribes it."""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

VARIANTS = {"greet_plain": "Olá, tudo bem?",
            "greet_exclaim": "Olá! Tudo bem?",
            "greet_carrier": "Olá, tudo bem com você? Espero que o seu dia esteja ótimo."}
SEEDS = range(10)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=("ptbr", "multilingual"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    import torch, torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS as Model
    from validate_tts_real import _load_ptbr

    model = _load_ptbr(Model, torch, "cpu")[0] if args.model == "ptbr" else Model.from_pretrained(device="cpu")
    args.out.mkdir(parents=True, exist_ok=True)
    outputs = []
    # Seed 0 of the plain greeting runs twice to see whether the same seed reproduces the same audio.
    runs = [(k, s, "") for k in VARIANTS for s in SEEDS] + [("greet_plain", 0, "_repeat")]
    for case_id, seed, suffix in runs:
        torch.manual_seed(seed)
        wav = model.generate(VARIANTS[case_id], language_id="pt")
        path = args.out / f"{case_id}_s{seed}{suffix}.wav"
        torchaudio.save(str(path), wav, model.sr, encoding="PCM_S", bits_per_sample=16)
        outputs.append({"id": case_id, "text": VARIANTS[case_id], "seed": seed, "wav": path.name,
                        "repeat": bool(suffix), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "seconds": round(wav.shape[-1] / model.sr, 2)})
        print(json.dumps(outputs[-1], ensure_ascii=False), flush=True)
    (args.out / "tts.json").write_text(json.dumps(
        {"model": args.model, "stages": {"inference": {"outputs": outputs}}}, indent=2, ensure_ascii=False),
        encoding="utf-8")


if __name__ == "__main__":
    main()
