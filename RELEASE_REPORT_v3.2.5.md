# Relatório final — Chatterbox Next v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

Branch `release/v3.2.5`, criada a partir de `4cd799c` (v3.2.4). Sem merge em `main`. Continua sendo uma Claude Skill.

| Item | Estado |
|---|---|
| Testes unitários (47 preservados + 8 novos = 55) | PASS |
| Integridade do ZIP e inventário (`MANIFEST.sha256`) | PASS |
| Normalização pt-BR (texto) | PASS |
| "Olá, tudo bem?" no pacote pt-BR | FAIL |
| Qualidade auditiva | HUMAN REVIEW REQUIRED |
| Voice Cloning e restauração de voz / Voice Conversion | PASS técnico em CPU |
| PerTh em fala gerada | PASS; pode perder a marca com ruído a 10 dB |
| MPS (TTS) / fallback para CPU | PASS |
| CUDA | NOT TESTED |
| Windows 10/11 desktop | NOT TESTED |
| macOS Intel | EXPERIMENTAL (3.11) · BLOCKED (3.9) |
| TTS inglês em ARM no workflow de TTS | NOT TESTED (sem runner); PASS em dois outros workflows |
| Claude.ai / Claude Code | NOT TESTED |

## O que mudou em relação à v3.2.4

1. Identificadores falados ("o código é 4455") deixam de virar quantidade; "R$ 10-20" deixa de ser corrompido.
2. `generate_with_reference_voice`: consentimento e restauração da voz, inclusive após erro.
3. Kit de escuta cega com 180 áudios e chave separada.
4. Experimento de configurações de inferência na saudação: nenhuma corrigiu.
5. Medição de robustez do PerTh.
