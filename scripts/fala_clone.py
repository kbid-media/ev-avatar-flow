"""Gera uma fala com a voz clonada do personagem (ElevenLabs, texto para fala) e confere.

Use quando o video do Flow falou errado (palavras trocadas, nome errado, fala cortada):
gera o audio certo aqui e depois a boca e refeita no Sync Lipsync (Higgsfield).

Uso:
  python fala_clone.py --personagem rodrigo --texto "Oi, eu sou o Rodrigo Ventre." [--saida PASTA]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import requests

from _comum import (API, chave_elevenlabs, checar_ffmpeg, checar_palavras_criticas, duracao,
                    ficha, sair, sem_sobrescrever, semelhanca, transcrever)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--personagem", required=True)
    ap.add_argument("--texto", required=True)
    ap.add_argument("--saida", type=Path, default=Path("."))
    ap.add_argument("--modelo", default="eleven_multilingual_v2",
                    help="eleven_multilingual_v2 (padrao, acertou 'Ventre') ou eleven_v3")
    ap.add_argument("--estabilidade", type=float, default=0.5)
    a = ap.parse_args()

    checar_ffmpeg()
    f = ficha(a.personagem)
    a.saida.mkdir(parents=True, exist_ok=True)
    mp3 = sem_sobrescrever(a.saida / f"fala_{f['id']}_v1.mp3")

    r = requests.post(
        f"{API}/text-to-speech/{f['voz']['elevenlabs_voice_id']}?output_format=mp3_44100_192",
        headers={"xi-api-key": chave_elevenlabs(), "Content-Type": "application/json"}, timeout=300,
        json={"text": a.texto, "model_id": a.modelo,
              "voice_settings": {"stability": a.estabilidade, "similarity_boost": 0.9, "style": 0.15,
                                 "use_speaker_boost": True}})
    if r.status_code != 200:
        sair(f"ElevenLabs respondeu {r.status_code}: {r.text[:300]}")
    mp3.write_bytes(r.content)

    fala = transcrever(mp3)
    rel = {"arquivo": str(mp3), "duracao": duracao(mp3), "texto": a.texto, "transcricao": fala,
           "semelhanca": semelhanca(fala, a.texto), "avisos_pronuncia": checar_palavras_criticas(fala, f)
           if any(p["palavra"].lower() in a.texto.lower() for p in f.get("palavras_criticas", [])) else []}
    print(json.dumps(rel, ensure_ascii=False, indent=1))
    if rel["semelhanca"] < 0.85 or rel["avisos_pronuncia"]:
        print("\nATENCAO: a fala gerada nao bate com o texto. Gere de novo (o resultado varia) antes de seguir.")
    if rel["duracao"] > 8.0:
        print("\nAVISO: passou de 8 s. O take do Flow tem ~8 s; encurte o texto ou o Sync vai cortar.")


if __name__ == "__main__":
    main()
