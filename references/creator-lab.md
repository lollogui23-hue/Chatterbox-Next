# Creator Lab 2.0 (evolved from v2)

## Supported workflows

1. **Narração / Audiobooks** — chapters, sections, paragraphs, pacing pauses, consistent loudness target (`-16 LUFS` web/podcast, `-23 LUFS` broadcast).
2. **Dublagem autorizada** — requires `source_rights_confirmed: true` **and** authorized target voice consent; tracks `measured` vs. `estimated` timing without promising unimplemented lip-sync.
3. **Diálogos de personagens & cenas multilíngues** — structured turns across speakers and verified backends (`pt-BR`, `en`, `es`, etc.).
4. **Produção de áudio para jogos** — `scene_id`, `character`, immutable `line_id`, `emotion`, optional `branch_id` / trigger metadata for localization diffs.
5. **Produção de vídeos** — target time slots (`target_start_ms`/`target_end_ms`) with speaking-rate overflow checks.
6. **Conversão de voz autorizada (`task: "vc"`)** — kept distinct from TTS; requires source audio rights + target speaker consent.
7. **Processamento em lote resumível** — deterministic `cache_key`, atomic temp writes, per-segment retry, take versioning (`draft` / `approved` / `rejected`).

## Validation command

```bash
python3 -m modules.creator_lab.manifest modules/creator_lab/project_example.json
```

Schema: `modules/creator_lab/project_schema.json`.
Chatterbox Studio blueprint: `modules/creator_lab/studio_spec.py` & `references/architecture.md`.

## Recommended project folder layout

```text
projects/<project-slug>/
├── project.manifest.json
├── pronunciation.lexicon.json
├── speakers/
│   └── <speaker_id>/
│       ├── profile.json       # Metadata + consent record
│       └── ref.wav            # Authorized reference (gitignored!)
├── scenes/
│   └── <scene_id>/
│       └── <segment_id>/
│           ├── take_001.wav
│           └── take_001.meta.json
└── exports/
    ├── final_mix.wav
    ├── final_mix.meta.json
    ├── subtitles.srt          # Label estimated timing explicitly!
    └── render_report.json     # PASS/FAIL/BLOCKED/UNVERIFIED or done/failed/skipped summary
```

## Responsible voice rules (preserved & enforced)

- Every speaker profile must have `consent.status` in `{"self_owned", "authorized"}`, non-empty `holder`, `scope`, `recorded_at`, and non-expired `expires_at`.
- Inline paralinguistic tags (`[laugh]`, `[chuckle]`, `[cough]`, etc.) are blocked on backends that do not declare `supports_paralinguistic_tags=true`.
- Keep synthetic audio disclosures and PerTh watermarking metadata intact (`references/security.md`).
