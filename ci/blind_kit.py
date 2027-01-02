"""Blind listening kit: anonymised WAVs plus an empty sheet in kit/audio, the answer key in kit/key.

Usage: python ci/blind_kit.py <downloaded-artifacts> <kit> <source-run-url>
Round 1 is seed 0, rounds 2 and 3 are seeds 1 and 2, so a listener can stop after any full round.
"""
import csv, json, random, shutil, sys
from pathlib import Path

CRITERIA = ["o_que_ouvi", "naturalidade", "inteligibilidade", "pronuncia", "sotaque_brasileiro", "entonacao",
            "ritmo", "pausas", "numeros_e_valores", "observacoes"]
NORMALIZATION = {"raw": "desligada", "normalized": "ligada"}


def clips(source):
    for report in sorted(source.rglob("tts*.json")):
        data = json.loads(report.read_text(encoding="utf-8"))
        if data.get("mode") == "original":  # English smoke test, not part of the pt-BR evaluation
            continue
        for out in data["stages"]["inference"].get("outputs", []):
            if out.get("repeat") or out["seed"] > 2:
                continue
            yield report.parent / out["wav"], {
                "modelo": data.get("model") or data.get("mode"), "texto_original": out["text"],
                "texto_enviado": out.get("spoken_text", out["text"]),
                "configuracao": json.dumps(data.get("settings") or "padrão", ensure_ascii=False),
                "semente": out["seed"], "normalizacao": NORMALIZATION.get(report.parent.name, "não aplicada"),
                "pasta": report.parent.relative_to(source).as_posix()}


def table(path, header, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as handle:  # BOM so Excel reads the accents
        writer = csv.DictWriter(handle, header)
        writer.writeheader()
        writer.writerows(rows)


def build(source, kit, run_url):
    items = list(clips(Path(source)))
    random.Random(run_url).shuffle(items)
    items.sort(key=lambda item: item[1]["semente"])  # stable: order stays random inside a round
    audio, key = Path(kit) / "audio", Path(kit) / "key"
    audio.mkdir(parents=True, exist_ok=True)
    key.mkdir(parents=True, exist_ok=True)
    sheet, answers = [], []
    for number, (wav, meta) in enumerate(items, 1):
        name = f"A{number:03d}.wav"
        shutil.copyfile(wav, audio / name)
        sheet.append({"arquivo": name, "rodada": meta["semente"] + 1})
        answers.append({"arquivo": name, **meta, "execucao": run_url})
    assert answers, "no audio found"
    table(audio / "ficha.csv", ["arquivo", "rodada", *CRITERIA], sheet)
    table(key / "chave.csv", list(answers[0]), answers)
    return len(answers)


if __name__ == "__main__":
    print(build(*sys.argv[1:]), "clips")
