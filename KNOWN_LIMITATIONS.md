# Limitações conhecidas — v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

- Escuta humana não realizada: sotaque, naturalidade, homógrafos e semelhança de voz sem aprovação.
- "Olá, tudo bem?" falha com o T3 do pacote pt-BR; nenhuma configuração testada corrigiu.
- `model.generate(audio_prompt_path=...)` chamado diretamente mantém a voz clonada; use `generate_with_reference_voice` (não é seguro entre threads).
- CUDA, Windows 10/11 de desktop, Claude.ai e Claude Code: NOT TESTED. MPS só com TTS.
- macOS Intel: EXPERIMENTAL (3.11) e BLOCKED (3.9).
- Clonagem, conversão e PerTh: só CPU, uma frase em inglês por job. PerTh pode se perder com ruído a 10 dB.
- WER/CER medem o reconhecedor junto com a síntese; referências sem revisão humana.
- Normalizador: ficam como escritos gênero desconhecido após 1/2/centenas, decimais com ponto, negativos, `dd/mm` sem "dia", moedas estrangeiras e intervalos "R$ 10-20"; unidades não são expandidas; `HH:MM` sem preposição só com zero à esquerda; rótulos de identificador são uma lista fixa.
- `checkpoint_diff` pode acusar falsa diferença de dtype (`F32` x `torch.float32`).
- `faster-whisper` 1.2.1 precisa de `av<19` (só na avaliação do CI).
