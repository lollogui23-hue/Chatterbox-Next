> **Histórico.** Estado atual: `RELEASE_REPORT_v3.2.5.md`.

# Relatório final — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

Branch `release/v3.2.4`. Nada foi mesclado em `main`. Continua sendo uma Claude Skill.

| Área | Estado |
|---|---|
| Testes unitários (38 preservados + 9 novos = 47) | PASS |
| TTS real em inglês | PASS (uma frase por runner) |
| Normalização pt-BR (texto) | PASS |
| Áudio pt-BR, saudação | FAIL |
| Qualidade auditiva | HUMAN REVIEW REQUIRED |
| MPS (TTS) / fallback para CPU | PASS |
| CUDA | NOT TESTED |
| Voice Cloning / Voice Conversion (modelo externo) | PASS técnico em CPU |
| PerTh em áudio gerado | PASS |
| macOS Intel | EXPERIMENTAL (3.11) · BLOCKED (3.9) |
| Windows 10/11 desktop | NOT TESTED |
| Claude.ai / Claude Code | NOT TESTED |

Detalhes: `TEST_REPORT.md`, `CROSS_PLATFORM_TEST_REPORT.md`, `PTBR_NORMALIZATION_REPORT.md`, `TTS_VALIDATION_REPORT.md`, `GPU_VALIDATION_REPORT.md`, `VOICE_CONVERSION_REPORT.md`, `PERTH_VALIDATION_REPORT.md`, `CLAUDE_COMPATIBILITY_REPORT.md`, `KNOWN_LIMITATIONS.md`, `UPGRADE.md`, `MANIFEST.sha256`.
