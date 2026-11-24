"""Funcoes compartilhadas pelos scripts da skill ev-avatar-flow."""
from __future__ import annotations

import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PERSONAGENS = RAIZ / "personagens"
API = "https://api.elevenlabs.io/v1"


def sair(msg: str, codigo: int = 1) -> None:
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(codigo)


def ficha(personagem: str) -> dict:
    caminho = PERSONAGENS / personagem.lower() / "ficha.json"
    if not caminho.exists():
        disponiveis = ", ".join(p.name for p in PERSONAGENS.iterdir() if p.is_dir())
        sair(f"personagem '{personagem}' nao existe. Disponiveis: {disponiveis}")
    return json.loads(caminho.read_text(encoding="utf-8"))


def chave_elevenlabs() -> str:
    chave = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not chave:
        sair("defina a variavel de ambiente ELEVENLABS_API_KEY.")
    return chave


def checar_ffmpeg() -> None:
    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            sair(f"{exe} nao encontrado no PATH.")


def rodar(args: list[str]) -> None:
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        sair(f"falhou: {' '.join(args[:3])}...\n{r.stderr[-800:]}")


def duracao(arquivo: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arquivo)],
        capture_output=True, text=True,
    )
    try:
        return round(float(r.stdout.strip()), 2)
    except ValueError:
        return 0.0


def sem_sobrescrever(caminho: Path) -> Path:
    """Nunca sobrescreve: se o arquivo existir, devolve _v2, _v3..."""
    if not caminho.exists():
        return caminho
    base = re.sub(r"_v\d+$", "", caminho.stem)
    n = 2
    while True:
        novo = caminho.with_name(f"{base}_v{n}{caminho.suffix}")
        if not novo.exists():
            return novo
        n += 1


def _normalizar(txt: str) -> list[str]:
    txt = unicodedata.normalize("NFKD", txt.lower())
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", txt).split()


def semelhanca(a: str, b: str) -> float:
    """0 a 1: quanto as duas falas batem, palavra por palavra."""
    return round(difflib.SequenceMatcher(None, _normalizar(a), _normalizar(b)).ratio(), 3)


_MODELO = None


def transcrever(arquivo: Path, modelo: str = "small") -> str:
    global _MODELO
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sair("instale o faster-whisper: pip install faster-whisper")
    if _MODELO is None:
        _MODELO = WhisperModel(modelo, device="auto", compute_type="auto")
    segs, _ = _MODELO.transcribe(str(arquivo), language="pt")
    return " ".join(s.text.strip() for s in segs).strip()


def checar_palavras_criticas(texto: str, f: dict) -> list[str]:
    """Avisa quando uma palavra dificil da ficha (ex.: 'Ventre') some da transcricao."""
    avisos = []
    palavras = _normalizar(texto)
    for p in f.get("palavras_criticas", []):
        if _normalizar(p["palavra"])[0] not in palavras:
            avisos.append(f"'{p['palavra']}' nao aparece na transcricao. {p['explicacao']}")
    return avisos
