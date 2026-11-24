---
name: ev-avatar-flow
description: Guia passo a passo, pegando na mão, para fazer um take falado do Davi ou do Rodrigo (Economia Viva) com o método frame inicial → Google Flow → voz clonada. O Claude gera o frame inicial no Higgsfield (GPT Image 2.6) a partir do character sheet, a pessoa anima no Flow, e o Claude troca a voz pelo clone do ElevenLabs. Se a fala sair errada, o Claude refaz a boca no Sync Lipsync. Use quando pedirem "take do Davi", "vídeo do Rodrigo falando", "avatar no Flow", "frame inicial para o Flow", "troca a voz do Davi/Rodrigo", "coloca a voz dele" ou um novo take com esses personagens.
---

# EV Avatar Flow: take falado do Davi ou do Rodrigo

**O método que funcionou (23/11/2026):**
1. O Claude gera a foto inicial com o rosto e a proporção certos.
2. A pessoa anima essa foto no Google Flow.
3. O Claude troca a voz pela voz clonada.

A troca mantém as palavras e o ritmo, então a boca continua sincronizada e não precisa refazer o lipsync.

## Como conduzir (pegando na mão)

A pessoa pode ter TDAH e pouca paciência para texto longo. Então:
- **Uma etapa por vez.** Cada mensagem termina com UMA ação clara para a pessoa ("Sobe esta foto no Flow e me manda o vídeo").
- **Mensagens curtas.** Listas de no máximo 5 itens. Prompt sempre dentro de caixa de código, pronto para copiar.
- **Sempre mostrar onde estamos:** "Etapa 2 de 4: Flow".
- **Dinheiro:** antes de qualquer geração paga (Higgsfield), mostre o custo (`estimate_*`) e espere o "pode". ElevenLabs custa centavos e pode rodar direto quando a pessoa pediu.
- **Conferir antes de entregar:** olhe as imagens e transcreva as falas. Nunca diga "ficou bom" sem ter olhado.
- **Nunca sobrescrever.** Versione tudo (v1, v2...). Os scripts já fazem isso.

## Ferramentas

| Etapa | Ferramenta | Onde |
|---|---|---|
| 1. Frame inicial | GPT Image 2.6 (`gpt_image_2_6`) | MCP `higgsfield` (`media_upload` → PUT → `media_confirm`, `estimate_image_cost`, `generate_image`, `jobs_wait`) |
| 2. Animação | Google Flow | a pessoa faz no navegador |
| 3. Voz | ElevenLabs, voz para voz (`eleven_multilingual_sts_v2`) | `scripts/trocar_voz.py` |
| 3B. Fala nova + boca | ElevenLabs, texto para fala + Sync Lipsync 3 (`sync_so`) | `scripts/fala_clone.py` + MCP `higgsfield` |
| Conferência | FFmpeg + faster-whisper | `scripts/conferir.py` |
| Thumb com nome | Pillow | `scripts/thumb.py` |
| Página guia (Flow) | HTML com Copiar título / imagem / prompt, abre sozinha | `scripts/guia.py` |

**Conexões:** na equipe, Higgsfield, ElevenLabs e as demais conexões já estão configuradas; só verifique se uma ferramenta falhar.
Os scripts rodam com `python` (no Windows, `python3` costuma ser o atalho da Store). Precisam de `ELEVENLABS_API_KEY` no ambiente.
Personagens ficam em `personagens/<id>/`, com `ficha.json` e fotos. Hoje existem `davi` e `rodrigo`.

---

## Etapa 0 de 4: Briefing (no máximo 3 perguntas, já com sugestão)

Pergunte só o que faltar. Ofereça o padrão como primeira opção.
1. **Quem?** Davi ou Rodrigo.
2. **O que ele fala?** No máximo 20 palavras, porque o take do Flow tem ~8 s. Se passar disso, sugira dividir em partes.
3. **Enquadramento:** close, plano médio ou **plano americano** (padrão). O cenário padrão está na ficha; só pergunte se a pessoa quiser outro.

Leia `personagens/<id>/ficha.json`, em especial `palavras_criticas` e `erros_conhecidos`.
Pasta de saída: `<pasta do personagem no projeto>/TAKES/<AAAA-MM-DD>_<assunto>/`. Em `D:/IA` é `D:/IA/KBID/<Nome>/TAKES/...`. Se não houver padrão, use `./takes/<id>/<data>_<assunto>/`.

## Etapa 1 de 4: Frame inicial (Claude faz)

1. Monte o prompt com `prompts/frame_inicial.md` e os campos da ficha.
2. Suba as 3 referências da ficha: `media_upload` com os 3 nomes de arquivo. Para cada uma:
   ```bash
   curl -X PUT -H "Content-Type: image/jpeg" -H "If-None-Match: *" --data-binary @ARQUIVO "UPLOAD_URL"
   ```
   O cabeçalho `If-None-Match: *` é obrigatório: a URL é assinada com ele e, sem ele, o upload falha. Depois rode `media_confirm` (type `image`) com os 3 ids.
3. Rode `estimate_image_cost`, mostre o custo e espere o "pode" (deu 4 créditos em 23/11/2026).
4. Rode `generate_image` com o `quote_ref` e espere com `jobs_wait`. Baixe para `01_frame/frame_v1.png`.
5. **Confira olhando a imagem.** `python scripts/conferir.py 01_frame/frame_v1.png --personagem <id>` coloca o frame ao lado do sheet. Veja:
   - O rosto é dele?
   - A proporção bate com a figura em pé do sheet? (Davi: robusto, cabeça grande, tronco largo e curto.)
   - As mãos têm 5 dedos?
   - Ele está de frente ou em diagonal, nunca de perfil?

   Se algo falhar, ajuste o prompt e gere a v2. Mostre o custo antes.
6. Mande a imagem para a pessoa e pergunte: "O rosto e o corpo estão certos?"

## Etapa 2 de 4: Flow (a pessoa faz)

**Sempre gere e abra a PÁGINA GUIA** (é ela que a pessoa usa; o chat só aponta para ela):
1. Monte `<pasta>/02_flow/takes.json` com o(s) take(s):
   ```json
   {"titulo": "Rodrigo · <assunto>", "config_flow": "Vídeo · Frames · 9:16 · x1",
    "takes": [{"nome": "<id>_<assunto>_t01", "duracao": 8, "frame": "<pasta>/01_frame/frame_v1.png",
               "prompt": "<prompt de prompts/flow.md preenchido>", "tags": ["Rodrigo", "Plano americano"]}]}
   ```
   O `nome` é o **título** que o vídeo vai ter no Flow e no arquivo: curto, sem espaço (ex.: `rodrigo_cartao_t01`). Se a fala tiver palavra difícil, escreva do jeito da ficha (ex.: "VEN-TRE") e inclua a linha de PRONÚNCIA no prompt.
2. Rode `python scripts/guia.py "<pasta>/02_flow/takes.json"`. A página abre sozinha no navegador.
   Para uma série com roteiro no formato `## nome · N s` + `Imagem inicial` + bloco do prompt, use `python scripts/guia.py ROTEIRO.md --frames <pasta dos frames> [--so take1,take2]`.
3. No chat, mande só: "Abri a página guia. Siga os 5 passos do topo: copiar imagem, copiar prompt, gerar, ⋮ › Renomear com **Copiar título**, baixar com o ⚡ KbidFlow."

Termine com: "Quando baixar o vídeo, me manda o caminho do arquivo (ou arrasta ele aqui)."
Se a página não abrir, mande o caminho do `.html` como link para a pessoa clicar.
Para baixar, a pessoa usa a extensão ⚡ **KbidFlow** (1080p, `Downloads\KbidFlow`). Se ela não tiver a extensão, mande o comando de instalação do `COMECE-AQUI.md`.
Se a pessoa disser que o corpo mudou no vídeo, sugira gerar de novo no Flow reforçando "manter exatamente o corpo e a proporção da imagem inicial".

## Etapa 3 de 4: Voz (Claude faz)

```bash
python scripts/trocar_voz.py "CAMINHO_DO_VIDEO" --personagem <id> --fala "FALA DO BRIEFING" --saida "<pasta>/03_voz"
```

O script gera duas versões, `estavel` e `solto`. Depois transcreve e compara com o original e grava um `relatorio.json`.
- **Fala e duração iguais** (`igual_ao_original` ≥ 0.9 e diferença menor que 0.15 s): pronto, vá para a Etapa 4.
- **O vídeo do Flow falou errado** (`original_vs_esperada` < 0.85, aviso de pronúncia, palavra trocada, fala cortada): vá para a **3B**.

### 3B: fala nova + boca refeita (só se precisar)

1. `python scripts/fala_clone.py --personagem <id> --texto "FALA" --saida "<pasta>/03_voz"`. Confira se a transcrição bate. Se não bater, gere de novo, porque o resultado varia.
2. Suba o mp3 no Higgsfield (`media_upload` → PUT com `Content-Type: audio/mpeg` e `If-None-Match: *` → `media_confirm` type `audio`).
3. O vídeo do Flow também precisa subir (type `video`, `Content-Type: video/mp4`).
4. Rode `estimate_video_cost` com `model: sync_so`, `sync_mode: cut_off`, `medias: [{input_video}, {input_audio}]`. Mostre o custo (~29 a 36 créditos por 7 a 10 s) e espere o "pode".
5. `generate_video` → `jobs_wait` → baixe. Confira com `conferir.py VIDEO --enquadramento americano|medio|close`: a fala e a grade da boca.

## Etapa 4 de 4: Entrega

1. Mande as duas versões e pergunte qual ficou melhor, a estável ou a solta.
2. Ofereça, sem empurrar:
   - **Thumb com nome:** `python scripts/thumb.py --video V --tempo T --nome "DAVI" --tag "TAKE 1" --saida thumb.jpg`. Escolha um segundo com sorriso. O texto fica embaixo e não cobre o rosto.
   - **Resumo das tecnologias:** uma caixa de código assim:
     ```
     DAVI – TAKE X
     Foto base: GPT Image 2.6 (Higgsfield), a partir do character sheet e de fotos reais.
     Vídeo: Google Flow, animando a foto base.
     Voz: ElevenLabs (voz para voz) com o clone da voz do Davi, versão solta.
     ```
3. Termine dizendo o que foi gasto: créditos do Higgsfield e "centavos" do ElevenLabs.

---

## O que NÃO fazer (já deu errado)

- **Intone (Higgsfield)** ignorou o áudio enviado e gerou uma fala embaralhada. Não use para levar a voz certa.
- **Seedance 2.5 sozinho** acerta o rosto, mas inventa a voz e erra nomes ("Vente"). Serve como plano B de imagem, nunca de voz.
- **Quadro de vídeo gerado por outra IA como referência de rosto:** o rosto deixa de ser ele. Use sempre as fotos da ficha.
- **`eleven_v3` em texto para fala** errou "Ventre". Use `eleven_multilingual_v2`, que já é o padrão do script.
- **Codex/imagegen** deu erro de modelo (`gpt-6.1-terra` não suportado) em 23/11/2026. Se o Codex não responder, use o Higgsfield.

## Adicionar um personagem novo

Crie `personagens/<id>/` com:
- `sheet.jpg`, com uma figura em pé de corpo inteiro;
- 2 fotos reais (`rosto.jpg` e mais uma);
- `ficha.json`, copiado de um personagem existente, com o `elevenlabs_voice_id` do clone, `dna_en`, roupa, cenário e `palavras_criticas`.
