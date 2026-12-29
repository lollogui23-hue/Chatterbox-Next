# Cross-Platform Test Report — Chatterbox Next v3.2

> **v3.2.1:** os status abaixo descrevem a v3.2. A execução real posterior está em [TTS_VALIDATION_REPORT.md](TTS_VALIDATION_REPORT.md).

- **Data:** `2026-12-27`
- **Ambiente efetivamente disponível nesta sessão:** Linux (`x86_64`), Python `3.11.2`, `cpu_only`, sem GPU/CUDA, sem `torch`/`chatterbox-tts`.

## Matriz de validação por sistema operacional

| Sistema Operacional | Identificação OS | Python | RAM | Disco | PyTorch / GPU / CUDA / MPS | Status Geral | Evidência |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Linux** | **PASS** | **PASS** (`3.11.2`) | **PASS** (`/proc/meminfo`, `measured`) | **PASS** (`shutil.disk_usage`) | **BLOCKED** (não instalados) | **PASS** (stdlib) / **BLOCKED** (runtime ML) | Executado realmente nesta VM Linux. |
| **Windows 10 / 11** | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** (`GlobalMemoryStatusEx`) | **UNVERIFIED** | **BLOCKED** | **BLOCKED** (sem máquina Windows) | Código implementado sem `/proc/meminfo`, mas **não** executado em Windows real. |
| **macOS (Apple Silicon / Intel)** | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** (`sysctl` + `vm_stat`) | **UNVERIFIED** | **BLOCKED** | **BLOCKED** (sem máquina macOS) | Caminho `Darwin` validado apenas com mock unitário; **mocks não contam como prova multiplataforma**. |

## Como reproduzir em outras máquinas

Execute em Windows 10/11, Linux ou macOS:

```bash
python3 -m modules.hardware_lab.diagnostics --out reports/hardware_snapshot.json
python3 -m unittest discover -s tests -v
```
