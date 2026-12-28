# Hardware Guide — Chatterbox Next v3.2 (Multiplataforma)

O **Hardware & Performance Lab** (`modules/hardware_lab/diagnostics.py`) usa apenas biblioteca padrão do Python 3.9+ e adapta a detecção de memória e sistema conforme o SO:

| Sistema Operacional | Método de RAM | Tipo de dado | Observação |
| --- | --- | --- | --- |
| **Linux** | `/proc/meminfo` (`MemTotal` / `MemAvailable`) | `measured` | Validado em ambiente Linux real. |
| **macOS (Darwin)** | `sysctl -n hw.memsize` + `vm_stat` | `measured_total_estimated_available` | Total medido; disponível estimado pelas páginas livres/inativas/especulativas. |
| **Windows 10 / 11** | `ctypes.windll.kernel32.GlobalMemoryStatusEx` | `measured` | Zero dependências externas. |
| **Outros / falha** | N/A | `unverified` | Registrado explicitamente em `unverified_fields`. |

## Perfis de execução e recomendações

- **NVIDIA CUDA (`>= 8 GB` VRAM):** ideal para `Multilingual V3`, `pt-BR` e `Turbo`. Teste `BF16`/`FP16` vs `FP32` em áudios curtos.
- **NVIDIA CUDA limitada (`< 6 GB` VRAM):** mantenha `batch_size = 1`, use chunking e prefira `Turbo` (350M, EN) ou `Nano` (110M, EN).
- **Apple Silicon (MPS):** teste fallback de operadores para CPU; ports comunitários MLX devem ser auditados separadamente.
- **CPU-only:** modelos ~500M (`pt-BR` / `Multilingual V3`) serão lentos. Para inglês rápido em CPU, considere `Chatterbox-Nano` (110M).

## Medições reais vs estimativas

- `ram`, `disk`, `nvidia_smi` e `torch.cuda.mem_get_info` são marcados como `measured` quando obtidos diretamente do sistema.
- `compatibility_estimate` é **sempre** marcado como `estimated`. Compatibilidade real de inferência só é confirmada por `modules.testing.inference_engine`.
- Nenhuma GPU ou biblioteca ausente é declarada como testada.

## Executar diagnóstico

```bash
python3 -m modules.hardware_lab.diagnostics --out reports/hardware_snapshot.json
```
