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
CUTS = [0, 6, 17, 29, 37.5, 50.5, 66, 82, 93, 100]

# segundo de inicio de cada frase en el guion (frases.json se reescribe; esto no)
ORIG = dict(q1=0.3, q2=3.4, q3=6.2, q4=9.1, q5=11.55, q6=12.9, r1=17.2, r2=23.6, r3=29.3, r4=37.8, r5=41.7,
            r6=44.8, r7=50.8, r8=57.2, r9=60.8, r10=66.4, r11=76.6, r12=82.6, c1=93.45)

# inicio mínimo y tempo por frase (lo no listado: su inicio en ORIG y tempo 1)
PLAN = {
    "q3": dict(start=6.05, tempo=1.09, gap=0.12),
    "q4": dict(start=0, tempo=1.09, gap=0.12),
    "q5": dict(start=0, tempo=1.09, gap=0.12),
    "q6": dict(start=0, tempo=1.09, gap=0.12, spill=0.4),  # puede cruzar el corte de E3 0.4 s
    "r1": dict(tempo=1.06),               # para que "Pico"/"garras" caigan en sus planos (f06, f07)
    "r3": dict(start=29.15, tempo=1.03),
    "r4": dict(start=37.55, tempo=1.05),  # "Carroña" tiene que verse antes del corte a f13
    "r5": dict(tempo=1.05),
}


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
