# Validação real de TTS — Chatterbox Next v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

| Item | Estado |
|---|---|
| Inglês, `chatterbox-tts` 0.1.2: Linux, Windows, macOS Intel ([53325562244](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562244)) | PASS, transcrição sem erros (uma frase por runner) |
| Inglês em Apple Silicon: jobs do workflow de TTS | cancelados por falta de runner |
| Inglês em Apple Silicon: [53325562175](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562175) e [53325562187](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562187) | PASS |
| pt-BR (código upstream no commit `cc812d3`, Linux) | executado; saudação curta FAIL; números e datas em `PTBR_NORMALIZATION_REPORT.md` |
| Sotaque e naturalidade | HUMAN REVIEW REQUIRED |

---

# Histórico — versões anteriores (não é o estado atual)

## Validação real de TTS — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

Inglês, `chatterbox-tts` 0.1.2 ([53066141521](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141521)): PASS em Ubuntu, Windows Server, macOS ARM64 (`macos-latest`, `macos-15`) e macOS Intel (EXPERIMENTAL); WER 0,00 numa frase. pt-BR: ver `PTBR_NORMALIZATION_REPORT.md` (saudação: FAIL). Escuta: HUMAN REVIEW REQUIRED.

---

## Resultado histórico — v3.2.3 e anteriores

Mantido como foi publicado. Onde divergir do texto acima, vale o texto acima.

### Validação real de TTS — Chatterbox Next v3.2.3

Data: 2026-12-30 (horário de Brasília) · Commit `2d2c7c2` · [52875932785](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932785) · CPU · Python 3.11.

Legenda: **APROVADO** (testado e aprovado) · **REPROVADO** (testado e reprovado) · **BLOQUEADO** (infraestrutura) · **NÃO TESTADO** · **HISTÓRICO** (resultado de versão anterior).

#### Inglês (`chatterbox-tts` 0.1.2, uma frase)

| Sistema | Instalação | Importação | Inferência | WER (Whisper) | Escuta |
|---|---|---|---|---|---|
| Ubuntu 24.04 x64 | APROVADO | APROVADO | APROVADO | 0,00 | NÃO TESTADO |
| Windows x64 | APROVADO | APROVADO | APROVADO | 0,00 | NÃO TESTADO |
| macOS ARM64 (`macos-latest`) | APROVADO | APROVADO | APROVADO | 0,00 | NÃO TESTADO |
| macOS ARM64 (`macos-15`) | APROVADO | APROVADO | APROVADO | 0,00 | NÃO TESTADO |
| macOS 15 Intel | Experimental (conflito no `pip check`) | APROVADO | APROVADO | 0,00 | NÃO TESTADO |

Python 3.9: ver `CROSS_PLATFORM_TEST_REPORT.md`.

#### pt-BR (só Linux)

A comparação com e sem normalização está em `PTBR_NORMALIZATION_REPORT.md`. Qualidade em pt-BR: **não aprovada** (saudação reprovada e nenhuma escuta humana).

#### Investigação de "Olá, tudo bem?"

3 variantes do texto × 10 sementes × 2 modelos (pacote pt-BR e multilíngue genérico), mais uma repetição da semente 0. Cada célula é o número de sementes, de 10.

| Modelo | Texto | Idioma detectado = pt | Correta, `small` fixado em pt | Correta, `medium` fixado em pt | Falhou nos dois |
|---|---|---|---|---|---|
| pt-BR | "Olá, tudo bem?" | 3 | 4 | 8 | sementes 5, 8 |
| pt-BR | "Olá! Tudo bem?" | 3 | 5 | 8 | semente 7 |
| pt-BR | frase longa | 10 | 8 | 9 | semente 2 |
| genérico | "Olá, tudo bem?" | 4 | 9 | 10 | — |
| genérico | "Olá! Tudo bem?" | 3 | 10 | 10 | — |
| genérico | frase longa | 10 | 8 | 7 | semente 6 |

Frase longa: "Olá, tudo bem com você? Espero que o seu dia esteja ótimo." Nela, os erros são de uma palavra ("dia" → "disco").

O que a evidência sustenta:

- **Texto:** a normalização não altera a saudação, e trocar a pontuação não resolveu.
- **Inferência:** a mesma semente gerou arquivos idênticos (SHA-256) na mesma máquina; entre execuções em máquinas diferentes os arquivos mudaram. A falha depende da semente, não é aleatória entre repetições.
- **Modelo:** com as mesmas sementes, o pacote pt-BR foi reconhecido menos vezes que o genérico na frase curta.
- **Avaliação:** parte do "Hola to the bang" vem da detecção automática de idioma: em clipes curtos o Whisper escolhe inglês mesmo em áudios que, com o idioma fixado, saem corretos. O `medium` recupera mais casos, mas pode "completar" uma frase comum, então não prova que o áudio está bom.

**Status: NÃO CORRIGIDA.** Há indício de problema do modelo pt-BR com frases muito curtas, a confirmar por escuta humana. Nenhuma transcrição esperada foi alterada para aceitar as falhas. Alternativa a testar, ainda não implementada: juntar saudações curtas à frase seguinte.

---

### Resultado histórico — v3.2.1 (2026-12-29)

Mantido como foi publicado; não descreve o estado atual.

#### Validação real de TTS — Chatterbox Next v3.2.1

Data: 2026-12-29 · Commit testado: `4373f3c` · [Execução no GitHub Actions](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52517610594) · CPU em todos os casos · Python 3.11.

Resultados completos em `reports/tts/`. Os WAVs ficam nos artefatos da execução (expiram conforme a retenção do repositório).

##### Etapas, separadas

| Sistema | Modelo | Instalação | Importação | Inferência | Avaliação automática (Whisper) | Escuta humana |
|---|---|---|---|---|---|---|
| Ubuntu 24.04 x64 | 0.1.2, inglês | PASS | PASS | PASS | WER 0,00 | UNVERIFIED |
| Windows x64 | 0.1.2, inglês | PASS | PASS | PASS | WER 0,00 | UNVERIFIED |
| macOS 26 ARM64 | 0.1.2, inglês | PASS | PASS | PASS | WER 0,00 | UNVERIFIED |
| macOS 15 Intel | 0.1.2, inglês | PASS (script próprio) | PASS | PASS | WER 0,00 | UNVERIFIED |
| Ubuntu 24.04 x64 | pacote pt-BR | PASS | PASS | PASS (7 casos) | ver abaixo | UNVERIFIED |

WER é a fração de palavras que o Whisper `small` transcreveu diferente do texto pedido. Mede inteligibilidade aproximada, não sotaque nem naturalidade. Inglês: uma única frase por sistema.

##### Português brasileiro

Carregamento: `t3_pt_br.safetensors` + `s3gen_v3.pt` do pacote `ResembleAI/Chatterbox-Multilingual-pt-br`, com o código de `resemble-ai/chatterbox` no commit `cc812d3` (o PyPI 0.1.7 não permite escolher o T3). O S3Gen v3 é carregado sem modo estrito, como no Space oficial: 2 chaves ausentes, 0 inesperadas.

| Caso | WER | Observação |
|---|---|---|
| saudação, homógrafos | 0,00 | a transcrição não distingue a pronúncia dos homógrafos |
| narrativa longa | 0,06 | "brisa suave" transcrito errado |
| pontuação e acentos | 0,07 | |
| perguntas | 0,11 | diferença entre "quinze" e "15" |
| datas e horas | 0,15 | **"14h30" saiu errado** |
| números e moeda | 0,53 | **"R$ 1.234,56" saiu errado** |

**Qualidade em pt-BR: não aprovada.** Valores monetários e horas falham quando o texto é passado sem expansão. Sotaque brasileiro não foi avaliado.

##### macOS Intel: causa e correção

- `chatterbox-tts` 0.1.2 exige `torch==2.6.0`, que não tem pacote para macOS x86_64 (o último é 2.2.2).
- Correção: `python scripts/install_chatterbox_intel_mac.py`, que instala o 0.1.2 sem dependências e depois as dependências com `torch`/`torchaudio` 2.2.2 e `numpy<2`.
- Resolvido no CI: NumPy 1.26.4, librosa 0.11.0, Numba 0.62.1, llvmlite 0.45.1 (o script aceita só pacotes prontos de Numba e llvmlite). Nos demais sistemas do 0.1.2: NumPy 2.4.6, Numba 0.68.1.
- `librosa` faltava antes porque o Chatterbox não instalava; o PerTh usa `librosa` sem declará-lo.
- `pip check` acusa o conflito de versão do `torch`. É esperado, e a configuração não é suportada pelo upstream.

##### Observações

- No Ubuntu, o WAV em inglês teve 1 amostra com clipping.
- Tempo de geração na CPU foi muito maior que a duração do áudio (no inglês, de 14 a 43 vezes).

##### Não verificado

GPU (CUDA/MPS), conversão de voz, clonagem com áudio de referência, Turbo/Nano, pt-BR fora do Linux, textos longos.

##### Regressão

No mesmo commit: os 29 testes passaram nas [10 combinações](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52517610174) de sistema e Python (ARM64 com 3.9 precisou de nova tentativa por falta de runner) e a [validação em Python 3.9](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52517610354) passou nos quatro sistemas.
