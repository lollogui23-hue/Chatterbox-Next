# Limitações conhecidas — v3.2.4 (2027-01-01)

- Escuta humana não realizada: sotaque, naturalidade, homógrafos e semelhança de voz sem aprovação.
- "Olá, tudo bem?" falha com o T3 do pacote pt-BR em várias sementes (FAIL).
- A voz clonada permanece no modelo 0.1.2 até `model.conds` ser restaurado (`VOICE_CONVERSION_REPORT.md`).
- CUDA, Windows 10/11 de desktop, Claude.ai e Claude Code: NOT TESTED.
- macOS Intel: EXPERIMENTAL (3.11) e BLOCKED (3.9).
- Clonagem, conversão e PerTh: só em CPU, uma frase em inglês por job.
- WER/CER medem o reconhecedor junto com a síntese; referências sem revisão humana.
- Normalizador: ficam como escritos gênero desconhecido após 1/2/centenas, decimais com ponto, negativos, `dd/mm` sem "dia", moedas estrangeiras; unidades como "km" não são expandidas; `HH:MM` sem preposição só com zero à esquerda.
- `checkpoint_diff` pode acusar falsa diferença de dtype (`F32` x `torch.float32`).
- `faster-whisper` 1.2.1 precisa de `av<19` (usado só na avaliação do CI).
