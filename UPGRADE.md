# Atualização da v3.2.4 para a v3.2.5

Sem mudança de dependências. Faça backup, substitua a pasta da Skill (ou envie o novo ZIP) e rode `python3 -m unittest discover -s tests` (55 OK).

Mudanças de comportamento: mais números depois de "senha", "código", "conta", "pedido" e afins ficam como escritos. Para clonar voz, use `generate_with_reference_voice`.

---

# Atualização da v3.2.3 para a v3.2.4

Sem mudança de dependências de execução nem de módulos existentes.

1. Faça backup da pasta atual da Skill.
2. Substitua `~/.claude/skills/chatterbox-next/` (Claude Code) ou envie o novo ZIP no Claude.ai.
3. `python3 -m unittest discover -s tests` deve dar 47 OK.

Mudanças de comportamento: pedir um dispositivo indisponível em `validate_tts_real.py` agora usa CPU com aviso em vez de falhar; "código de X 123" deixa de ser convertido.

---

## Atualização da v3.2.2 para a v3.2.3

Sem mudanças de dependências, de API ou de estrutura de módulos.

1. Faça backup da pasta atual da Skill (ou use `modules/update_intelligence/backup_guard.py`).
2. **Claude Code:** extraia `Chatterbox-Next-v3.2.3.zip` e substitua `.claude/skills/chatterbox-next/` (projeto) ou `~/.claude/skills/chatterbox-next/` (pessoal).
3. **Claude.ai:** envie o ZIP na área de Skills, substituindo a versão anterior (conforme o plano permitir).
4. Confira, dentro da pasta: `python3 -m unittest discover -s tests`.

### O que muda no texto falado

- `08:05` isolado agora vira "oito horas e cinco minutos".
- Números logo após rótulos de identificador (ramal, código, protocolo, CEP, versão etc.) deixam de ser convertidos.
- Para o comportamento sem conversão: `--no-normalize` ou `expand_numbers=False`.

Para voltar, restaure a pasta do backup.
