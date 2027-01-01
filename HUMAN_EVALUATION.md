# Avaliação humana dos áudios

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

**Nenhuma pessoa avaliou os áudios. Nada abaixo foi preenchido automaticamente.**

## Arquivos (artefatos do CI; o GitHub os apaga após o prazo de retenção)

- pt-BR com e sem normalização: `tts-ptbr-seed0` a `seed4`, em [53066141521](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141521)
- Saudação, quatro combinações: `greeting-*`, em [53066141521](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141521)
- Clonagem, conversão e PerTh: `features-*`, em [53066141564](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141564)

## Procedimento

1. Avaliador falante nativo de português do Brasil, com fones, em ambiente silencioso.
2. Avaliação cega: outra pessoa renomeia os pares como A e B em ordem sorteada e guarda a chave.
3. Ouça até duas vezes e anote o que ouviu antes de ler o texto.
4. Notas de 1 (muito ruim) a 5 (como um nativo); `N/A` quando não se aplica.
5. Consistência: ouça as 5 sementes da mesma frase e dê uma nota para a variação entre elas.

## Tabela

Avaliador(a): ____ · Data: ____ · Fones: ____ · Execução do CI: ____

| Arquivo | O que ouvi | Naturalidade | Pronúncia | Sotaque brasileiro | Clareza | Entonação | Pausas | Números e valores | Observações |
|---|---|---|---|---|---|---|---|---|---|
| short_greeting | | | | | | | | N/A | |
| greet_plain (pt-BR) | | | | | | | | N/A | |
| greet_plain (genérico) | | | | | | | | N/A | |
| numbers_currency | | | | | | | |  | |
| money_edges | | | | | | | |  | |
| dates_times | | | | | | | |  | |
| clock | | | | | | | |  | |
| homographs | | | | | | | | N/A | |
| long_narrative | | | | | | | | N/A | |
| questions_intonation | | | | | | | | N/A | |

| Consistência entre gerações (frase) | Sementes ouvidas | Nota 1–5 | Observações |
|---|---|---|---|
| short_greeting | | | |
| numbers_currency | | | |
| long_narrative | | | |

| Voz (arquivos `features-*`) | Pergunta | Nota 1–5 | Observações |
|---|---|---|---|
| cloned.wav x reference.wav | Parece a mesma voz? | | |
| converted.wav x reference.wav | Parece a mesma voz? | | |
| default.wav x unmarked.wav | Ouve-se diferença? | | |
