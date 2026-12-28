# Migration Guide — Chatterbox Next v3.1 → v3.2

A v3.2 é 100% aditiva e compatível com a v3.1: adiciona `scripts/validate_*.py`, 6 relatórios técnicos obrigatórios, metadados verificados de `ResembleAI/Chatterbox-Multilingual-pt-br` e 4 novos testes (`tests/test_chatterbox_next_v3_2.py`).

Faça backup SHA-256 antes de atualizar usando `modules.update_intelligence.backup_guard`.

---

# Migration Guide — Chatterbox Next v3.0 → v3.1

## 1. Backup antes de atualizar

```bash
python3 -m modules.update_intelligence.backup_guard /caminho/para/chatterbox-next --backup-dir backups --label pre-v3.1
```

Guarde o arquivo `.zip` e o `.manifest.json` gerados com hash SHA-256.

## 2. O que muda da v3.0 para a v3.1

| Área | v3.0 | v3.1 | Quebra compatibilidade? |
| --- | --- | --- | --- |
| `catalog.json` | 12 entradas sem `provenance`/`confidence_level`/`category` | 12 entradas enriquecidas mantendo campos originais | Não |
| `discovery.py` | Filtro + probe básico | + `compare_models`, `detect_unmaintained`, `--category`, Releases/Tags | Não |
| `monitor.py` | Changelog + dep diff | + `probe_live_updates`, `detect_api_changes`, `generate_compatibility_report` | Não |
| `backup_guard.py` | Backup + verify | + `list_backups`, `rollback_from_backup` (`dry_run=True`) | Não |
| `diagnostics.py` | RAM apenas `/proc/meminfo` | Multiplataforma Linux / macOS / Windows + `measurement_type` | Não |
| `testing/` | `runner.py` | + `inference_engine.py` (TTS, VC, Watermark) integrado ao `runner.py` | Não |
| `creator_lab/` | `manifest.py` + `studio_spec.py` | + `pipeline.py` (orquestração entre módulos) | Não |

## 3. Rollback seguro

Sempre teste primeiro em modo simulação (`dry_run`):

```bash
python3 -m modules.update_intelligence.backup_guard --rollback backups/<arquivo>.manifest.json --target-dir /caminho/para/chatterbox-next
```

Somente após revisar a lista de arquivos, aplique com `--execute`:

```bash
python3 -m modules.update_intelligence.backup_guard --rollback backups/<arquivo>.manifest.json --target-dir /caminho/para/chatterbox-next --execute
```
