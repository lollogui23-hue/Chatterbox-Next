# GPU e dispositivos — Chatterbox Next v3.2.5

**Versão:** 3.2.5 · **Data:** 2027-01-02 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commit testado:** `741d10b` (os commits posteriores só mudam documentação e evidências).
**Estado geral: NÃO APROVADA** — falta avaliação humana e há validações pendentes (`RELEASE_REPORT_v3.2.5.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

| Item | Estado | Evidência |
|---|---|---|
| Apple Silicon MPS, TTS 0.1.2 | PASS (só TTS; clonagem e conversão não testadas em MPS) | [53325562175](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562175) |
| Fallback para CPU | PASS | [53325562175](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53325562175) |
| NVIDIA CUDA | NOT TESTED | sem GPU nos runners |

Para testar na sua GPU NVIDIA, com `chatterbox-tts` instalado: `python ci/validate_features.py --out features-out` e confira a linha `device/cuda`.

---

# Histórico — versões anteriores (não é o estado atual)

## GPU e dispositivos — Chatterbox Next v3.2.4

**Versão:** 3.2.4 · **Data:** 2027-01-01 (UTC) · **Ambiente:** runners hospedados do GitHub Actions; CPU (MPS no `macos-latest`); sem GPU NVIDIA.
**Commits testados:** `4ca426e` (recursos e TTS) e `e0a9ab2` (testes unitários e Python 3.9; entre os dois só mudaram `ci/validate_features.py` e a versão fixada do PyAV em dois workflows).
**Estado geral: NÃO APROVADA** — há validações pendentes (ver `RELEASE_REPORT_v3.2.4.md`).
Estados: PASS · FAIL · BLOCKED · NOT TESTED · EXPERIMENTAL · HUMAN REVIEW REQUIRED.

| Item | Estado | Evidência ([53066141564](https://github.com/lollogui23-hue/Chatterbox-Next/actions/runs/53066141564)) |
|---|---|---|
| NVIDIA CUDA: disponibilidade, carga, inferência | NOT TESTED | nenhum runner tem GPU |
| Apple Silicon MPS: carga e TTS | PASS | `macos-latest`, 3,12 s de áudio válido |
| MPS: clonagem, conversão, pt-BR | NOT TESTED | |
| Fallback: pedir CUDA sem GPU e sintetizar no dispositivo devolvido | PASS | 6 jobs |
| Dependências no MPS (`torch` 2.6.0) | PASS | `macos-latest` |

O fallback é novo: `resolve_device` (`modules/hardware_lab/diagnostics.py`), usado por `scripts/validate_tts_real.py`. Ele avisa e registra a troca; não é silencioso. Erros de carga ou inferência são registrados como FAIL com a exceção.

### Testar na sua GPU NVIDIA

```bash
pip install "setuptools<82" chatterbox-tts==0.1.2 librosa
python ci/validate_features.py --out features-out
```

A linha `device/cuda` deve aparecer como PASS. Envie `features-out/features.json`. Clonagem, conversão e PerTh desse script rodam em CPU.
