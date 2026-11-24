"""Thumb vertical 1080x1920 com etiqueta e nome, para mandar junto do video.

O nome fica no terco de baixo, sobre um degrade escuro, sem cobrir o rosto.

Uso:
  python thumb.py --video VIDEO --tempo 7.5 --nome "DAVI" --tag "TAKE 3" --saida thumb_take3_davi.jpg
  python thumb.py --imagem FOTO.png --nome "RODRIGO VENTRE" --tag "TAKE 1" --saida thumb.jpg
"""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from _comum import checar_ffmpeg, sair, sem_sobrescrever

FONTES = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf",
          "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
W, H = 1080, 1920
AMARELO, ESCURO = (242, 178, 62), (12, 16, 28)


def fonte(tam: int):
    from PIL import ImageFont
    for f in FONTES:
        if Path(f).exists():
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", type=Path)
    ap.add_argument("--tempo", type=float, default=1.0, help="segundo do quadro (escolha um com sorriso)")
    ap.add_argument("--imagem", type=Path)
    ap.add_argument("--nome", required=True)
    ap.add_argument("--tag", default="")
    ap.add_argument("--saida", type=Path, required=True)
    a = ap.parse_args()
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        sair("instale o Pillow: pip install pillow")

    if a.video:
        checar_ffmpeg()
        tmp = Path(tempfile.gettempdir()) / "ev_thumb_quadro.jpg"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.tempo), "-i", str(a.video),
                            "-frames:v", "1", "-q:v", "2", str(tmp)], capture_output=True, text=True)
        if r.returncode != 0:
            sair(r.stderr[-400:])
        fonte_img = tmp
    elif a.imagem:
        fonte_img = a.imagem
    else:
        sair("passe --video ou --imagem")

    im = Image.open(fonte_img).convert("RGB")
    esc = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))

    mascara = Image.new("L", (1, H))
    for j in range(H):
        t = max(0.0, (j - H * 0.58) / (H * 0.42))
        mascara.putpixel((0, j), int(235 * min(1.0, t) ** 1.3))
    im = Image.composite(Image.new("RGB", (W, H), (8, 12, 24)), im, mascara.resize((W, H)))
    d = ImageDraw.Draw(im)

    if a.tag:
        ft = fonte(52)
        tw = d.textlength(a.tag, font=ft)
        d.rounded_rectangle((80, 1560, 80 + tw + 56, 1644), radius=42, fill=AMARELO)
        d.text((108, 1569), a.tag, font=ft, fill=ESCURO)
    tam = 118
    fn = fonte(tam)
    while d.textlength(a.nome, font=fn) > W - 160 and tam > 40:
        tam -= 4
        fn = fonte(tam)
    d.text((80, 1665), a.nome, font=fn, fill=(255, 255, 255))
    d.rectangle((80, 1830, 220, 1838), fill=AMARELO)

    out = sem_sobrescrever(a.saida)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
