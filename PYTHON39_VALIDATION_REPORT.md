# Validação real em Python 3.9 — Chatterbox Next v3.2

> **Histórico.** Estado atual: [RELEASE_REPORT_v3.2.4.md](RELEASE_REPORT_v3.2.4.md).

> **v3.2.3 (2026-12-30):** nova execução nos cinco runners ([52875932781](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932781); síntese ARM64 em [52883967969](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52883967969)). Resultado atual em [CROSS_PLATFORM_TEST_REPORT.md](CROSS_PLATFORM_TEST_REPORT.md). O texto abaixo é histórico.

Data: 2026-12-28 · Commit testado: `5c774a0` · [Execução no GitHub Actions](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52402948238)

Job independente: `.github/workflows/python39-validation.yml` + `ci/validate_py39.py`, no branch `validation/python39`.

## Resultado por sistema

| Sistema | PASS | INCOMPATIBLE | WARN | BLOCKED | FAIL |
|---|---|---|---|---|---|
| Ubuntu 24.04 x64 | 65 | 2 | 1 | 0 | 0 |
| Windows x64 | 64 | 1 | 1 | 1 | 0 |
| macOS 26 ARM64 | 64 | 1 | 1 | 1 | 0 |
| macOS 15 Intel x64 | 61 | 4 | 1 | 2 | 0 |

As contagens incluem instalação, imports, testes e comandos; não são o número de testes unitários.

## Verificado em execução

- 29 testes unitários e suíte de validação.
- Import de todos os módulos de `modules/` e `scripts/`, e execução das ferramentas de linha de comando.
- `torch`: operação de matriz (2.6.0; 2.2.2 no Intel).
- `torchaudio`: gravação e leitura de WAV, analisado pelo projeto.
- `safetensors` e `torch`: comparação de checkpoints reais (arquivos pequenos gerados no teste).
- PerTh: watermark aplicado e detectado (1.00 com marca, 0.00 sem).
- Síntese em inglês com `chatterbox-tts` 0.1.2 (CPU), pelo motor de inferência do projeto, **somente no Ubuntu**: WAV de 24 kHz sem clipping, RTF 22,0.

## Incompatibilidades (evidência nos logs da execução)

| Item | Onde | Evidência do pip |
|---|---|---|
| `chatterbox-tts` 0.1.4 a 0.1.7 | todos | `Requires-Python >=3.10` |
| `torch==2.6.0`, `torchaudio==2.6.0` | macOS Intel | versões disponíveis terminam em 2.2.2 |
| `chatterbox-tts` 0.1.2 | macOS Intel | `No matching distribution found for torch==2.6.0` |

Metadados do PyPI: as versões mais novas de `torch` e `transformers`/`diffusers` exigem Python 3.11 ou superior; `torchaudio`, 3.10.

## Problemas encontrados no projeto (não corrigidos)

1. `scripts/validate_tts_real.py` importa `chatterbox.mtl_tts` mesmo no modo `original`; com 0.1.2 retorna `BLOCKED` (`No module named 'chatterbox.mtl_tts'`). O próprio script declara Python >= 3.10.
2. `modules/model_discovery/checkpoint_diff.py` compara `F32` (safetensors) com `torch.float32` e acusa diferença de dtype em tensores idênticos.
3. `scripts/validate_watermark_perth.py` atribui o watermarker `None` ao `setuptools>=82` mesmo quando a causa é outra: no Intel, com `setuptools` 79, faltava `librosa`.

## Não verificado

- Síntese em Windows e macOS.
- Síntese multilíngue/pt-BR, conversão de voz e GPU.
- `chatterbox-tts` 0.1.3 (o PyPI declara `>=3.9`, mas não foi instalado).
- Qualidade do áudio por ouvinte humano.
