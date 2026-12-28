# Models & Verification Protocol

Full model catalog lives in `MODEL_CATALOG.md` and `modules/model_discovery/catalog.json`.

## Verification rule

**Never assume a model is compatible because its name contains "Chatterbox".** Before integrating any checkpoint:

1. Check official repository provenance (Resemble AI official vs. community derivative vs. third-party port).
2. Confirm maintenance status (`active`, `archived_research`, `deprecated`, `community_maintained`, `unverified`).
3. Confirm license explicitly:
   - `resemble-ai/chatterbox`, `chatterbox-turbo`, `chatterbox-nano`, Multilingual V3: **MIT**
   - `ResembleAI/Dramabox`: **LTX-2 Community License** (different architecture: 3.3B DiT + Gemma 3 12B on LTX-2.3 audio branch — NOT drop-in Chatterbox!)
   - Single Language Packs & Flash: always re-verify exact model card terms.
4. Record exact commit SHA (`revision`), required companion base files, and checksums.
5. Run `python3 -m modules.model_discovery.checkpoint_diff <ref> <cand>` (prefers `.safetensors`; requires explicit `--allow-torch` for `weights_only=True` `.pt` inspection).
6. Confirm tokenizer vocabulary and S3 speech vocabulary shapes match the target class:
   - Historical `0.1.2` English: `EnTokenizer`.
   - `Chatterbox-Multilingual-pt-br` V3 pack model card notes: T3 multilingual vocab shape `2454`, S3 speech vocab shape `8194`, `s3gen_v3.pt`, plus shared companion assets from `ResembleAI/chatterbox`.
7. Confirm inline paralinguistic tags match the tokenizer:
   - Native tags exist on **Turbo** and **Nano** (note upstream GitHub issue `#557`: verify actual tag tokenization — 10 of 19 tags were reported tokenized!).
8. Confirm sample rate (`model.sr`) and PerTh watermarking (`perth.PerthImplicitWatermarker()` non-`None`).
9. Test on `modules/multilingual_lab/regression_suite.json` before claiming language support.
