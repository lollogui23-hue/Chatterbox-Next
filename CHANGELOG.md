# Changelog — Chatterbox Next

## v3.2.5 (2027-01-02)

- `ptbr_text.py`: mais rótulos de identificador, inclusive "... é N"; intervalos em reais preservados.
- `generate_with_reference_voice`: consentimento obrigatório e restauração da voz.
- CI: kit de escuta cega, configurações da saudação, robustez do PerTh.
- Testes: 47 → 55.

## v3.2.4 (2027-01-01)

- `ptbr_text.py`: "código/senha/protocolo de X" preserva o número.
- `resolve_device`: fallback explícito para CPU quando a GPU pedida não existe.
- `ci/validate_features.py` e workflow novo: dispositivos, clonagem, conversão de voz e PerTh com modelos reais.
- Saudação: experimento com as quatro combinações T3/S3Gen isolou a falha no T3 do pacote pt-BR. Não corrigida.
- CI: `av<19` para a avaliação automática.
- Relatórios novos: GPU, PerTh, compatibilidade com Claude.
- Testes: 38 → 47.

## v3.2.3 (2026-12-30)

- `ptbr_text.py`: `08:05` isolado é lido como horário; números após rótulos de identificador ficam como escritos.
- Métrica A/B nova (`wer_ref`/`cer_ref`) com referências independentes em `ci/ptbr_references.json`.
- `ci/greeting_probe.py`: investigação da saudação. Sem correção; segue como limitação.
- Corpus com três casos novos; relatório de TTS registra sistema, arquitetura e Python.
- CI: segundo runner ARM64 (`macos-15`), síntese Python 3.9 no ARM64, 5 sementes.
- Novos documentos: `HUMAN_EVALUATION.md`, `KNOWN_LIMITATIONS.md`, `UPGRADE.md`, `RELEASE_REPORT_v3.2.3.md`. Relatórios antigos mantidos como histórico.
- Testes: 33 → 38. Dependências: sem alterações.

## v3.2.2 (2026-12-29)

- Novo `modules/multilingual_lab/ptbr_text.py`: moeda, horas, datas, decimais, porcentagens, cardinais, ordinais e abreviações em pt-BR, sem dependências.
- `normalizer.analyze_and_chunk` aplica a normalização em `pt-BR` (desative com `expand_numbers=False` ou `--no-expand-numbers`); o campo `original` não muda.
- `validate_tts_real.py`: normaliza no modo `ptbr` (`--no-normalize`, `--seed`); registra o texto falado.
- Comparação de áudio com e sem normalização no CI. Ver `PTBR_NORMALIZATION_REPORT.md`.
- Dependências do macOS Intel: sem alterações.

## v3.2.1 (2026-12-29)

- Síntese real executada em Linux, Windows e macOS (ARM64 e Intel); pt-BR no Linux. Ver `TTS_VALIDATION_REPORT.md`.
- Novo `scripts/install_chatterbox_intel_mac.py` (torch 2.2.2 no macOS Intel).
- `scripts/validate_tts_real.py`: importa só o necessário ao modo (corrige 0.1.2), modo `ptbr`, etapas separadas no relatório, falha em áudio mudo.
- `scripts/validate_watermark_perth.py` mostra o erro real de importação.

## v3.2.0 (2026-12-27)

### Adicionado
- **Scripts reproduzíveis de validação real (`scripts/`):**
  - `scripts/validate_tts_real.py`: validação TTS real sem auto-download (`--allow-download`).
  - `scripts/validate_ptbr_real.py`: corpus `pt-BR` com 7 categorias (curtas, longas, pontuação/acentuação, números/moeda, datas/horas, perguntas e homógrafos), separando preflight automático de áudio real e escuta humana.
  - `scripts/validate_watermark_perth.py`: verifica `PerthImplicitWatermarker` e detecta o bug real `setuptools >= 82` (`pkg_resources` removido; issues `#480` e `Perth #23`).
- **Relatórios obrigatórios da v3.2:** `PTBR_VALIDATION_REPORT.md`, `CROSS_PLATFORM_TEST_REPORT.md`, `UPSTREAM_INTEGRATION_REPORT.md`, `INFERENCE_REPORT.md`, `VOICE_CONVERSION_REPORT.md`, `WATERMARK_REPORT.md`.
- **Verificação online real (via pesquisa web em `2026-12-27`):**
  - Metadata oficial verificada de `ResembleAI/Chatterbox-Multilingual-pt-br` (step `137400`, `292` tensors, `2.143.990.296` bytes, SHA-256 `074aaf65255eb9cb960288f7cc72e09d3b5008f6e0b14868c0d4e5b0bd7cbb6c`).
  - Histórico completo PyPI `chatterbox-tts` (`0.1` a `0.1.7`, `2026-03-26`) e lacuna documentada (`nano=True` / `t3_model="v3"` apenas no GitHub source `ab55923`).
- **Testes automatizados (`tests/test_chatterbox_next_v3_2.py`):** 4 novos testes (total: **29 testes**).

### Preservado
- Todos os módulos da v3.0 e v3.1, 13 testes v3.0 e 12 testes v3.1.

## v3.1.0 (2026-12-27)

### Adicionado
- **Live Model Discovery Engine (`modules/model_discovery/discovery.py`, `catalog.json` v3.1.0):**
  - Novos metadados padronizados por modelo: `developer`, `version`, `last_updated`, `dependencies`, `confidence_level`, `maintenance_status`, `category` (`official`/`community`/`experimental`/`deprecated`) e `provenance`.
  - Comparação lado a lado de modelos (`compare_models` / `--compare`).
  - Detecção de modelos arquivados/sem manutenção aparente (`detect_unmaintained` / `--stale-report`).
  - Probe online sob demanda expandido para GitHub Releases e Tags.
- **Live Update Monitor (`modules/update_intelligence/monitor.py`, `backup_guard.py`):**
  - `probe_live_updates()` sob demanda (GitHub Releases, Tags, Commits e PyPI).
  - `detect_api_changes()` para detectar APIs removidas ou modificadas.
  - `generate_compatibility_report()` com portão explícito de aprovação (`approval_required_before_applying`).
  - `list_backups()` e `rollback_from_backup()` com `dry_run=True` por padrão e validação SHA-256.
- **Cross-Platform Hardware & Performance Lab (`modules/hardware_lab/diagnostics.py`):**
  - Leitura de RAM multiplataforma sem depender exclusivamente de `/proc/meminfo`: Linux (`/proc/meminfo`), macOS (`sysctl` + `vm_stat`) e Windows 10/11 (`ctypes` `GlobalMemoryStatusEx`).
  - Separação explícita entre valores `measured`, `estimated` e `unverified` (`unverified_fields`).
  - Estimativa de compatibilidade (`estimate_model_compatibility`) e lista de dependências ausentes.
- **Real Inference Testing Engine (`modules/testing/inference_engine.py`):**
  - Testes estruturados para TTS, Voice Conversion e Watermark com status estritos (`PASS`/`FAIL`/`BLOCKED`/`UNVERIFIED`).
  - Bloqueio de download automático de pesos (`allow_download=False`), exigência de consentimento para VC e não-suposição de suporte a watermark.
- **Integração entre módulos (`modules/creator_lab/pipeline.py`):**
  - Orquestrador unificado conectando Discovery → Update Monitor → Hardware Lab → Multilingual Lab → Inference Engine → Audio Quality Lab.
- **Compatibilidade Claude Skills (`references/claude-skills-env.md`):**
  - Matriz explícita de diferenças e permissões entre `Claude.ai` e `Claude Code`.
- **Testes automatizados (`tests/test_chatterbox_next_v3_1.py`):**
  - 12 novos testes unitários/integração preservando os 13 testes da v3.0.

### Preservado
- Todos os módulos e dados da v3.0 (`model_discovery`, `update_intelligence`, `hardware_lab`, `multilingual_lab`, `creator_lab`, `audio_quality`, `testing`, `references/`).
- `Chatterbox Studio` mantido honestamente como blueprint arquitetural (`architecture_blueprint_only`).

## v3.0.0 (2026-12-26)
- Evolução modular da v2 com 7 módulos stdlib-only, catálogo inicial (12 entradas), Multilingual Lab 2.0, Creator Lab 2.0, Audio Quality Lab, suíte de validação e 13 testes unitários.
