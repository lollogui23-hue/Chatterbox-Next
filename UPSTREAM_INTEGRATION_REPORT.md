# Upstream Integration Report — Chatterbox Next v3.2

> **Histórico.** Estado atual: [RELEASE_REPORT_v3.2.4.md](RELEASE_REPORT_v3.2.4.md).

- **Data da verificação online (via pesquisa web):** `2026-12-27`
- **Status do repositório oficial (`resemble-ai/chatterbox`):** arquivado como pesquisa aposentada desde **agosto de 2026** (licença **MIT**, sem suporte oficial nem novas releases previstas).

## Fatos upstream verificados

| Fonte oficial | Versão / Ref verificada | Data | Observação |
| --- | --- | --- | --- |
| GitHub Releases | `v0.1.2` (`eb90621`) | `2025-06-12/13` | Única tag publicada no GitHub Releases. |
| GitHub `master` | `ab55923` (`Update README (#581)`) | `2026` | Contém `nano=True` e `t3_model="v3"`. |
| PyPI `chatterbox-tts` | `0.1.7` (`108.5 kB` wheel) | `2026-03-26` | Inclui `Chatterbox`, `Turbo` e `Multilingual`; **não** inclui `nano=True` nem `t3_model="v3"`. |
| Histórico PyPI | `0.1`, `0.1.1`, `0.1.2`, `0.1.3`, `0.1.4`, `0.1.5`, `0.1.6`, `0.1.7` | `2025-05-28` a `2026-03-26` | 8 versões verificadas no índice oficial. |
| Hugging Face `ResembleAI/Chatterbox-Multilingual-pt-br` | `t3_pt_br.safetensors` (`2.14 GB`) | Verified `2026-12-27` | SHA-256 `074aaf65255eb9cb960288f7cc72e09d3b5008f6e0b14868c0d4e5b0bd7cbb6c`. |

## Requisitos de runtime oficiais (documentados)

- Python `>=3.10` (recomendado Python `3.11`, testado upstream em Debian 11).
- `torch==2.6.0` e `torchaudio==2.6.0` (CUDA 12.4 em Linux `x86_64`).
- **Correção crítica de watermark (`resemble-perth` `1.0.1`):** fixar `setuptools<82` ou instalar `git+https://github.com/resemble-ai/Perth.git@master` (issues `#480` e `Perth #23`).

## Diferenciação: oficial vs comunitário

- **Oficiais:** `resemble-ai/chatterbox`, `ResembleAI/chatterbox`, `ResembleAI/Chatterbox-Multilingual-pt-br`, `chatterbox-turbo`, `chatterbox-nano`, `chatterbox-flash`.
- **Comunitários (não oficiais):** `theoracleguy/Chatterbox-Multilingual-pt-br-MLX`, `devnen/Chatterbox-TTS-Server`.
- Nenhum código externo foi copiado para esta skill sem verificação de licença; a skill atua como camada de auditoria, orquestração e validação compatível com MIT.

## Status de consulta online

- **Via pesquisa web nesta sessão:** **PASS** (dados acima verificados em `2026-12-27`).
- **Via Python `urllib` dentro da VM sandbox:** **BLOCKED** (sem saída de rede na VM).
