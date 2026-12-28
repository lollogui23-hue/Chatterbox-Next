# Claude Skills Environment Compatibility (`Claude.ai` vs `Claude Code`)

Chatterbox Next é uma **Claude Skill** (nunca um aplicativo standalone). Nem todo ambiente Claude oferece as mesmas ferramentas locais.

## Matriz de recursos por ambiente

| Recurso | Claude Code (CLI / local) | Claude.ai (Web / App) | Comportamento quando indisponível |
| --- | --- | --- | --- |
| Leitura de `SKILL.md` e `references/` | Disponível | Disponível | Base principal da skill (sempre funciona). |
| Execução de scripts Python stdlib (`modules/`) | Disponível se Python 3.9+ estiver instalado | Disponível apenas se execução de código estiver habilitada no plano/sandbox | Explicar claramente que o script não pôde ser executado e fornecer o comando exato. |
| Acesso à internet (`--online` em Discovery/Monitor) | Depende da política de rede/usuário | Geralmente bloqueado ou restrito | Operar em modo offline com o catálogo local (`catalog.json`) e marcar probes como `BLOCKED`. |
| Acesso a GPU / CUDA / MPS / `nvidia-smi` | Depende da máquina do usuário | Não disponível (sandbox CPU/isolado) | `hardware_lab.diagnostics` reporta `cpu_only` / `unverified_fields`. |
| Inferência real TTS/VC (`chatterbox-tts` + pesos) | Somente se instalado e autorizado localmente | Não disponível | `inference_engine` retorna `BLOCKED` sem baixar pesos automaticamente. |
| Backup e rollback local (`backup_guard.py`) | Disponível com permissão de escrita | Apenas dentro do sandbox temporário | Exigir aprovação explícita (`--execute`) antes de sobrescrever arquivos. |

## Regras de transparência

1. Nunca afirmar que um script, teste ou inferência foi executado quando apenas foram fornecidas instruções.
2. Quando um ambiente não possuir terminal, Python, internet, GPU ou acesso a arquivos locais, informar o usuário de forma direta e classificar a verificação como `BLOCKED` ou `UNVERIFIED`.
3. Todas as ferramentas em `modules/` usam **apenas biblioteca padrão do Python 3.9+** — nenhuma dependência pesada é obrigatória para usar a skill.
