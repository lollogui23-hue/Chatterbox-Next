# Voice Cloning e Voice Conversion — Chatterbox Next v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

## Voz clonada não contamina mais, usando a função da Skill

```python
from modules.testing.inference_engine import generate_with_reference_voice
wav = generate_with_reference_voice(model, "texto", "referencia.wav", authorized_consent=True)
```

Ela exige `authorized_consent=True`, restaura a voz anterior mesmo se a geração falhar e não é segura para um modelo compartilhado entre threads. Chamar `model.generate(audio_prompt_path=...)` diretamente continua mantendo a voz clonada no modelo.

| Verificação com modelo real (6 jobs, [53325562175](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562175)) | Estado |
|---|---|
| Clonagem: semelhança com a referência acima da voz padrão (0,84–0,87 x 0,60–0,63) | PASS |
| Sem consentimento, não gera | PASS |
| Mesma semente antes e depois de clonar: diferença máxima 0,0 | PASS |
| Erro durante a geração: voz padrão restaurada | PASS |
| Conversão (`ChatterboxVC`, modelo externo): semelhança 0,60–0,63 → 0,78–0,81, duração 1,00 | PASS |

Só CPU, uma frase em inglês e vozes sintéticas. A semelhança é medida pelo codificador de voz do próprio modelo e não é aprovação auditiva. Use apenas vozes com autorização do dono.

---

# Histórico — versões anteriores (não é o estado atual)

## Voice Cloning e Voice Conversion — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

### Auditoria

| Recurso | Implementação | Teste real ([53066141564](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141564)) |
|---|---|---|
| Voice Cloning | Dependente de modelo externo (`ChatterboxTTS.generate(audio_prompt_path=...)`). O projeto não tem função própria. | PASS em 6 jobs |
| Voice Conversion | Dependente de modelo externo (`ChatterboxVC`). O projeto tem o teste com trava de consentimento, não um conversor próprio: parcialmente implementado. | PASS em 6 jobs |
| Trava de consentimento do teste de VC | Implementada no projeto | PASS: sem consentimento, nada é gerado |

Critério técnico: similaridade com a voz de referência maior que a da voz padrão, medida pelo codificador de voz do próprio modelo. Exemplo (Linux 3.11): clonagem 0,856 contra 0,596; conversão 0,596 → 0,757, duração preservada. Isso **não** é julgamento de semelhança: HUMAN REVIEW REQUIRED.

Conteúdo (só Linux 3.11): o reconhecedor ouviu a frase nas três saídas (82% pela comparação palavra a palavra; a diferença é "river bank" escrito junto).

### Aviso de uso: a voz clonada permanece no modelo

No 0.1.2, depois de `generate(audio_prompt_path=...)`, as chamadas seguintes **continuam com a voz clonada** (observado nos 6 jobs). Num programa que atende mais de um pedido, guarde `model.conds` antes e restaure depois, ou use outra instância. Caso contrário, a voz de uma pessoa pode sair em um texto para o qual ela não consentiu.

### Consentimento

Use apenas vozes próprias ou com autorização explícita e registrada (`references/security.md`). Os testes usaram só voz sintética gerada pelo próprio modelo, com o tom deslocado; nenhuma pessoa real.

---

## Resultado histórico — v3.2 (relatório original)

Mantido como foi publicado. Onde divergir do texto acima, vale o texto acima.

### Voice Conversion Report — Chatterbox Next v3.2

- **Data:** `2026-12-27`
- **Suporte oficial identificado:** Sim — o ecossistema Chatterbox inclui a classe separada **`ChatterboxVC`** (API `ChatterboxVC.from_pretrained(device)` baseada em `S3Gen`), independente dos entry points de TTS (`ChatterboxTTS` / `ChatterboxMultilingualTTS`).
- **Status de execução nesta VM:** **BLOCKED**.

#### Motivos do status `BLOCKED`

1. `chatterbox-tts` e `torch` não estão instalados neste ambiente.
2. Não existem arquivos de áudio de origem/alvo autorizados com consentimento registrado (`authorized_consent=True`).
3. Não há permissão/rede no shell para baixar os checkpoints `S3Gen` (~pesados).

#### Regras preservadas

- TTS **não** é tratado como Voice Conversion.
- `modules/testing/inference_engine.py` exige declaração explícita de tarefa `"vc"` no catálogo e `authorized_consent=True` antes de tentar executar.
