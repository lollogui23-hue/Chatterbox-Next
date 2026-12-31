# Limitações conhecidas — v3.2.3 (2026-12-30)

## Áudio
- Nenhuma avaliação humana (`UNVERIFIED`, ver `HUMAN_EVALUATION.md`).
- WER/CER vêm de um reconhecedor (faster-whisper), não de ouvintes: erro do reconhecedor e erro da síntese se confundem.
- As referências de `ci/ptbr_references.json` foram escritas à mão pelo Claude e não foram revisadas por uma pessoa.
- "Olá, tudo bem?" pode sair ininteligível com o pacote pt-BR, dependendo da semente (ver `TTS_VALIDATION_REPORT.md`). Não corrigido.
- Poucas sementes e um só modelo pt-BR; os números não generalizam para outras vozes ou textos.

## Normalizador pt-BR
- Fica como escrito: gênero desconhecido após 1, 2 ou centenas; decimais com ponto; `dd/mm` sem "dia"; moedas estrangeiras.
- `HH:MM` sem "às/das/até as" só é convertido com zero à esquerda (`08:05`; `10:05` fica).
- Identificadores são reconhecidos pelo rótulo imediatamente anterior (telefone, ligue, ramal, código, protocolo, senha, CPF, CNPJ, CEP, RG, versão). Sem rótulo, um número curto é lido como quantidade.
- Homógrafos não são desambiguados.

## Plataformas
- macOS Intel com Python 3.9: o `chatterbox-tts` não é instalado pela validação; a síntese só foi executada com 3.11.
- macOS Intel: configuração experimental (torch 2.2.2, NumPy 1.26.4). O `chatterbox-tts==0.1.2` exige torch/torchaudio 2.6.0, que não existem para macOS x86_64; o `pip check` acusa o conflito. Sem suporte oficial.
- 0.1.2 não tem o módulo multilíngue; o modo `ptbr` usa o código upstream fixado no commit `cc812d3` e só foi executado no Linux.
- GPU (CUDA/MPS), Voice Conversion e a marca d'água PerTh em áudio gerado não foram validados nesta versão.

## Outras
- `checkpoint_diff` pode apontar falsa diferença de dtype (`F32` x `torch.float32`). Encontrada na validação Python 3.9 e não corrigida.
