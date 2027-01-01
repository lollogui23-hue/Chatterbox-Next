# Compatibility Matrix — Chatterbox Next v3.2

> **Histórico.** Estado atual: [RELEASE_REPORT_v3.2.4.md](RELEASE_REPORT_v3.2.4.md).

> **v3.2.3:** a matriz por plataforma, com execuções reais, está em [CROSS_PLATFORM_TEST_REPORT.md](CROSS_PLATFORM_TEST_REPORT.md). As tabelas abaixo são da v3.2.

## Compatibilidade entre versões da Skill

| Recurso | v3.0 | v3.2 | Status |
| --- | --- | --- | --- |
| `SKILL.md` (Anthropic Agent Skills) | Modularizado | Validado + matriz `Claude.ai` vs `Claude Code` | Compatível |
| `modules/model_discovery/` | Filtro + probe básico | + comparação, detecção sem manutenção, proveniência, Releases/Tags | Compatível |
| `modules/update_intelligence/` | Changelog + dep diff + backup | + live probe, API diff, portão de aprovação, listagem e rollback (`dry_run`) | Compatível |
| `modules/hardware_lab/` | Linux `/proc/meminfo` | Multiplataforma Windows 10/11, Linux, macOS + `measured`/`estimated`/`unverified` | Compatível |
| `modules/testing/` | `runner.py` | + `inference_engine.py` (TTS, VC, Watermark) | Compatível |
| `modules/multilingual_lab/` | Multilingual Lab 2.0 | Preservado e integrado ao `pipeline.py` | Compatível |
| `modules/audio_quality/` | Analyzer PCM WAV + A/B | Preservado e integrado ao `inference_engine.py` e `pipeline.py` | Compatível |
| `modules/creator_lab/` | `manifest.py` + `studio_spec.py` | + `pipeline.py` (Chatterbox Studio permanece blueprint) | Compatível |

## Compatibilidade entre ambientes Claude

Consulte [references/claude-skills-env.md](references/claude-skills-env.md) para a matriz completa de `Claude.ai` vs `Claude Code`.

## Compatibilidade entre sistemas operacionais (Hardware Lab)

| Sistema Operacional | Método de leitura de RAM | Status de teste nesta VM |
| --- | --- | --- |
| Linux | `/proc/meminfo` (`measured`) | Testado realmente nesta VM Linux |
| macOS / Darwin | `sysctl -n hw.memsize` + `vm_stat` (`measured`/`estimated`) | Testado apenas com mocks unitários (`UNVERIFIED` em hardware real) |
| Windows 10 / 11 | `ctypes` `GlobalMemoryStatusEx` (`measured`) | Não testado em Windows real (`UNVERIFIED` em hardware real) |

## Compatibilidade entre famílias de modelos Chatterbox

| Origem / Checkpoint | Categoria | drop-in em `0.1.2`? | Observações |
| --- | --- | --- | --- |
| `chatterbox-0.1.2` (EN) | `deprecated` | Sim (baseline) | Arquivado em ago/2026 (MIT). |
| `ChatterboxVC` (`0.1.2`) | `deprecated` | Sim (baseline) | Separado de TTS (`task="vc"`). |
| `Chatterbox Multilingual V3` | `official` | **Não** | `ChatterboxMultilingualTTS` (`mtl_tts`). |
| `Chatterbox-Multilingual-pt-br` | `official` | **Não** | T3 vocab `2454`, S3 vocab `8194`, `s3gen_v3.pt`. |
| `Chatterbox-Multilingual-pt-pt` / `es-es` | `official` | **Não** | Nunca trocar dialeto em silêncio. |
| `Chatterbox-Turbo` (350M) | `official` | **Não** | Issue `#557`: 10/19 tags tokenizadas. |
| `Chatterbox-Nano` (110M) | `official` | **Não** | Foco CPU / edge, inglês. |
| `Chatterbox-Flash` | `experimental` | **Não** | Pacote separado `chatterbox-flash`. |
| `DramaBox` (`ResembleAI/Dramabox`) | `experimental` | **Não** | **Licença LTX-2 Community (não MIT!)**. |
| `community-ptbr-mlx` | `community` | **Não** | Port Apple Silicon (verificar watermark e licença). |
| `community-tts-server` | `community` | **Não** | Wrapper REST/Web UI de terceiros. |
