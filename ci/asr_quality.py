"""Automatic intelligibility check of generated audio with Whisper. Numbers, not a human verdict.

wer_raw / wer_spoken are the v3.2.2 figures, kept for comparison; wer_spoken runs through the
normalizer under test, so it is not neutral. wer_ref / cer_ref are the neutral figures: a
digit-free forced-Portuguese transcript against hand-written readings (ptbr_references.json).
"""
import itertools, json, re, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from modules.multilingual_lab.ptbr_text import normalize

REFERENCES = json.loads(Path(__file__).with_name("ptbr_references.json").read_text(encoding="utf-8"))["references"]
# Spelling variants only, applied identically to reference and transcript.
SAME = {"catorze": "quatorze", "dr": "doutor", "av": "avenida"}


def words(text):
    text = unicodedata.normalize("NFKC", text.lower())
    return re.sub(r"[^\w\s]", " ", text).split()


def clean(text):
    return [SAME.get(w, w) for w in words(text)]


def wer(ref, hyp):
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1] / max(len(ref), 1)


def readings(template):
    parts = [p[1:-1].split("|") if p.startswith("{") else [p] for p in re.split(r"(\{[^}]*\})", template)]
    return ["".join(choice) for choice in itertools.product(*parts)]


def score(template, heard):
    """Best (lowest) WER and CER over the accepted readings."""
    hyp = clean(heard)
    refs = [clean(r) for r in readings(template)]
    return (round(min(wer(r, hyp) for r in refs), 3),
            round(min(wer(list(" ".join(r)), list(" ".join(hyp))) for r in refs), 3))


assert wer(["a", "b"], ["a", "c"]) == 0.5 and wer(["a"], ["a"]) == 0


def main(folder):
    from faster_whisper import WhisperModel

    models = {name: WhisperModel(name, device="cpu", compute_type="int8") for name in ("small", "medium")}
    banned = {name: [-1] + [i for t, i in m.hf_tokenizer.get_vocab().items()
                            if not t.startswith("<|") and re.search(r"[0-9%$]", t)]
              for name, m in models.items()}

    def transcribe(name, wav, **kwargs):
        segments, info = models[name].transcribe(str(wav), **kwargs)
        return " ".join(s.text.strip() for s in segments), info

    results = []
    for report in sorted(Path(folder).rglob("tts*.json")):
        data = json.loads(report.read_text(encoding="utf-8"))
        for out in data["stages"]["inference"].get("outputs", []):
            wav = report.parent / out["wav"]
            heard, info = transcribe("small", wav)
            row = {"run": report.parent.relative_to(folder).as_posix(), "seed": out["seed"], "id": out["id"],
                   "expected": out["text"], "heard": heard, "language": info.language,
                   "language_probability": round(info.language_probability, 3),
                   "wer_raw": round(wer(words(out["text"]), words(heard)), 3),
                   "wer_spoken": round(wer(words(normalize(out["text"])), words(normalize(heard))), 3)
                   if info.language == "pt" else None}
            if out["id"] in REFERENCES:
                names = ("small", "medium") if out["id"].startswith(("greet_", "short_greeting")) else ("small",)
                for name in names:
                    text = transcribe(name, wav, language="pt", suppress_tokens=banned[name])[0]
                    suffix = "" if name == "small" else "_medium"
                    row["heard_words" + suffix] = text
                    row["wer_ref" + suffix], row["cer_ref" + suffix] = score(REFERENCES[out["id"]], text)
            if "sha256" in out:
                row.update(repeat=out["repeat"], sha256=out["sha256"], seconds=out["seconds"])
            results.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    assert results, "no audio to evaluate"

    # A/B summary over identical (seed, id) pairs.
    pairs = {}
    for r in results:
        variant = r["run"].rsplit("/", 1)[-1]
        if variant in ("raw", "normalized") and "wer_ref" in r:
            pairs.setdefault((r["seed"], r["id"]), {})[variant] = r
    both = [p for p in pairs.values() if len(p) == 2]
    summary = {"pairs": len(both)}
    for metric in ("wer_ref", "cer_ref"):
        for variant in ("raw", "normalized"):
            summary[f"{metric}_{variant}"] = round(sum(p[variant][metric] for p in both) / len(both), 3) if both else None
    for case in sorted({k[1] for k in pairs}):
        rows = [p for k, p in pairs.items() if k[1] == case and len(p) == 2]
        if rows:
            summary[case] = {f"{m}_{v}": round(sum(p[v][m] for p in rows) / len(rows), 3)
                             for m in ("wer_ref", "cer_ref") for v in ("raw", "normalized")}
    print("SUMMARY " + json.dumps(summary, ensure_ascii=False))
    Path("quality.json").write_text(json.dumps(
        {"asr": "faster-whisper small (medium too for greetings)", "human_listening_status": "UNVERIFIED",
         "ab_summary": summary, "results": results}, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
