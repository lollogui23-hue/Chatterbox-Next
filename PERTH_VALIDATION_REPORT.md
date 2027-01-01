# PerTh — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

## Áudio real gerado pelo Chatterbox ([53066141564](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141564), 6 jobs)

| Verificação | Estado |
|---|---|
| Inserção e recuperação em TTS, clonagem e conversão de voz (detecção 1,00) | PASS |
| Recuperação após reamostrar para 16 kHz | PASS |
| Áudio sem marca (mesma semente, marcador desligado): detecção 0,00 | PASS |
| Integridade: mesmo comprimento; SNR marcado x não marcado de 14,7 a 14,9 dB | PASS (critério: > 10 dB) |
| Compatibilidade com `test_watermark_support` do projeto | PASS |
| Audibilidade da marca | HUMAN REVIEW REQUIRED |
| Robustez a MP3, corte, ruído, regravação | NOT TESTED |
| GPU CUDA | NOT TESTED |

## Áudio sintético (tom de 440 Hz)

O teste de ida e volta da validação Python 3.9 ([53063077787](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53063077787)) continua separado e não substitui a tabela acima.

PerTh precisa de `librosa` e `pkg_resources` (`setuptools<82`), que o pacote não declara. A detecção indica que há marca; não prova a origem de um áudio e a ausência dela não prova que o áudio é humano.
