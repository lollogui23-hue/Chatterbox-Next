"""Automatic intelligibility check of generated audio with Whisper. Numbers, not a human verdict."""
import json, re, sys, unicodedata
from pathlib import Path
from faster_whisper import WhisperModel

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from modules.multilingual_lab.ptbr_text import normalize


def words(text):
    text = unicodedata.normalize("NFKC", text.lower())
    return re.sub(r"[^\w\s]", " ", text).split()


def wer(ref, hyp):
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1] / max(len(ref), 1)


assert wer(["a", "b"], ["a", "c"]) == 0.5 and wer(["a"], ["a"]) == 0
model = WhisperModel("small", device="cpu", compute_type="int8")
results = []
for report in sorted(Path(sys.argv[1]).rglob("tts*.json")):
    data = json.loads(report.read_text(encoding="utf-8"))
    for out in data["stages"]["inference"].get("outputs", []):
        segments, info = model.transcribe(str(report.parent / out["wav"]))
        heard = " ".join(s.text.strip() for s in segments)
        results.append({"run": report.parent.relative_to(sys.argv[1]).as_posix(), "seed": out["seed"], "id": out["id"], "expected": out["text"], "heard": heard,
                        "language": info.language, "language_probability": round(info.language_probability, 3),
                        "wer_raw": round(wer(words(out["text"]), words(heard)), 3),
                        # Whisper writes numbers as digits, so also compare both sides in spoken form.
                        "wer_spoken": round(wer(words(normalize(out["text"])), words(normalize(heard))), 3)
                        if info.language == "pt" else None})
        print(json.dumps(results[-1], ensure_ascii=False), flush=True)
assert results, "no audio to evaluate"
Path("quality.json").write_text(json.dumps({"asr": "faster-whisper small", "human_listening_status": "UNVERIFIED",
                                             "results": results}, indent=2, ensure_ascii=False), encoding="utf-8")
