"""Confere um video ou imagem antes de entregar.

- Video: folha de contato com 4 quadros, grade da boca (2 quadros por segundo) e transcricao da fala.
- Imagem: miniatura ao lado do sheet do personagem, para comparar rosto e proporcao.

Uso:
  python conferir.py ARQUIVO [--personagem davi] [--saida PASTA] [--sem-fala]
Depois abra as imagens geradas e olhe de verdade: rosto, maos, proporcao e boca.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from _comum import PERSONAGENS, checar_ffmpeg, duracao, ficha, rodar, sair, transcrever

IMAGENS = {".png", ".jpg", ".jpeg", ".webp"}
# inicio vertical (fracao da altura) do recorte de 22% que deve conter a boca
RECORTE_BOCA = {"americano": 0.14, "medio": 0.20, "close": 0.34}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo", type=Path)
    ap.add_argument("--personagem", default=None)
    ap.add_argument("--saida", type=Path, default=None)
    ap.add_argument("--sem-fala", action="store_true")
    ap.add_argument("--enquadramento", choices=list(RECORTE_BOCA), default="americano",
                    help="onde fica a boca no quadro (padrao: americano)")
    a = ap.parse_args()
    if not a.arquivo.exists():
        sair(f"nao encontrado: {a.arquivo}")
    checar_ffmpeg()
    saida = a.saida or a.arquivo.parent / "_conferencia"
    saida.mkdir(parents=True, exist_ok=True)
    stem = a.arquivo.stem

    if a.arquivo.suffix.lower() in IMAGENS:
        out = saida / f"{stem}_comparar.jpg"
        if a.personagem:
            sheet = PERSONAGENS / ficha(a.personagem)["id"] / "sheet.jpg"
            rodar(["ffmpeg", "-v", "error", "-y", "-i", str(a.arquivo), "-i", str(sheet), "-filter_complex",
                   "[0]scale=-1:900[a];[1]scale=-1:900[b];[a][b]hstack=2", str(out)])
        else:
            rodar(["ffmpeg", "-v", "error", "-y", "-i", str(a.arquivo), "-vf", "scale=-1:900", str(out)])
        print(f"comparacao: {out}")
        return

    d = duracao(a.arquivo)
    if d <= 0:
        sair("nao consegui ler a duracao do video.")
    quadros = []
    for i, p in enumerate((0.1, 0.4, 0.7, 0.95)):
        q = saida / f"_{stem}_{i}.jpg"
        rodar(["ffmpeg", "-v", "error", "-y", "-ss", f"{d * p:.2f}", "-i", str(a.arquivo), "-frames:v", "1",
               "-vf", "scale=-1:640", str(q)])
        quadros.append(q)
    contato = saida / f"{stem}_quadros.jpg"
    entradas = sum((["-i", str(q)] for q in quadros), [])
    rodar(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", "hstack=4", str(contato)])
    for q in quadros:
        q.unlink(missing_ok=True)

    boca = saida / f"{stem}_boca.jpg"
    rodar(["ffmpeg", "-v", "error", "-y", "-i", str(a.arquivo), "-vf",
           f"fps=2,crop=iw*0.5:ih*0.22:iw*0.25:ih*{RECORTE_BOCA[a.enquadramento]},scale=240:-1,tile=8x2",
           "-frames:v", "1", str(boca)])

    print(f"duracao: {d} s")
    print(f"quadros: {contato}")
    print(f"boca: {boca}  (se a boca nao aparecer, rode de novo com --enquadramento medio ou close)")
    if not a.sem_fala:
        print(f"fala: {transcrever(a.arquivo) or '(sem fala detectada)'}")


if __name__ == "__main__":
    main()
