"""Gera a PÁGINA GUIA de um lote de takes para o Flow e abre no navegador.

Cada take vira um card com: nome (botão Copiar título), duração, fala, frame inicial (Copiar imagem / arrastar),
prompt (Copiar prompt) e um check de feito com barra de progresso. A página é um HTML único (as imagens vão
dentro dele), então funciona offline e dá para mandar para outra pessoa.

Uso:
    python guia.py ROTEIRO.md [--frames PASTA] [--titulo "Nome"] [--saida guia.html] [--so a,b] [--nao-abrir]
    python guia.py takes.json [--saida guia.html] [--nao-abrir]

ROTEIRO.md (formato do prompts_flow_v2.md), por take:
    ## v4_t03 · 8 s
    Imagem inicial: `v4_t03_frame_v1.png`          (ou `último quadro do take v4_t04a`)
    ```
    prompt
    ```

takes.json:
    {"titulo": "...", "subtitulo": "...", "config_flow": "Vídeo · Frames · 9:16 · x1",
     "takes": [{"nome": "rodrigo_t01", "duracao": 8, "frame": "C:/.../frame_v1.png", "prompt": "...",
                "tags": ["Rodrigo", "Plano americano"], "continua_de": null}]}
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import json
import os
import re
import sys
import webbrowser
from pathlib import Path

TAKE_RE = re.compile(
    r"^##\s+(?P<nome>[\w.-]+)\s*·\s*(?P<dur>\d+)\s*s\b.*?$(?P<corpo>.*?)^```[^\n]*\n(?P<prompt>.*?)\n```",
    re.S | re.M,
)


def ler_roteiro(md: Path, frames: Path) -> dict:
    texto = md.read_text(encoding="utf-8")
    h1 = re.search(r"^#\s+(.+)$", texto, re.M)
    takes = []
    for m in TAKE_RE.finditer(texto):
        ini = re.search(r"Imagem inicial:\s*`([^`]+)`", m.group("corpo"))
        ref = ini.group(1).strip() if ini else None
        ult = re.search(r"último quadro do take\s+([\w.-]+)", ref or "", re.I)
        takes.append(
            {
                "nome": m.group("nome"),
                "duracao": int(m.group("dur")),
                "frame": None if (ult or not ref) else str(frames / ref),
                "continua_de": ult.group(1) if ult else None,
                "prompt": m.group("prompt").strip(),
            }
        )
    return {"titulo": h1.group(1).strip() if h1 else md.stem, "takes": takes}


def imagem_b64(caminho: str | None) -> str | None:
    if not caminho:
        return None
    p = Path(caminho)
    if not p.exists():
        print(f"AVISO: frame não encontrado: {p}", file=sys.stderr)
        return None
    try:
        from PIL import Image

        im = Image.open(p).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=92)  # resolução cheia: é a imagem que vai para o Flow
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except ImportError:
        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def fala_de(prompt: str) -> str:
    m = re.search(r"[\"“]([^\"”]{3,})[\"”]", prompt)
    return m.group(1) if m else ""


def grupo_de(nome: str) -> str:
    m = re.match(r"(v\d+)_", nome)
    return m.group(1) if m else "takes"


CSS = """:root{--bg:#f6f4ef;--card:#fff;--ink:#1d1f24;--muted:#6b6f78;--line:#e2ddd2;--accent:#1f3a5f;--accent-ink:#fff;--title:#f5a524;--ok:#2f7d4f;--soft:#eef2f7}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#15171b;--card:#1e2127;--ink:#eceae4;--muted:#9aa0aa;--line:#2e323a;--accent:#8fb3e0;--accent-ink:#0f1720;--ok:#6cc58f;--soft:#232a35}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:20px 16px 80px}h1{font-size:24px;margin:0 0 2px}.lead{color:var(--muted);margin:0 0 14px}
.steps{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 18px;margin-bottom:12px}.steps ol{margin:6px 0 0;padding-left:22px}.steps li{margin:3px 0}
.cfg{display:inline-block;background:var(--soft);border-radius:8px;padding:2px 8px;font-weight:600}
.progress{position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 0;border-bottom:1px solid var(--line);display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.progress nav a{color:var(--accent);margin-right:10px;text-decoration:none;font-weight:600}.bar{flex:1;min-width:120px;height:10px;background:var(--line);border-radius:5px;overflow:hidden}.bar i{display:block;height:100%;background:var(--ok);width:0;transition:width .3s}
#count{font-weight:700}
h2{margin:26px 0 10px;font-size:20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:14px}.card.is-done{opacity:.45}
.card header{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:8px}
.name{font:800 22px/1.1 ui-monospace,Consolas,monospace;letter-spacing:-.5px}
.tag{font-size:12px;padding:2px 8px;border-radius:999px;background:var(--soft)}.dur{background:var(--accent);color:var(--accent-ink);font-weight:700;font-size:14px;padding:3px 10px;border-radius:999px}
.done{margin-left:auto;display:flex;gap:6px;align-items:center;cursor:pointer;font-weight:600}.done input{width:20px;height:20px}
.fala{margin:4px 0 10px;font-size:16px;font-style:italic}
.grid{display:grid;grid-template-columns:190px 1fr;gap:14px;align-items:start}
.ref{margin:0;display:flex;flex-direction:column;gap:6px;align-items:stretch}
.ref img{width:190px;height:338px;object-fit:cover;border-radius:10px;border:1px solid var(--line);cursor:grab}
.cont{width:190px;height:338px;border-radius:10px;border:2px dashed var(--line);display:flex;align-items:center;justify-content:center;text-align:center;padding:12px;color:var(--muted);font-size:13px}
pre{white-space:pre-wrap;margin:0 0 8px;font:13px/1.45 ui-monospace,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px;max-height:240px;overflow:auto}
.row{display:flex;gap:8px;flex-wrap:wrap}
.btn{font:inherit;font-size:14px;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:8px 14px;border-radius:9px;cursor:pointer}
.btn.primary{background:var(--accent);color:var(--accent-ink);border-color:var(--accent);font-weight:700}
.btn.title{background:var(--title);color:#1d1f24;border-color:var(--title);font-weight:800}
.btn.ok{background:var(--ok)!important;border-color:var(--ok)!important;color:#fff!important}
@media (max-width:640px){.grid{grid-template-columns:1fr}.ref img,.cont{width:100%;height:auto;aspect-ratio:9/16}}"""

JS = """document.querySelectorAll("img[data-ref]").forEach(i=>i.src=IMGS[i.dataset.ref]);
function flash(b,t){const o=b.textContent;b.textContent=t;b.classList.add("ok");setTimeout(()=>{b.textContent=o;b.classList.remove("ok")},1400)}
async function copyText(t){try{await navigator.clipboard.writeText(t);return true}catch(e){const a=document.createElement("textarea");a.value=t;document.body.append(a);a.select();const ok=document.execCommand("copy");a.remove();return ok}}
document.addEventListener("click",async e=>{const b=e.target.closest("button");if(!b)return;
 if(b.dataset.copytitle){await copyText(b.dataset.copytitle);flash(b,"Título copiado!")}
 if(b.dataset.copytext){await copyText(PROMPTS[b.dataset.copytext]);flash(b,"Prompt copiado!")}
 if(b.dataset.copyimg){const img=document.querySelector('img[data-ref="'+b.dataset.copyimg+'"]');try{const c=document.createElement("canvas");c.width=img.naturalWidth;c.height=img.naturalHeight;c.getContext("2d").drawImage(img,0,0);const blob=await new Promise(r=>c.toBlob(r,"image/png"));await navigator.clipboard.write([new ClipboardItem({"image/png":blob})]);flash(b,"Imagem copiada!")}catch(err){flash(b,"Arraste a foto")}}});
let done={};try{done=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
function upd(){const bx=[...document.querySelectorAll('input[data-key]')];let n=0;bx.forEach(x=>{x.closest(".card").classList.toggle("is-done",x.checked);if(x.checked)n++});document.getElementById("count").textContent=n+" de "+bx.length+" prontos";document.getElementById("bar").style.width=(100*n/bx.length)+"%"}
document.querySelectorAll('input[data-key]').forEach(x=>{x.checked=!!done[x.dataset.key];x.addEventListener("change",()=>{done[x.dataset.key]=x.checked;try{localStorage.setItem(KEY,JSON.stringify(done))}catch(e){};upd()})});upd();"""


def montar(dados: dict) -> str:
    takes = dados["takes"]
    titulo = dados.get("titulo") or "Guia Flow"
    config = dados.get("config_flow") or "Vídeo · Frames · 9:16 · x1"
    e = html.escape
    grupos: dict[str, list] = {}
    for t in takes:
        grupos.setdefault(grupo_de(t["nome"]), []).append(t)
    prompts = {t["nome"]: t["prompt"] for t in takes}
    imgs = {t["nome"]: b for t in takes if (b := imagem_b64(t.get("frame")))}

    partes = [f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(titulo)}</title><style>{CSS}</style></head><body><div class="wrap">']
    partes.append(f"<h1>{e(titulo)}</h1>")
    partes.append(f'<p class="lead">{e(dados.get("subtitulo") or f"{len(takes)} takes para gerar no Google Flow")}</p>')
    partes.append(
        '<div class="steps"><b>Para cada take, de cima para baixo:</b><ol>'
        "<li>No Flow, deixe a caixa assim: <span class=\"cfg\">" + e(config) + "</span> e a <b>duração do card</b> (⏱).</li>"
        "<li><b>Copiar imagem</b> e cole no <b>Início</b> do Flow (Ctrl+V), ou arraste a foto.</li>"
        "<li><b>Copiar prompt</b>, cole na caixa e gere.</li>"
        "<li>Ficou bom? No vídeo, clique em <b>⋮ › Renomear</b>, clique em <b>Copiar título</b> aqui e cole lá.</li>"
        "<li>Baixe com o ⚡ <b>KbidFlow</b> (sai em 1080p já com o nome certo) e marque <b>✓ Feito</b>.</li>"
        "</ol></div>"
    )
    nav = "".join(f'<a href="#{g}">{e(g.upper() if g.startswith("v") else g)}</a>' for g in grupos)
    partes.append(f'<div class="progress"><nav>{nav}</nav><div class="bar"><i id="bar"></i></div><span id="count"></span></div>')
    for g, lista in grupos.items():
        partes.append(f'<section id="{e(g)}"><h2>{e(g.upper() if g.startswith("v") else g)}</h2>')
        for t in lista:
            n = t["nome"]
            tags = "".join(f'<span class="tag">{e(x)}</span>' for x in (t.get("tags") or []))
            fala = fala_de(t["prompt"])
            if n in imgs:
                ref = (
                    f'<figure class="ref"><img data-ref="{e(n)}" alt="{e(n)}" draggable="true">'
                    f'<button class="btn" data-copyimg="{e(n)}">Copiar imagem</button></figure>'
                )
            elif t.get("continua_de"):
                ref = f'<div class="cont">Começa do <b>&nbsp;último quadro&nbsp;</b> do {e(t["continua_de"])}<br>(no Flow: abra o {e(t["continua_de"])}, vá ao fim e use "Salvar frame")</div>'
            else:
                ref = '<div class="cont">Só texto (sem imagem inicial)</div>'
            partes.append(
                f'<article class="card" id="{e(n)}"><header><span class="name">{e(n)}</span>'
                f'<button class="btn title" data-copytitle="{e(n)}">Copiar título</button>'
                f'<span class="dur">⏱ {int(t.get("duracao") or 8)} s</span>{tags}'
                f'<label class="done"><input type="checkbox" data-key="{e(n)}"> Feito</label></header>'
                + (f'<p class="fala">“{e(fala)}”</p>' if fala else "")
                + f'<div class="grid">{ref}<div><pre>{e(t["prompt"])}</pre>'
                f'<div class="row"><button class="btn primary" data-copytext="{e(n)}">Copiar prompt</button></div></div></div></article>'
            )
        partes.append("</section>")
    chave = "guia_" + re.sub(r"[^a-z0-9]+", "_", titulo.lower()).strip("_")
    partes.append(
        "<script>const PROMPTS=" + json.dumps(prompts, ensure_ascii=False) + ";const IMGS=" + json.dumps(imgs)
        + ";const KEY=" + json.dumps(chave) + ";" + JS + "</script></div></body></html>"
    )
    return "".join(partes)


def sem_sobrescrever(p: Path) -> Path:
    if not p.exists():
        return p
    base = re.sub(r"_v\d+$", "", p.stem)
    n = 2
    while (q := p.with_name(f"{base}_v{n}{p.suffix}")).exists():
        n += 1
    return q


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", type=Path, help="roteiro .md ou takes .json")
    ap.add_argument("--frames", type=Path, help="pasta dos frames (roteiro .md; padrão: <pasta do roteiro>/frames)")
    ap.add_argument("--titulo")
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--so", help="só estes takes, separados por vírgula")
    ap.add_argument("--nao-abrir", action="store_true")
    a = ap.parse_args()

    if a.entrada.suffix.lower() == ".json":
        dados = json.loads(a.entrada.read_text(encoding="utf-8"))
    else:
        dados = ler_roteiro(a.entrada, a.frames or a.entrada.parent / "frames")
    if a.titulo:
        dados["titulo"] = a.titulo
    if a.so:
        quero = {s.strip() for s in a.so.split(",")}
        dados["takes"] = [t for t in dados["takes"] if t["nome"] in quero]
    if not dados["takes"]:
        raise SystemExit("ERRO: nenhum take encontrado.")

    saida = sem_sobrescrever(a.saida or a.entrada.with_name("guia_" + re.sub(r"[^\w-]+", "_", a.entrada.stem) + ".html"))
    saida.write_text(montar(dados), encoding="utf-8")
    print(f"OK: {saida}  ({len(dados['takes'])} takes, {saida.stat().st_size // 1024} KB)")
    if not a.nao_abrir:
        try:
            os.startfile(str(saida))  # Windows: abre no navegador padrão
        except AttributeError:
            webbrowser.open(saida.resolve().as_uri())


if __name__ == "__main__":
    main()
