# Model Catalog — Chatterbox Next v3.2

Snapshot local: `2026-12-27` (`catalog_version: 3.2.0`). Fonte estruturada: `modules/model_discovery/catalog.json`.

> **Aviso upstream:** `resemble-ai/chatterbox` foi marcado como pesquisa aposentada (MIT, sem manutenção oficial ativa) em agosto de 2026. Toda entrada carrega `provenance` e `confidence_level` (`high`, `medium`, `low`).

## Classificação explícita

- **Oficiais (`official`):** publicados por `ResembleAI`.
- **Comunitários (`community`):** ports/wrappers de terceiros — exigem auditoria antes de uso em produção.
- **Experimentais (`experimental`):** arquiteturas irmãs ou pacotes separados (`chatterbox-flash`, `DramaBox`).
- **Descontinuados / Arquivados (`deprecated`):** baselines históricas sem manutenção ativa (`0.1.2`).

## Entradas do catálogo

| ID | Desenvolvedor | Origem / Categoria | Idiomas | Tarefas | Licença | Confiança | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `chatterbox-original-0.1.2` | ResembleAI | `official` / `deprecated` | `en` | `tts` | MIT | `high` | `archived_research` |
| `chatterbox-vc-0.1.2` | ResembleAI | `official` / `deprecated` | `language_agnostic_audio` | `vc` | MIT | `high` | `archived_research` |
| `chatterbox-multilingual-v3` | ResembleAI | `official` / `official` | 21+ base (25 c/ dialetos) | `tts` | MIT | `medium` | `archived_research` |
| `chatterbox-multilingual-pt-br` | ResembleAI | `official` / `official` | `pt-BR` | `tts` | verify_model_card | `medium` | `archived_research` |
| `chatterbox-multilingual-pt-pt` | ResembleAI | `official` / `official` | `pt-PT` | `tts` | verify_model_card | `medium` | `archived_research` |
| `chatterbox-multilingual-es-es` | ResembleAI | `official` / `official` | `es-ES` | `tts` | verify_model_card | `medium` | `archived_research` |
| `chatterbox-turbo` | ResembleAI | `official` / `official` | `en` | `tts` | MIT | `medium` | `archived_research` |
| `chatterbox-nano` | ResembleAI | `official` / `official` | `en` | `tts` | MIT | `medium` | `archived_research` |
| `chatterbox-flash` | ResembleAI | `official` / `experimental` | `en` | `tts` | verify_model_card | `low` | `archived_research` |
| `dramabox-ltx23` | ResembleAI | `official_sibling` / `experimental` | `en` | `tts` | LTX-2 Community | `medium` | `verify_upstream` |
| `community-ptbr-mlx` | theoracleguy | `community` / `community` | `pt-BR` | `tts` | verify_model_card | `low` | `community_maintained` |
| `community-tts-server` | devnen | `community` / `community` | `en` / backend | `tts` | verify_repo | `medium` | `community_maintained` |

## Comandos úteis

```bash
python3 -m modules.model_discovery.discovery --category community
python3 -m modules.model_discovery.discovery --compare chatterbox-original-0.1.2 chatterbox-multilingual-pt-br
python3 -m modules.model_discovery.discovery --stale-report
python3 -m modules.model_discovery.discovery --online   # somente sob demanda com internet
```
