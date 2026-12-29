# Validação real de TTS — Chatterbox Next v3.2.1

Data: 2026-12-29 · Commit testado: `4373f3c` · [Execução no GitHub Actions](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52517610594) · CPU em todos os casos · Python 3.11.

Resultados completos em `reports/tts/`. Os WAVs ficam nos artefatos da execução (expiram conforme a retenção do repositório).

## Etapas, separadas

| Sistema | Modelo | Instalação | Importação | Inferência | Avaliação automática (Whisper) | Escuta humana |
|---|---|---|---|---|---|---|
| Ubuntu 24.04 x64 | 0.1.2, inglês | PASS | PASS | PASS | WER 0,00 | UNVERIFIED |
| Windows x64 | 0.1.2, inglês | PASS | PASS | PASS | WER 0,00 | UNVERIFIED |
| macOS 26 ARM64 | 0.1.2, inglês | PASS | PASS | PASS | WER 0,00 | UNVERIFIED |
| macOS 15 Intel | 0.1.2, inglês | PASS (script próprio) | PASS | PASS | WER 0,00 | UNVERIFIED |
| Ubuntu 24.04 x64 | pacote pt-BR | PASS | PASS | PASS (7 casos) | ver abaixo | UNVERIFIED |

WER é a fração de palavras que o Whisper `small` transcreveu diferente do texto pedido. Mede inteligibilidade aproximada, não sotaque nem naturalidade. Inglês: uma única frase por sistema.

## Português brasileiro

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

## macOS Intel: causa e correção

- `chatterbox-tts` 0.1.2 exige `torch==2.6.0`, que não tem pacote para macOS x86_64 (o último é 2.2.2).
- Correção: `python scripts/install_chatterbox_intel_mac.py`, que instala o 0.1.2 sem dependências e depois as dependências com `torch`/`torchaudio` 2.2.2 e `numpy<2`.
- Resolvido no CI: NumPy 1.26.4, librosa 0.11.0, Numba 0.62.1, llvmlite 0.45.1 (o script aceita só pacotes prontos de Numba e llvmlite). Nos demais sistemas do 0.1.2: NumPy 2.4.6, Numba 0.68.1.
- `librosa` faltava antes porque o Chatterbox não instalava; o PerTh usa `librosa` sem declará-lo.
- `pip check` acusa o conflito de versão do `torch`. É esperado, e a configuração não é suportada pelo upstream.

## Observações

- No Ubuntu, o WAV em inglês teve 1 amostra com clipping.
- Tempo de geração na CPU foi muito maior que a duração do áudio (no inglês, de 14 a 43 vezes).

## Não verificado

GPU (CUDA/MPS), conversão de voz, clonagem com áudio de referência, Turbo/Nano, pt-BR fora do Linux, textos longos.

## Regressão

No mesmo commit: os 29 testes passaram nas [10 combinações](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52517610174) de sistema e Python (ARM64 com 3.9 precisou de nova tentativa por falta de runner) e a [validação em Python 3.9](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52517610354) passou nos quatro sistemas.
