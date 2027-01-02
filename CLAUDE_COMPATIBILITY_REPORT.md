# Compatibilidade com Claude — Chatterbox Next v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

| Item | Estado |
|---|---|
| Frontmatter e nome (`quick_validate.py` do skill-creator) | PASS |
| Descrição, nome da pasta, tamanho do `SKILL.md`, caminhos citados | PASS (testes unitários) |
| Instalação e uso no **Claude.ai** | NOT TESTED |
| Instalação e uso no **Claude Code** | NOT TESTED |

Testes e diagnósticos usam só a biblioteca padrão. Síntese real precisa de `chatterbox-tts`, rede para baixar modelos e escrita de arquivos. Não há permissões pré-aprovadas no frontmatter.

## Validar no Claude.ai

1. Habilite a execução de código.
2. Em Customize > Skills, envie `Chatterbox-Next-v3.2.5.zip`.
3. Numa conversa nova: "Use a Chatterbox Next para normalizar: Pago R$ 1.234,56 às 14h30, a senha é 4321."
4. Passa se a Skill for acionada, o script rodar, os valores vierem por extenso e "4321" ficar como está.
5. Peça `python3 -m unittest discover -s tests`: 55 OK.

## Validar no Claude Code

1. Extraia o ZIP em `~/.claude/skills/` (resultado: `~/.claude/skills/chatterbox-next/SKILL.md`).
2. Numa sessão nova, pergunte quais skills estão disponíveis; `chatterbox-next` deve aparecer.
3. Repita os passos 3 a 5 acima.

Referências: [Claude.ai](https://claude.com/docs/skills/how-to), [Claude Code](https://code.claude.com/docs/en/skills).

---

# Histórico — versões anteriores (não é o estado atual)

## Compatibilidade com Claude — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

| Item | Estado | Evidência |
|---|---|---|
| Frontmatter e nome (`quick_validate.py` do skill-creator) | PASS | executado em 2027-01-01, fora do CI |
| Descrição ≤ 1024, nome = pasta `chatterbox-next`, `SKILL.md` < 500 linhas | PASS | testes v3.2.3 e v3.2.4 |
| Caminhos citados no `SKILL.md` existem; tabela de divulgação progressiva | PASS | testes v3.1 e v3.2.3 |
| Instalação e uso no **Claude.ai** | NOT TESTED | |
| Instalação e uso no **Claude Code** | NOT TESTED | |

### Dependências e permissões

Testes e diagnósticos usam só a biblioteca padrão. Síntese real precisa de `chatterbox-tts`, download de modelos do Hugging Face (rede) e escrita de arquivos. Não há ferramentas nem permissões pré-aprovadas no frontmatter.

### Validar no Claude.ai

1. Habilite a execução de código.
2. Em Customize > Skills, envie `Chatterbox-Next-v3.2.4.zip` (a pasta `chatterbox-next/` é a raiz do ZIP).
3. Numa conversa nova: "Use a Chatterbox Next para normalizar: Pago R$ 1.234,56 às 14h30, ramal 204."
4. Passa se a Skill for acionada, o script rodar, os valores vierem por extenso e "204" ficar como está.
5. Peça os testes: `python3 -m unittest discover -s tests` deve dar 47 OK.

Síntese real dentro do Claude.ai não é esperada sem acesso aos modelos; não foi verificada.

### Validar no Claude Code

1. Extraia o ZIP em `~/.claude/skills/` (resultado: `~/.claude/skills/chatterbox-next/SKILL.md`).
2. Abra uma sessão nova e pergunte "Quais skills estão disponíveis?"; `chatterbox-next` deve aparecer.
3. Repita os passos 3 a 5 acima.

Registre aqui data, versão do produto e resultado. Até lá: NOT TESTED.

Referências: [skills no Claude.ai](https://claude.com/docs/skills/how-to), [skills no Claude Code](https://code.claude.com/docs/en/skills).
