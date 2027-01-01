# Relatório geral — Chatterbox Next v3.2.3

> **Histórico.** Estado atual: [RELEASE_REPORT_v3.2.4.md](RELEASE_REPORT_v3.2.4.md).

Data: 2026-12-30. Continua sendo uma Claude Skill (Claude.ai e Claude Code); nenhum módulo foi removido e não há dependências novas. Nada foi mesclado em `main`.

**Situação: entregue com validações pendentes. Não é uma aprovação completa.**

| Critério | Situação |
|---|---|
| Testes executáveis registrados | Sim: 38 aprovados em 9 combinações |
| Nenhum teste antigo removido | Sim (33 mantidos) |
| Relatórios atualizados, histórico preservado | Sim |
| Métrica A/B | Referências independentes e mesma avaliação dos dois lados; revista após a 1ª rodada e sem revisão humana |
| Limitações de áudio documentadas | `KNOWN_LIMITATIONS.md` |
| Compatibilidade por plataforma | `CROSS_PLATFORM_TEST_REPORT.md` |

## Pendências

1. Escuta humana (`HUMAN_EVALUATION.md`): `UNVERIFIED`.
2. Saudação "Olá, tudo bem?": não corrigida.
3. macOS Intel: experimental, sem suporte oficial.
4. GPU, Voice Conversion, clonagem, Turbo, Nano e pt-BR fora do Linux: não testados.
5. Claude.ai e Claude Code: a estrutura da Skill foi verificada por testes; a instalação em cada produto não foi testada.

## Relatórios

`TEST_REPORT.md` (testes) · `PTBR_NORMALIZATION_REPORT.md` e `TTS_VALIDATION_REPORT.md` (pt-BR e áudio) · `CROSS_PLATFORM_TEST_REPORT.md` (compatibilidade) · `CHANGELOG.md` (alterações) · `KNOWN_LIMITATIONS.md` · `UPGRADE.md`.
