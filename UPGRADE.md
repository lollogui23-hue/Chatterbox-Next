# Atualização da v3.2.2 para a v3.2.3

Sem mudanças de dependências, de API ou de estrutura de módulos.

1. Faça backup da pasta atual da Skill (ou use `modules/update_intelligence/backup_guard.py`).
2. **Claude Code:** extraia `Chatterbox-Next-v3.2.3.zip` e substitua `.claude/skills/chatterbox-next/` (projeto) ou `~/.claude/skills/chatterbox-next/` (pessoal).
3. **Claude.ai:** envie o ZIP na área de Skills, substituindo a versão anterior (conforme o plano permitir).
4. Confira, dentro da pasta: `python3 -m unittest discover -s tests`.

## O que muda no texto falado

- `08:05` isolado agora vira "oito horas e cinco minutos".
- Números logo após rótulos de identificador (ramal, código, protocolo, CEP, versão etc.) deixam de ser convertidos.
- Para o comportamento sem conversão: `--no-normalize` ou `expand_numbers=False`.

Para voltar, restaure a pasta do backup.
