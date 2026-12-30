# Avaliação humana dos áudios pt-BR

**Status (v3.2.3, 2026-12-30): UNVERIFIED.** Nenhuma pessoa avaliou os áudios. As métricas automáticas (WER/CER) não substituem esta avaliação.

## Procedimento

1. Baixe os artefatos `tts-ptbr-seed0` a `seed4` e `greeting-*` na página da execução "Real TTS validation" do GitHub Actions.
2. Quem avalia deve ser falante nativo de português do Brasil e usar fones, em ambiente silencioso.
3. Avaliação cega: outra pessoa copia os pares `raw/` e `normalized/` com nomes `A` e `B` em ordem sorteada e guarda a chave até o fim.
4. Ouça cada áudio até duas vezes, anote o que ouviu **antes** de ler a frase esperada e só depois dê as notas.
5. Notas de 1 (muito ruim) a 5 (como um falante nativo). Use `N/A` quando o critério não se aplica.

| Critério | Pergunta |
| --- | --- |
| Pronúncia | Os fonemas e a tonicidade estão corretos? |
| Naturalidade | Soa como fala humana? |
| Inteligibilidade | Entendi tudo sem ler o texto? |
| Sotaque | É português do Brasil (não de Portugal, espanhol ou inglês)? |
| Pausas/ritmo | As pausas e a velocidade fazem sentido? |
| Dinheiro | Os valores foram ditos por extenso corretamente? |
| Horários | As horas foram ditas corretamente? |
| Homógrafos | Sede/sede, colher/colher com o timbre certo? |

## Tabela (preencher)

Avaliador(a): ____ · Data: ____ · Fones: ____ · Execução do CI: ____

| Arquivo | O que ouvi | Pronúncia | Naturalidade | Inteligibilidade | Sotaque | Pausas/ritmo | Dinheiro | Horários | Homógrafos | Observações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| short_greeting A | | | | | | | N/A | N/A | N/A | |
| short_greeting B | | | | | | | N/A | N/A | N/A | |
| numbers_currency A | | | | | | | | N/A | N/A | |
| numbers_currency B | | | | | | | | N/A | N/A | |
| money_edges A | | | | | | | | N/A | N/A | |
| money_edges B | | | | | | | | N/A | N/A | |
| dates_times A | | | | | | | N/A | | N/A | |
| dates_times B | | | | | | | N/A | | N/A | |
| clock A | | | | | | | N/A | | N/A | |
| clock B | | | | | | | N/A | | N/A | |
| homographs A | | | | | | | N/A | N/A | | |
| homographs B | | | | | | | N/A | N/A | | |
| long_narrative A | | | | | | | N/A | N/A | N/A | |
| long_narrative B | | | | | | | N/A | N/A | N/A | |

Acrescente linhas para os demais casos (`punctuation_accents`, `questions_intonation`, `percent`, `decimal`, `ordinals_abbrev`, `mixed`, `gender`) se houver tempo. Informe quantas sementes foram ouvidas; uma só semente não representa o modelo.
