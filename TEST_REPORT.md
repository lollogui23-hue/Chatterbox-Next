# Test Report — Chatterbox Next v3.2.3

Data: 2026-12-30 (horário de Brasília; 2026-12-31 UTC) · Commit `2d2c7c2` · Python 3.9 com síntese ARM64: `b34d452`.

Legenda: **APROVADO** (testado e aprovado) · **REPROVADO** (testado e reprovado) · **BLOQUEADO** (infraestrutura) · **NÃO TESTADO** · **HISTÓRICO** (resultado de versão anterior).

| Verificação | Status | Evidência |
|---|---|---|
| 38 testes unitários (33 anteriores, sem remoção, + 5 novos) em 9 combinações de sistema e Python | APROVADO | [52875932864](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932864) |
| Validação real em Python 3.9 (5 jobs) | APROVADO, com as ressalvas abaixo | [52875932781](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932781) |
| Estrutura da Skill: frontmatter, caminhos do `SKILL.md`, arquivos obrigatórios | APROVADO | testes v3.1 e v3.2.3 |
| Normalização ligada e desligada | APROVADO | testes v3.2.2 e v3.2.3 |
| Síntese real em inglês, `chatterbox-tts` 0.1.2, CPU, Python 3.11, 5 sistemas | APROVADO (uma frase por sistema) | [52875932785](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932785) |
| Áudio pt-BR | ver `TTS_VALIDATION_REPORT.md`; saudação **REPROVADA** | [52875932785](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932785) |
| Escuta humana | NÃO TESTADO (`UNVERIFIED`) | `HUMAN_EVALUATION.md` |
| GPU (CUDA/MPS), Voice Conversion, clonagem, Turbo, Nano | NÃO TESTADO | — |

## Ressalvas

- Python 3.9 no macOS Intel: `chatterbox-tts` não é instalado (sem `torch` 2.6.0), então a importação fica BLOQUEADA por dependência e o `pip check` desse job não mostra o conflito. O job é "success" porque registra isso, não porque o modelo funcione.
- `checkpoint_diff` continua apontando falsa diferença de dtype (`F32` x `torch.float32`): achado conhecido, não corrigido.
- A marca d'água PerTh passou num teste de ida e volta em um tom sintético (Python 3.9); não foi testada em áudio gerado.

## Histórico resumido

| Versão | Data | Testes | Observação |
|---|---|---|---|
| v3.2 | 2026-12-27 | 29, só Linux | runtime ML bloqueado |
| v3.2.1 | 2026-12-29 | 29, 10 combinações | síntese real nos quatro sistemas |
| v3.2.2 | 2026-12-29 | 33 | ARM64 parcialmente sem runner |
| v3.2.3 | 2026-12-30 | 38 | este relatório |

---

# Resultado histórico — v3.2 (2026-12-27)

Mantido como foi publicado; não descreve o estado atual.

## Test Report — Chatterbox Next v3.2

> **v3.2.1:** os status abaixo descrevem a v3.2. A execução real posterior está em [TTS_VALIDATION_REPORT.md](TTS_VALIDATION_REPORT.md).

- **Executado em:** `2026-12-27T19:14:42Z`
- **Baseline v3.1 (reexecutada nesta sessão):** `25/25` testes unitários `PASS` (`0.061s`).
- **Ambiente real da VM:** Linux `x86_64`, Python `3.11.2`, perfil `cpu_only`, leitura de RAM via `/proc/meminfo`, sem GPU/CUDA, sem saída de rede no shell, sem `chatterbox-tts` / `torch` / `resemble-perth`.
- **Resumo geral v3.2 (`reports/validation_report.json`):**
  - `PASS`: **4** (incluindo **29/29** testes unitários/integração em `0.065s`: 13 v3.0 + 12 v3.1 + 4 v3.2)
  - `FAIL`: **0**
  - `BLOCKED`: **6**
  - `UNVERIFIED`: **1**

### Verificação online externa (via pesquisa web, fora da VM)

- **Status:** **PASS** em `2026-12-27` (ver `UPSTREAM_INTEGRATION_REPORT.md`).
- Dados reais confirmados: `resemble-ai/chatterbox` arquivado em ago/2026 (MIT, tag `v0.1.2` / `eb90621`, master `ab55923`), PyPI `chatterbox-tts` `0.1.7` (`2026-03-26`), Hugging Face `ResembleAI/Chatterbox-Multilingual-pt-br` (`2.143.990.296` bytes, `292` tensors, SHA-256 `074aaf65255eb9cb960288f7cc72e09d3b5008f6e0b14868c0d4e5b0bd7cbb6c`), bug `setuptools >= 82` / `resemble-perth` `1.0.1` (`#480`, `Perth #23`).

### Separação por tipo de teste

| Tipo | Quantidade / Status | Detalhes |
| --- | --- | --- |
| Unitários e integração (stdlib/mocks) | **29 PASS / 0 FAIL** | 13 v3.0 + 12 v3.1 + 4 v3.2. |
| Inferência TTS real (modelo real) | **BLOCKED** | Ver `INFERENCE_REPORT.md` e `scripts/validate_tts_real.py`. |
| Validação `pt-BR` (áudio real / escuta) | Preflight **PASS** / Áudio **BLOCKED** / Escuta **UNVERIFIED** | Ver `PTBR_VALIDATION_REPORT.md`. |
| Voice Conversion real (`ChatterboxVC`) | **BLOCKED** | Ver `VOICE_CONVERSION_REPORT.md`. |
| Watermark PerTh (runtime) | **BLOCKED** | Ver `WATERMARK_REPORT.md` e `scripts/validate_watermark_perth.py`. |
| Multiplataforma real | Linux **PASS** (stdlib) / Windows & macOS **BLOCKED** | Ver `CROSS_PLATFORM_TEST_REPORT.md`. |
