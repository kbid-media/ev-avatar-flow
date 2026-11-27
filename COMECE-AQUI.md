# 🎬 Comece aqui: vídeos do Rodrigo e do Davi

Você conversa com o **Claude**. Ele faz a foto, **abre uma página guia** com tudo para copiar e colar no Flow, e troca a voz.
Você só clica onde ele mandar.

> ✅ As conexões (Higgsfield, ElevenLabs, Google Flow) **já estão configuradas na equipe**. Você não precisa criar conta nem conectar nada.

---

## 1 · Instalar (uma vez)

**a)** Abra o **PowerShell** (tecla Windows → digite `powershell` → Enter) e cole:

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/kbideditor1/kbidflow/main/instalar-kit.ps1)))
```

**b)** Ele vai pedir, nesta ordem (é só seguir):
1. **O arquivo das fotos** (`fotos_rodrigo_davi.zip`, que a equipe te mandou no WhatsApp): arraste o arquivo para a janela do PowerShell e aperte Enter.
2. **Instalar o que faltar** (Python, FFmpeg): aperte Enter quando ele perguntar.
3. **Colar a chave do ElevenLabs** que a equipe te mandou no privado.

**c)** No fim aparece uma lista com ✅. Se algum item ficar com ⚠️, mande um print para a equipe.

**d)** Faça a parte do Chrome que ele mostrar (carregar a extensão ⚡ KbidFlow).

---

## 2 · Fazer um vídeo

**a)** Abra o **Claude Code** e escreva, por exemplo:
> quero um take do Rodrigo falando: "A aplicação leva quatro minutos."

**b)** Siga o que ele disser. São 4 etapas e ele mostra em qual você está:

| Etapa | Quem faz | O que acontece |
|---|---|---|
| 1. Foto | Claude | Gera a foto inicial (ele mostra o custo e espera você dizer "pode") |
| 2. Flow | **Você** | Abre sozinha a **página guia**: Copiar imagem → Copiar prompt → gerar → ⋮ Renomear com **Copiar título** |
| 3. Voz | Claude | Troca a voz pela voz clonada |
| 4. Entrega | Claude | Te dá o vídeo pronto |

**c)** Na etapa 2, para baixar do Flow: clique no ⚡ → ligue **Escolher os vídeos** → marque o melhor → **Baixar**. O arquivo sai com o título que você colou. Depois arraste o arquivo para o Claude.

---

## 3 · Só baixar vídeos do Flow

Abra o projeto no Flow → clique no ⚡ → **Baixar vídeos**. Sai em 1080p, em `Downloads\KbidFlow`.

---

## 4 · Gerar em série com o agente do Flow

Para muitos takes de uma vez (um anúncio inteiro), use o **agente do Flow** com a fila da KbidFlow:

**a)** No projeto do Flow: crie os **Personagens** (Rodrigo Ventre / Davi Domnowski) com as fotos do kit.

**b)** Cole a persona do artista nas instruções do agente: **[AGENTE_FLOW.md](AGENTE_FLOW.md)**.

**c)** Peça ao Claude os pedidos do anúncio (ele monta a página com **Copiar fila**) e rode no ⚡ › **🤖 Fila do agente**: primeiro as imagens, confira, depois os vídeos.

Passo a passo e regras: [KbidFlow › docs/AGENTE.md](https://github.com/kbid-media/kbidflow/blob/main/docs/AGENTE.md).

---

## 🆘 Travou?

| O que aconteceu | O que fazer |
|---|---|
| O Claude não entende "take do Rodrigo" | Feche e abra o Claude Code de novo (ele carrega a skill ao abrir) |
| O Claude diz que falta a foto ou o sheet | Rode o comando do passo 1a de novo e arraste o `fotos_rodrigo_davi.zip` |
| "defina a variável ELEVENLABS_API_KEY" | Rode o comando do passo 1a de novo e cole a chave |
| A página guia não abriu | Peça ao Claude: "abre a página guia de novo" |
| Atualizar tudo | Rode o comando do passo 1a de novo |

---

<details>
<summary>Para quem mantém</summary>

- A skill fica em `%USERPROFILE%\.claude\skills\ev-avatar-flow`. O instalador baixa este repositório (público) e copia por cima, sem apagar as fotos.
- **As fotos e os sheets não ficam no GitHub.** Vão no `fotos_rodrigo_davi.zip` (pastas `personagens/` e `exemplos/`), mandado à equipe no privado; o instalador descompacta dentro da skill.
- A chave do ElevenLabs fica na variável de usuário `ELEVENLABS_API_KEY` (nunca no repositório).
- O Higgsfield entra como MCP de usuário: `claude mcp add --transport http --scope user higgsfield https://mcp.higgsfield.ai/mcp`.

</details>
