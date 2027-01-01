# Watermark Report — Chatterbox Next v3.2

> **Histórico.** Estado atual (v3.2.4): [PERTH_VALIDATION_REPORT.md](PERTH_VALIDATION_REPORT.md).

- **Data:** `2026-12-27`
- **Implementação oficial documentada:** **PerTh** (`PerthImplicitWatermarker`, biblioteca `resemble-perth`) nos modelos oficiais da família Chatterbox (original, Multilingual, Turbo, Nano).
- **Exceção crítica:** não presumir suporte em modelos comunitários (`community-ptbr-mlx`) ou irmãos de outra arquitetura (`DramaBox` / LTX-2.3).

## Bug crítico real descoberto (`setuptools >= 82`)

- Fontes públicas confirmam (`resemble-ai/chatterbox#480`, `resemble-ai/Perth#23`, reproduzido em nov/2026) que **`resemble-perth` `1.0.1`** importa `pkg_resources`.
- Em ambientes com **`setuptools >= 82`**, `pkg_resources` foi removido e `perth.PerthImplicitWatermarker` vira silenciosamente **`None`**, causando `TypeError: 'NoneType' object is not callable`.
- **Correções verificadas:**
  1. `pip install "setuptools<82"`
  2. `pip install "git+https://github.com/resemble-ai/Perth.git@master"` (PR `#11` migrou para `importlib.resources`).

## Status experimental nesta VM

| Verificação | Status | Evidência |
| --- | --- | --- |
| Documentação técnica e bug `setuptools>=82` | **PASS** (verificado online) | Issues `#480` e `Perth #23` documentadas em `UPSTREAM_INTEGRATION_REPORT.md`. |
| Execução de `scripts/validate_watermark_perth.py` | **BLOCKED** | `resemble-perth`/`perth` não instalado neste ambiente. |
| Detecção experimental em áudio sintetizado | **UNVERIFIED** | Requer áudio real gerado com PerTh ativo. |
