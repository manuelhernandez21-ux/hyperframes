#!/usr/bin/env python3
"""Ajusta la voz de ElevenLabs (frases-rafael/*.mp3) a los huecos de la película.

Por frase: quita el silencio final, acorta las pausas internas largas a PAUSA s y, si hace falta,
acelera con atempo (sin cambiar el tono). Escribe frases/<id>.wav, mueve los "start" de
frases.json (cada frase empieza en su segundo de siempre o justo después de la anterior) y
guarda en cada frase "words": [[palabra, inicio, fin], ...] con los tiempos reales de la voz,
relativos al inicio de la frase. gen_subs.py usa esos tiempos para subtítulos y escenas.

Después: mix_vo.py → gen_subs.py → gen_scenes.py → mix_audio.py.
"""
import json
import os
import re
import subprocess

import numpy as np

V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video", "assets", "voice")
SRC = os.path.join(V, "frases-rafael")
SR = 44100
PAUSA = 0.2      # pausa interna máxima (s)
GAP = 0.15       # separación mínima entre frases (s)
CUTS = [0, 7.05, 12.0, 17.4, 23.8, 29.35, 37.3, 41.1, 45.3, 53.85, 62.1, 66.1, 72.2]

# segundo de inicio de cada frase en el guion (frases.json se reescribe; esto no)
ORIG = dict(m1=0.3, m2=7.25, m3=12.15, m4=17.6, m5=24.0, m6=29.5, m7=37.5, m8=41.25, m9=45.5, m10=54.05, m11=62.3, m12=66.3)

# inicio mínimo y tempo por frase (lo no listado: su inicio en ORIG y tempo 1)
PLAN = {}


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def silences(path, dur):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-38dB:d=0.1", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    en += [dur] * (len(st) - len(en))
    return list(zip(st, en))


def main():
    spec = json.load(open(os.path.join(V, "frases.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(SRC, "words.json"), encoding="utf-8"))
    prev_end = 0.0
    for i, p in enumerate(spec):
        k = p["file"].rsplit(".", 1)[0]
        mp3 = os.path.join(SRC, k + ".mp3")
        x = decode(mp3)
        dur = len(x) / SR
        sil = silences(mp3, dur)
        # final de la voz: inicio del último silencio si llega al final
        end = sil[-1][0] + 0.08 if sil and sil[-1][1] > dur - 0.25 else dur
        cut = [(a + PAUSA / 2, b - PAUSA / 2) for a, b in sil if a > 0.01 and b < end - 0.01 and b - a > PAUSA]
        keep, t = [], 0.0
        for a, b in cut:
            keep.append((t, a))
            t = b
        keep.append((t, end))
        y = np.concatenate([x[int(a * SR):int(b * SR)] for a, b in keep])

        def warp(s):  # tiempo original → tiempo tras quitar pausas
            removed = sum(min(b, max(a, s)) - a for a, b in cut)
            return s - removed

        cfg = PLAN.get(k, {})
        tempo = cfg.get("tempo", 1.0)
        start = max(cfg.get("start", ORIG[k]) or 0, prev_end + cfg.get("gap", GAP))
        start = round(start, 3)
        out = os.path.join(V, "frases", k + ".wav")
        af = f"atempo={tempo}," if tempo != 1.0 else ""
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", af + "afade=t=out:st=%.3f:d=0.05" % max(0, len(y) / SR / tempo - 0.05),
                        "-c:a", "pcm_s16le", out], input=y.tobytes(), check=True)
        d = len(y) / SR / tempo
        p["start"] = start
        p["end"] = round(start + d, 3)
        p["words"] = [[w, round(warp(a) / tempo, 3), round(warp(b) / tempo, 3)] for w, a, b in words[k]]
        nxt = min(c for c in CUTS if c > start + 0.01) + cfg.get("spill", 0)
        flag = "  <-- SE PASA" if p["end"] > nxt - 0.05 else ""
        print(f"{k:4} {start:6.2f} → {p['end']:6.2f}  ({d:4.2f}s, tempo {tempo})  corte {nxt:5.2f}{flag}")
        prev_end = p["end"]
    json.dump(spec, open(os.path.join(V, "frases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
