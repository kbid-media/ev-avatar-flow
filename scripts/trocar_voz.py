"""Troca a voz de um video pela voz clonada do personagem (ElevenLabs, voz para voz).

Mantem as palavras e o ritmo, entao a boca continua sincronizada.
Gera duas versoes: 'estavel' (mais firme) e 'solto' (mais variacao).
Depois transcreve original e versoes e confere se a fala e a duracao bateram.

Uso:
  python trocar_voz.py VIDEO --personagem davi [--fala "texto esperado"] [--saida PASTA]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import requests

from _comum import (API, chave_elevenlabs, checar_ffmpeg, checar_palavras_criticas, duracao,
                    ficha, rodar, sair, sem_sobrescrever, semelhanca, transcrever)

VARIANTES = {"estavel": 0.6, "solto": 0.4}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--personagem", required=True, help="davi | rodrigo")
    ap.add_argument("--fala", default="", help="texto que o personagem deveria falar (opcional, para conferir)")
    ap.add_argument("--saida", type=Path, default=None, help="pasta de saida (padrao: ao lado do video)")
    ap.add_argument("--so", choices=list(VARIANTES), default=None, help="gerar so uma variante")
    a = ap.parse_args()

    if not a.video.exists():
        sair(f"video nao encontrado: {a.video}")
    checar_ffmpeg()
    f = ficha(a.personagem)
    chave = chave_elevenlabs()
    voice_id = f["voz"]["elevenlabs_voice_id"]

    saida = a.saida or a.video.parent / f"{f['id']}_voz_{a.video.stem[:40]}"
    saida.mkdir(parents=True, exist_ok=True)

    original = saida / "original_audio.wav"
    if not original.exists():
        rodar(["ffmpeg", "-v", "error", "-y", "-i", str(a.video), "-vn", "-ac", "1", "-ar", "44100", str(original)])

    relatorio = {"video": str(a.video), "personagem": f["nome_completo"], "duracao_original": duracao(original),
                 "versoes": []}
    fala_original = transcrever(original)
    relatorio["fala_original"] = fala_original
    if a.fala:
        relatorio["fala_esperada"] = a.fala
        relatorio["original_vs_esperada"] = semelhanca(fala_original, a.fala)
        avisos = checar_palavras_criticas(fala_original, f) if any(
            p["palavra"].lower() in a.fala.lower() for p in f.get("palavras_criticas", [])) else []
        relatorio["avisos_pronuncia"] = avisos

    variantes = {a.so: VARIANTES[a.so]} if a.so else VARIANTES
    for nome, estab in variantes.items():
        mp3 = sem_sobrescrever(saida / f"voz_{f['id']}_{nome}.mp3")
        with open(original, "rb") as wav:
            r = requests.post(
                f"{API}/speech-to-speech/{voice_id}?output_format=mp3_44100_192",
                headers={"xi-api-key": chave}, timeout=300,
                data={"model_id": "eleven_multilingual_sts_v2",
                      "voice_settings": json.dumps({"stability": estab, "similarity_boost": 0.95,
                                                    "style": 0, "use_speaker_boost": True}),
                      "remove_background_noise": "false"},
                files={"audio": ("audio.wav", wav, "audio/wav")})
        if r.status_code != 200:
            sair(f"ElevenLabs respondeu {r.status_code}: {r.text[:300]}")
        mp3.write_bytes(r.content)

        mp4 = sem_sobrescrever(saida / f"{f['id']}_vozclone_{nome}_v1.mp4")
        rodar(["ffmpeg", "-v", "error", "-y", "-i", str(a.video), "-i", str(mp3), "-map", "0:v", "-map", "1:a",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(mp4)])
        fala = transcrever(mp3)
        relatorio["versoes"].append({
            "variante": nome, "video": str(mp4), "duracao": duracao(mp3),
            "fala": fala, "igual_ao_original": semelhanca(fala, fala_original)})

    (saida / "relatorio.json").write_text(json.dumps(relatorio, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(relatorio, ensure_ascii=False, indent=1))
    ruins = [v for v in relatorio["versoes"]
             if v["igual_ao_original"] < 0.9 or abs(v["duracao"] - relatorio["duracao_original"]) > 0.15]
    if ruins:
        print("\nATENCAO: alguma versao mudou a fala ou a duracao. Ouvir antes de entregar.")
    if relatorio.get("avisos_pronuncia") or relatorio.get("original_vs_esperada", 1) < 0.85:
        print("\nATENCAO: a fala do video original nao bate com o texto esperado. Caminho B: fala_clone.py + Sync.")


if __name__ == "__main__":
    main()
