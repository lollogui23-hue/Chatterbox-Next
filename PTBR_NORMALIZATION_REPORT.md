# Normalização pt-BR — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

## Mudança

"código de acesso 4455" era lido como quantidade. Rótulos no formato "código de X", "senha de X" e "protocolo de X" agora preservam o número (testes: PASS). As demais regras não mudaram.

## A/B ([53066141521](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141521); pacote pt-BR, Linux, 14 frases, 5 sementes; `reports/ptbr_asr_v3_2_4.json`)

| Conjunto | Pares | WER sem | WER com | CER sem | CER com |
|---|---|---|---|---|---|
| 9 frases alteradas pela normalização | 45 | 0,215 | 0,026 | 0,111 | 0,012 |
| frases não alteradas (controle) | 25 | 0,123 | 0,123 | 0,090 | 0,090 |
| todas | 70 | 0,182 | 0,061 | 0,104 | 0,040 |

Método e limitações iguais aos da v3.2.3 (abaixo): referências escritas pelo Claude sem revisão humana, mesma avaliação dos dois lados, métrica de reconhecedor e não de ouvinte.

## "Olá, tudo bem?": causa isolada

O pacote pt-BR troca duas peças do modelo multilíngue. Testei as quatro combinações.

Sementes 0–9. Cada célula: quantas das 10 sementes saíram corretas, com o idioma fixado em português (`small` / `medium`).

| T3 | S3Gen | "Olá, tudo bem?" | Frase longa | "Bom dia, pessoal!" | "Muito obrigado." |
|---|---|---|---|---|---|
| genérico | genérico | 9 / 10 | 8 / 7 | 9 / 9 | 10 / 10 |
| **pt-BR** | pt-BR (pacote completo) | **4 / 8** | 8 / 9 | 10 / 10 | 10 / 10 |
| **pt-BR** | genérico | **4 / 9** | 9 / 9 | 10 / 10 | 10 / 10 |
| genérico | pt-BR | 10 / 10 | 9 / 7 | 9 / 9 | 10 / 10 |

- A falha acompanha o **T3 do pacote pt-BR**, com qualquer S3Gen. O S3Gen do pacote não a reproduz.
- O texto e o normalizador não alteram essa frase.
- As outras frases curtas saíram corretas com o pacote pt-BR: o problema não é "qualquer frase curta".
- O reconhecedor também contribui: em clipes curtos a detecção automática de idioma erra, e o `medium` recupera casos que o `small` perde.

**Estado: FAIL (não corrigida).** A origem está nos pesos publicados, que este projeto não treina. Alternativa já existente: modo `multilingual` com `--language-id pt` para saudações isoladas; o sotaque dessa alternativa é **HUMAN REVIEW REQUIRED**. Nenhuma regra nem transcrição esperada foi alterada para melhorar o resultado.

---

# Resultado histórico — v3.2.3 e anteriores

Mantido como foi publicado. Onde divergir do texto acima, vale o texto acima.

## Normalização pt-BR — Chatterbox Next v3.2.3

Data: 2026-12-30 (horário de Brasília) · Commit `2d2c7c2` · [52875932785](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52875932785) · pacote pt-BR, CPU, Linux · 14 frases, 5 sementes, com e sem normalização (70 pares). Transcrições: `reports/ptbr_asr_v3_2_3.json`.

Legenda: **APROVADO** (testado e aprovado) · **REPROVADO** (testado e reprovado) · **BLOQUEADO** (infraestrutura) · **NÃO TESTADO** · **HISTÓRICO** (resultado de versão anterior).

### Mudanças nas regras

- `08:05` (hora com zero à esquerda) passa a ser lido como horário sem precisar de "às".
- Número logo após telefone, ligue, ramal, código, protocolo, senha, CPF, CNPJ, CEP, RG ou versão fica como escrito.
- Casos de teste para os valores em reais, horários, porcentagem, gênero, versões, telefones e homógrafos: APROVADO (testes de texto, não de áudio).

### A/B: método

- Mesmo modelo, semente, máquina e frases nos dois lados.
- Transcrição: faster-whisper `small`, idioma fixado em português, sem restrição de tokens.
- Referências escritas à mão (`ci/ptbr_references.json`), não geradas pelo normalizador. Cada trecho aceita a forma escrita no texto de origem e as leituras faladas, por extenso ou em dígitos; a mesma lista vale para os dois lados.
- Menor WER e CER entre as leituras aceitas, após minúsculas, remoção de pontuação e `catorze`→`quatorze`, `dr`→`doutor`, `av`→`avenida`.

### A/B: resultados (menor é melhor)

| Conjunto | Pares | WER sem | WER com | CER sem | CER com |
|---|---|---|---|---|---|
| 9 frases que a normalização altera | 45 | 0,215 | 0,027 | 0,111 | 0,013 |
| 5 frases que ela não altera (controle) | 25 | 0,123 | 0,123 | 0,090 | 0,090 |
| Todas | 70 | 0,182 | 0,062 | 0,104 | 0,041 |

O controle deu resultado idêntico nos dois lados, como deve ser para o mesmo texto e semente. Nas frases alteradas, o WER melhorou em 34 pares, piorou em 2 e empatou nos demais.

| Frase | WER sem | WER com |
|---|---|---|
| `08:05` | 0,56 | 0,04 |
| R$ 1,00 e R$ 1.000.000,00 | 0,33 | 0,04 |
| ordinais e abreviações | 0,31 | 0,07 |
| data e hora | 0,23 | 0,04 |
| misto | 0,22 | 0,01 |
| 2 livros, 2 casas | 0,13 | 0,00 |
| R$ 1.234,56 | 0,09 | 0,05 |
| porcentagem | 0,06 | 0,00 |
| decimal | 0,03 | 0,00 |

Pioras: semente 3, `numbers_currency` (a transcrição trocou "R$1.234,56" por "1.234,56 reais", mesmo valor) e `money_edges` (um erro de palavra em "prêmio").

### Limitações da métrica

- A métrica foi **revista depois de ver a 1ª rodada**. Nela eu proibi o reconhecedor de escrever dígitos; isso gerou lixo em datas e valores ("Rp. Rp. Rp.") mesmo quando a transcrição livre saía correta. Aquela rodada deu WER 0,262 → 0,090 e foi descartada como métrica principal. A direção é a mesma.
- O Whisper reformata o que ouve (escreve "R$1.234,56"); ele pode esconder ou criar erros de pronúncia.
- As referências foram escritas pelo Claude, que também escreveu o normalizador, e não foram revisadas por uma pessoa.
- A métrica antiga (`wer_spoken`, que passa pelo próprio normalizador) deu 0,19 → 0,02 em 66 pares. É mantida só para comparação com a v3.2.2 e favorece a versão normalizada.

### Avaliação humana

**NÃO TESTADO (`UNVERIFIED`).** Sotaque, naturalidade e homógrafos não estão aprovados. Procedimento em `HUMAN_EVALUATION.md`.

---

## Resultado histórico — v3.2.2 (2026-12-29)

Mantido como foi publicado; não descreve o estado atual.

### Normalização pt-BR: comparação de áudio — Chatterbox Next v3.2.2

Data: 2026-12-29 · Commit `006e8e5` · [Execução](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/52522137918) · pacote pt-BR, CPU, Ubuntu · 11 frases, 3 sementes, com e sem normalização.

Transcrições completas: `reports/ptbr_normalization_ab.json`. WAVs: artefatos `tts-ptbr-seed*` da execução.

#### Avaliação automática (Whisper `small`)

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

#### Falhas que a normalização não resolve

- "Olá, tudo bem?" saiu ininteligível nas sementes 1 e 2 ("Hola to the bang"), com e sem normalização. O Whisper detectou inglês, e essas amostras ficaram fora da média.
- Em ordinais e abreviações ainda há erros em "mora no terceiro andar" (sementes 0 e 1).

#### Avaliação humana

**UNVERIFIED.** Ninguém ouviu os áudios. Sotaque, naturalidade e a pronúncia dos homógrafos não estão aprovados; a transcrição não distingue "sede" /é/ de "sede" /ê/.

#### Limites das regras

Ficam como escritos: números seguidos de substantivo de gênero desconhecido quando há concordância (1, 2, centenas), telefones, códigos, decimais com ponto, `dd/mm` sem "dia", datas com ano de 2 dígitos, moedas estrangeiras e unidades (km, kg, °C). Não há normalização para pt-PT.

#### Regressão (commit `006e8e5`)

- 33 testes unitários passaram em Linux, Windows, macOS Intel (Python 3.9 e 3.13) e macOS ARM64 com Python 3.13.
- Síntese em inglês com `chatterbox-tts` 0.1.2 passou em Ubuntu, Windows e macOS Intel.
- Validação em Python 3.9 passou em Ubuntu, Windows e macOS Intel.
- **Não executado nesta versão no macOS ARM64:** testes com Python 3.9, validação 3.9 e síntese real. Os jobs foram cancelados repetidamente antes de iniciar. A síntese ARM64 passou na v3.2.1.
- Dependências do macOS Intel: não alteradas.
