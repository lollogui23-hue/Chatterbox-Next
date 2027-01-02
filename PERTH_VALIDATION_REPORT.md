# PerTh — Chatterbox Next v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

Detecção na voz padrão, clonada e convertida: PASS. Áudio gerado sem marca: não detectado (SNR marcado x sem marca 14,7–14,9 dB).

## Robustez medida em fala real gerada ([53325562175](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562175), 6 jobs; 1.0 = detectada)

| Transformação | Com marca | Sem marca |
|---|---|---|
| original | 1.0 | 0.0 |
| resample 8000 | 1.0 | 0.0 |
| resample 16000 | 1.0 | 0.0 |
| resample 22050 | 1.0 | 0.0 |
| resample 44100 | 1.0 | 0.0 |
| MP3 | 1.0 | 0.0 |
| OGG | 1.0 | 0.0 |
| white noise SNR 30 dB | 1.0 | 0.0 |
| white noise SNR 20 dB | 1.0 | 0.0 |
| white noise SNR 10 dB | 0.0 / 1.0 | 0.0 |
| gain -12 dB | 1.0 | 0.0 |
| first half | 1.0 | 0.0 |
| first quarter | 1.0 | 0.0 |
| middle 1 s | 1.0 | 0.0 |

Com ruído branco a 10 dB de SNR a detecção variou entre jobs: em parte deles a marca se perdeu. O resultado vale para uma frase em inglês por plataforma, não para AAC, regravação por microfone ou ataques deliberados. A detecção não comprova autoria nem identifica a origem de qualquer áudio.

---

# Histórico — versões anteriores (não é o estado atual)

## PerTh — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

### Áudio real gerado pelo Chatterbox ([53066141564](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141564), 6 jobs)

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

### Áudio sintético (tom de 440 Hz)

O teste de ida e volta da validação Python 3.9 ([53063077787](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53063077787)) continua separado e não substitui a tabela acima.

PerTh precisa de `librosa` e `pkg_resources` (`setuptools<82`), que o pacote não declara. A detecção indica que há marca; não prova a origem de um áudio e a ausência dela não prova que o áudio é humano.
