# ev-avatar-flow

Skill para o Claude Code que guia, passo a passo, a criação de um take falado dos apresentadores do **Economia Viva** (Davi e Rodrigo):

1. **Frame inicial:** o Claude gera a foto no Higgsfield (GPT Image 2.6), usando o character sheet para acertar o rosto e a proporção do corpo.
2. **Animação:** a pessoa anima a foto no Google Flow.
3. **Voz:** o Claude troca a voz pelo clone do ElevenLabs, mantendo a fala e a sincronia da boca. Se a fala saiu errada, gera a fala certa e refaz a boca no Sync Lipsync.
4. **Entrega:** vídeo em duas versões de voz, thumb com o nome e resumo das tecnologias.

O roteiro completo está em [`SKILL.md`](SKILL.md).

## Instalação

**Equipe: veja o [`COMECE-AQUI.md`](COMECE-AQUI.md)** (um comando instala tudo).

As **fotos e character sheets não ficam neste repositório**. Elas vêm num `fotos_rodrigo_davi.zip` (pastas `personagens/` e `exemplos/`), enviado no privado, que vai descompactado dentro da pasta da skill.

Manual:
```bash
git clone https://github.com/kbideditor1/ev-avatar-flow.git
# Claude Code: a skill precisa estar em ~/.claude/skills/ev-avatar-flow
# descompacte o fotos_rodrigo_davi.zip dentro dela
pip install -r requirements.txt
```

Também é preciso ter:
- **FFmpeg** no PATH.
- A variável de ambiente **`ELEVENLABS_API_KEY`** da conta dona dos clones de voz. Os `voice_id` das fichas só funcionam nessa conta.
- O MCP do **Higgsfield** conectado no Claude Code: `claude mcp add --transport http --scope user higgsfield https://mcp.higgsfield.ai/mcp`, depois faça login com `/mcp`.
- Acesso ao **Google Flow** no navegador.

## Estrutura

```
SKILL.md                 roteiro que o Claude segue (etapas 0 a 4)
personagens/<id>/        ficha.json (as fotos e o sheet vêm no zip, fora do GitHub)
prompts/frame_inicial.md modelo de prompt do frame (GPT Image 2.6)
prompts/flow.md          modelo de prompt do Flow + passo a passo para a pessoa
scripts/trocar_voz.py    troca a voz do vídeo pelo clone e confere a fala
scripts/fala_clone.py    gera uma fala nova com o clone (caminho B, com Sync)
scripts/conferir.py      quadros, grade da boca e transcrição de um vídeo ou imagem
scripts/thumb.py         thumb 1080x1920 com etiqueta e nome
exemplos/                frame aprovado de referência
```

## Uso rápido dos scripts

```bash
python scripts/trocar_voz.py video_do_flow.mp4 --personagem davi --fala "texto esperado"
python scripts/fala_clone.py --personagem rodrigo --texto "Oi, eu sou o Rodrigo Ventre."
python scripts/conferir.py video.mp4
python scripts/thumb.py --video video.mp4 --tempo 7.5 --nome "DAVI" --tag "TAKE 1" --saida thumb.jpg
```

Repositório privado. As fotos e as vozes são dos apresentadores do Economia Viva e só devem ser usadas nos projetos deles.
