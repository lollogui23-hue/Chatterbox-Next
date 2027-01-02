# Cross-Platform Test Report — Chatterbox Next v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

| Sistema | 55 testes | TTS real (inglês) | Clonagem / conversão / PerTh |
|---|---|---|---|
| Linux (Ubuntu) | PASS (3.9, 3.13) | PASS | PASS (3.10, 3.11, 3.12) |
| Windows Server 2025 | PASS (3.9, 3.13) | PASS (3.11) | PASS (3.11) |
| macOS Apple Silicon | PASS (3.9, 3.13) | PASS (3.9 e 3.11) | PASS (3.11), MPS PASS |
| macOS Intel | PASS (3.9, 3.13) | EXPERIMENTAL (3.11) · BLOCKED (3.9) | EXPERIMENTAL (3.11) |
| Windows 10/11 de desktop | NOT TESTED | NOT TESTED | NOT TESTED |

Runs: [53325562238](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562238), [53325562187](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562187), [53325562175](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562175), [53325562244](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562244).

No Python 3.9, a síntese real no Windows não é exercida pelo script (`BLOCKED`, só Linux e Apple Silicon).

## macOS Intel: EXPERIMENTAL, sem suporte oficial

`chatterbox-tts` 0.1.2 pede `torch==2.6.0`, que não tem pacote para macOS x86_64. O caminho de `scripts/install_chatterbox_intel_mac.py` usa torch 2.2.2 com NumPy 1.26.4 e deixa conflitos no `pip check`. No Python 3.9 o import do Chatterbox falha (BLOCKED). Nada foi forçado.

---

# Histórico — versões anteriores (não é o estado atual)

## Cross-Platform Test Report — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

| Plataforma | Python | Testes (47) | Inferência real (TTS) | Clonagem / VC / PerTh | Classificação |
|---|---|---|---|---|---|
| Linux x86_64 | 3.9 | PASS | PASS | NOT TESTED | PASS (TTS) |
| Linux x86_64 | 3.10 | NOT TESTED | PASS | PASS | PASS (inferência) |
| Linux x86_64 | 3.11 | NOT TESTED | PASS | PASS | PASS (inferência) |
| Linux x86_64 | 3.12 | NOT TESTED | PASS | PASS | PASS (inferência) |
| Linux x86_64 | 3.13 | PASS | NOT TESTED | NOT TESTED | só testes unitários |
| Windows Server 2025 x64 | 3.9 | PASS | NOT TESTED | NOT TESTED | testes, instalação e importação |
| Windows Server 2025 x64 | 3.11 | NOT TESTED | PASS | PASS | PASS (inferência) |
| Windows Server 2025 x64 | 3.13 | PASS | NOT TESTED | NOT TESTED | só testes unitários |
| **Windows 10 / 11 (desktop)** | — | NOT TESTED | NOT TESTED | NOT TESTED | NOT TESTED |
| macOS Apple Silicon | 3.9 | PASS | PASS | NOT TESTED | PASS (TTS) |
| macOS Apple Silicon | 3.11 | NOT TESTED | PASS | PASS | PASS (inferência) |
| macOS Apple Silicon | 3.13 | PASS | NOT TESTED | NOT TESTED | só testes unitários |
| macOS Intel | 3.9 | PASS | BLOCKED | BLOCKED | BLOCKED |
| macOS Intel | 3.11 | NOT TESTED | PASS | PASS | EXPERIMENTAL |
| macOS Intel | 3.13 | PASS | NOT TESTED | NOT TESTED | só testes unitários |

Os runners "Windows" são Windows Server. O Python 3.9 se identifica como "Windows-10" nessa imagem, mas não é um Windows 10 de desktop.

### macOS Intel: EXPERIMENTAL, sem suporte oficial

- `chatterbox-tts==0.1.2` exige `torch==2.6.0`, sem pacote para macOS x86_64.
- `scripts/install_chatterbox_intel_mac.py` instala `torch`/`torchaudio` 2.2.2 e NumPy 1.26.4 de forma explícita. `pip check` acusa os dois conflitos.
- Nesse ambiente, TTS, clonagem, conversão e PerTh passaram em Python 3.11. Isso não cobre o restante da biblioteca.
- Em Python 3.9 o pacote não é instalado pela validação: BLOCKED.

Versões de NumPy resolvidas nos testes de recursos: 2.2.6 (3.10), 2.4.6 (3.11), 2.5.5 (3.12), 1.26.4 (Intel). `torch` 2.6.0 fora do Intel; `transformers` 4.46.3.

---

## Resultado histórico — v3.2.3 e anteriores

Mantido como foi publicado. Onde divergir do texto acima, vale o texto acima.

### Cross-Platform Test Report — Chatterbox Next v3.2.3

Data: 2026-12-30 (horário de Brasília) · CPU em todos os casos · Cada célula vem de um job da própria plataforma.

Legenda: **APROVADO** (testado e aprovado) · **REPROVADO** (testado e reprovado) · **BLOQUEADO** (infraestrutura) · **NÃO TESTADO** · **HISTÓRICO** (resultado de versão anterior).

#### Matriz (commit `2d2c7c2`: [52875932864](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932864), [52875932781](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932781), [52875932785](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932785))

| Plataforma | Python | Testes (38) | Instalação do 0.1.2 | Importação | Inferência real (inglês) |
|---|---|---|---|---|---|
| Linux x86_64 | 3.9 | APROVADO | APROVADO | APROVADO | APROVADO |
| Linux x86_64 | 3.11 | NÃO TESTADO | APROVADO | APROVADO | APROVADO |
| Linux x86_64 | 3.13 | APROVADO | NÃO TESTADO | NÃO TESTADO | NÃO TESTADO |
| Windows x64 | 3.9 | APROVADO | APROVADO | APROVADO | NÃO TESTADO |
| Windows x64 | 3.11 | NÃO TESTADO | APROVADO | APROVADO | APROVADO |
| Windows x64 | 3.13 | APROVADO | NÃO TESTADO | NÃO TESTADO | NÃO TESTADO |
| macOS ARM64 | 3.9 (`macos-latest` e `macos-15`) | APROVADO | APROVADO | APROVADO | APROVADO (`b34d452`) |
| macOS ARM64 | 3.11 (`macos-latest` e `macos-15`) | NÃO TESTADO | APROVADO | APROVADO | APROVADO |
| macOS ARM64 | 3.13 (`macos-latest`) | APROVADO | NÃO TESTADO | NÃO TESTADO | NÃO TESTADO |
| macOS Intel | 3.9 | APROVADO | REPROVADO (sem `torch` 2.6.0) | BLOQUEADO por dependência | NÃO TESTADO |
| macOS Intel | 3.11 | NÃO TESTADO | Experimental: instala com conflito | APROVADO | APROVADO (experimental) |
| macOS Intel | 3.13 | APROVADO | NÃO TESTADO | NÃO TESTADO | NÃO TESTADO |

A inferência ARM64 com Python 3.9 vem da execução [52883967969](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52883967969) (commit `b34d452`, que só mudou `ci/validate_py39.py`), aprovada nos cinco runners. Os workflows de testes e TTS disparados por esse commit foram cancelados por mim, para não repetir o que não mudou.

pt-BR (pacote específico): só Linux x86_64, Python 3.11. GPU (CUDA/MPS): NÃO TESTADO em todas.

#### macOS Intel

Configuração experimental, **sem suporte oficial**: `scripts/install_chatterbox_intel_mac.py`, com `torch`/`torchaudio` 2.2.2 e NumPy 1.26.4 (nenhuma dependência mudou nesta versão).

`pip check` no job de síntese:

```
chatterbox-tts 0.1.2 has requirement torch==2.6.0, but you have torch 2.2.2.
chatterbox-tts 0.1.2 has requirement torchaudio==2.6.0, but you have torchaudio 2.2.2.
```

Causa: o 0.1.2 fixa `torch==2.6.0`, e não há pacote do 2.6.0 para macOS x86_64 (o último é 2.2.2). Versões 0.1.4 ou mais novas exigem Python 3.10+; a 0.1.3 não foi instalada nem testada. Uma frase sintetizada com sucesso não prova que o restante da biblioteca funciona com 2.2.2.

#### Disponibilidade de runners (infraestrutura, não código)

| Quando | Job | Resultado |
|---|---|---|
| v3.2.2, 2026-12-29 | `macos-latest` (3.9, validação 3.9, síntese) | BLOQUEADO: cancelado três vezes sem executar passos |
| v3.2.3, 1ª rodada (`9bb9828`) | `macos-15` | BLOQUEADO: sem runner |
| v3.2.3, 1ª rodada | `macos-latest` | APROVADO |
| v3.2.3, `2d2c7c2` | `macos-latest` e `macos-15` | APROVADO |

---

### Resultado histórico — v3.2 (2026-12-27)

Mantido como foi publicado; não descreve o estado atual.

#### Cross-Platform Test Report — Chatterbox Next v3.2

> **v3.2.1:** os status abaixo descrevem a v3.2. A execução real posterior está em [TTS_VALIDATION_REPORT.md](TTS_VALIDATION_REPORT.md).

- **Data:** `2026-12-27`
- **Ambiente efetivamente disponível nesta sessão:** Linux (`x86_64`), Python `3.11.2`, `cpu_only`, sem GPU/CUDA, sem `torch`/`chatterbox-tts`.

##### Matriz de validação por sistema operacional

| Sistema Operacional | Identificação OS | Python | RAM | Disco | PyTorch / GPU / CUDA / MPS | Status Geral | Evidência |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Linux** | **PASS** | **PASS** (`3.11.2`) | **PASS** (`/proc/meminfo`, `measured`) | **PASS** (`shutil.disk_usage`) | **BLOCKED** (não instalados) | **PASS** (stdlib) / **BLOCKED** (runtime ML) | Executado realmente nesta VM Linux. |
| **Windows 10 / 11** | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** (`GlobalMemoryStatusEx`) | **UNVERIFIED** | **BLOCKED** | **BLOCKED** (sem máquina Windows) | Código implementado sem `/proc/meminfo`, mas **não** executado em Windows real. |
| **macOS (Apple Silicon / Intel)** | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** (`sysctl` + `vm_stat`) | **UNVERIFIED** | **BLOCKED** | **BLOCKED** (sem máquina macOS) | Caminho `Darwin` validado apenas com mock unitário; **mocks não contam como prova multiplataforma**. |

##### Como reproduzir em outras máquinas

Execute em Windows 10/11, Linux ou macOS:

```bash
python3 -m modules.hardware_lab.diagnostics --out reports/hardware_snapshot.json
python3 -m unittest discover -s tests -v
```
