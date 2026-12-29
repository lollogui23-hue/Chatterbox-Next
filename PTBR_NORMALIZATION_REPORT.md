# Normalização pt-BR: comparação de áudio — Chatterbox Next v3.2.2

Data: 2026-12-29 · Commit `006e8e5` · [Execução](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52522137918) · pacote pt-BR, CPU, Ubuntu · 11 frases, 3 sementes, com e sem normalização.

Transcrições completas: `reports/ptbr_normalization_ab.json`. WAVs: artefatos `tts-ptbr-seed*` da execução.

## Avaliação automática (Whisper `small`)

WER "falado" compara o texto pedido e a transcrição depois de passar os dois pelo normalizador, porque o Whisper escreve números em algarismos. Como essa métrica usa o próprio código avaliado, leia também as transcrições.

| Frase | Sem normalização | Com normalização |
|---|---|---|
| datas e horas | 0,40 | 0,01 |
| misto (quantidade, R$, data, hora) | 0,38 | 0,00 |
| ordinais e abreviações | 0,38 | 0,10 |
| moeda | 0,07 | 0,01 |
| porcentagem | 0,04 | 0,00 |
| decimal | 0,00 | 0,00 |
| narrativa longa | 0,04 | 0,04 |
| pontuação e acentos | 0,05 | 0,05 |
| pergunta, homógrafos | 0,00 | 0,00 |
| saudação (1 semente válida) | 0,00 | 0,00 |
| **média (31 amostras por lado)** | **0,13** | **0,02** |

Exemplos, semente 0:

| Pedido | Sem | Com |
|---|---|---|
| R$ 1.234,56 | "reais e 934 reais e 56 US" | "R$1224,56" (errou um dígito) |
| 14h30 | "14-inia" | "14 horas e 30 minutos" |
| 3º andar | "Três-Mandar" | "terceiro andar" |

## Falhas que a normalização não resolve

- "Olá, tudo bem?" saiu ininteligível nas sementes 1 e 2 ("Hola to the bang"), com e sem normalização. O Whisper detectou inglês, e essas amostras ficaram fora da média.
- Em ordinais e abreviações ainda há erros em "mora no terceiro andar" (sementes 0 e 1).

## Avaliação humana

**UNVERIFIED.** Ninguém ouviu os áudios. Sotaque, naturalidade e a pronúncia dos homógrafos não estão aprovados; a transcrição não distingue "sede" /é/ de "sede" /ê/.

## Limites das regras

Ficam como escritos: números seguidos de substantivo de gênero desconhecido quando há concordância (1, 2, centenas), telefones, códigos, decimais com ponto, `dd/mm` sem "dia", datas com ano de 2 dígitos, moedas estrangeiras e unidades (km, kg, °C). Não há normalização para pt-PT.

## Regressão (commit `006e8e5`)

- 33 testes unitários passaram em Linux, Windows, macOS Intel (Python 3.9 e 3.13) e macOS ARM64 com Python 3.13.
- Síntese em inglês com `chatterbox-tts` 0.1.2 passou em Ubuntu, Windows e macOS Intel.
- Validação em Python 3.9 passou em Ubuntu, Windows e macOS Intel.
- **Não executado nesta versão no macOS ARM64:** testes com Python 3.9, validação 3.9 e síntese real. Os jobs foram cancelados repetidamente antes de iniciar. A síntese ARM64 passou na v3.2.1.
- Dependências do macOS Intel: não alteradas.
