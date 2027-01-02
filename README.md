# Chatterbox Next v3.2.5

Chatterbox Next é uma Claude Skill avançada para explorar, testar e gerenciar recursos de síntese de voz da Chatterbox. Inclui laboratórios de áudio, testes de inferência, descoberta de modelos, diagnóstico de hardware e monitoramento de atualizações, com foco em qualidade e compatibilidade multiplataforma.

**Chatterbox Next v3.2.5** é uma **Claude Skill** modular, auditável e compatível com versões anteriores (não é um aplicativo standalone) para descobrir, comparar, monitorar atualizações, diagnosticar hardware multiplataforma, testar inferência real e analisar qualidade de áudio no ecossistema **Chatterbox**.

> **Aviso de escopo e segurança:** nenhum peso de modelo nem gravação vocal privada acompanha este pacote. Todos os módulos em `modules/` usam **apenas biblioteca padrão do Python 3.9+** (sem dependências externas obrigatórias).

## Instalação no ecossistema Claude

### Claude Code
- Projeto: `.claude/skills/chatterbox-next/`
- Pessoal: `~/.claude/skills/chatterbox-next/`

### Claude.ai
Envie `Chatterbox-Next-v3.2.5.zip` na área de Skills (quando suportado pelo plano/workspace). Veja [references/claude-skills-env.md](references/claude-skills-env.md) para diferenças de execução entre `Claude.ai` e `Claude Code`.

### Antigravity (ambiente de desenvolvimento/empacotamento)
- Workspace: `.agents/skills/chatterbox-next/`
- Global: `~/.gemini/config/skills/chatterbox-next/`

## Síntese real

```bash
pip install "setuptools<82" chatterbox-tts==0.1.2        # Linux, Windows, macOS ARM64
python scripts/install_chatterbox_intel_mac.py           # macOS Intel
python scripts/validate_tts_real.py --mode original --allow-download --text "Hello."
```

O modo `ptbr` e os resultados por sistema estão em [TTS_VALIDATION_REPORT.md](TTS_VALIDATION_REPORT.md).

## Normalização de texto pt-BR

```bash
python3 -m modules.multilingual_lab.ptbr_text --text "R$ 1.234,56 às 14h30"
```

Ligada por padrão em `pt-BR` no Multilingual Lab e no modo `ptbr` da síntese. O texto original não é alterado. Casos ambíguos ficam como escritos (gênero desconhecido após 1, 2 ou centenas; telefones; códigos, ramais, protocolos, CEP e versões rotulados; decimais com ponto; `dd/mm` sem "dia"). Ver [PTBR_NORMALIZATION_REPORT.md](PTBR_NORMALIZATION_REPORT.md).

## Comandos rápidos (offline por padrão)

```bash
# 1. Diagnóstico multiplataforma (Windows 10/11, Linux, macOS)
python3 -m modules.hardware_lab.diagnostics --out reports/hardware_snapshot.json

# 2. Live Model Discovery (catálogo local; adicione --online sob demanda)
python3 -m modules.model_discovery.discovery --language pt-BR
python3 -m modules.model_discovery.discovery --compare chatterbox-original-0.1.2 chatterbox-multilingual-pt-br
python3 -m modules.model_discovery.discovery --stale-report

# 3. Live Update Monitor + backup/rollback SHA-256
python3 -m modules.update_intelligence.monitor --current 0.1.2 --target 0.1.7
python3 -m modules.update_intelligence.backup_guard /caminho/para/projeto --backup-dir backups
python3 -m modules.update_intelligence.backup_guard --list --backup-dir backups

# 4. Real Inference Testing Engine (TTS, VC, Watermark — sem auto-download)
python3 -m modules.testing.inference_engine --out reports/inference_test_report.json

# 5. Multilingual Lab 2.0 & Creator Lab
python3 -m modules.multilingual_lab.language_check --model chatterbox-multilingual-pt-br --language pt-BR
python3 -m modules.multilingual_lab.normalizer --language pt-BR --text "Dr. João pagou R$ 1.234,56 via PIX."
python3 -m modules.creator_lab.pipeline --model chatterbox-multilingual-pt-br --language pt-BR --text "Teste integrado."

# 6. Audio Quality Lab (métricas objetivas PCM WAV + A/B)
python3 -m modules.audio_quality.analyzer take_a.wav --compare take_b.wav

# 7. Suíte completa de testes e validação
python3 -m unittest discover -s tests -v
python3 -m modules.testing.runner --out reports/validation_report.json
```

## Documentação
- [CHANGELOG.md](CHANGELOG.md) — evolução da v2.0 à v3.2.5.
- [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) · [UPGRADE.md](UPGRADE.md) · [HUMAN_EVALUATION.md](HUMAN_EVALUATION.md) · [RELEASE_REPORT_v3.2.4.md](RELEASE_REPORT_v3.2.4.md) · [GPU](GPU_VALIDATION_REPORT.md) · [PerTh](PERTH_VALIDATION_REPORT.md) · [Claude](CLAUDE_COMPATIBILITY_REPORT.md)
- [COMPATIBILITY.md](COMPATIBILITY.md) — matriz de compatibilidade de modelos e ambientes Claude.
- [MODEL_CATALOG.md](MODEL_CATALOG.md) — catálogo estruturado com proveniência e confiança.
- [HARDWARE_GUIDE.md](HARDWARE_GUIDE.md) — guia multiplataforma (Windows, Linux, macOS).
- [TEST_REPORT.md](TEST_REPORT.md) — resultados reais executados (`PASS`/`FAIL`/`BLOCKED`/`UNVERIFIED`).
- [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) — migração segura v3.0 → v3.1 e rollback.
