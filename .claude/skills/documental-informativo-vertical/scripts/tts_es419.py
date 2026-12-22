#!/usr/bin/env python3
"""Narración con Kokoro (voz ef_dora) en español latinoamericano (fonemas es-419, con seseo).

`hyperframes tts` solo ofrece `es` (castellano, con /θ/). Este script llama a kokoro-onnx
directamente con lang="es-419". Después cada frase se baja de tono y se recorta con ffmpeg.
Uso: python tools/tts_es419.py frases.txt carpeta_salida [voz] [tono] [tempo] [prefijo]
     (una frase por línea; escribe p1.wav... crudas y <prefijo>1.wav... ya procesadas; prefijo por defecto "q")
     Por defecto: ef_dora, tono 0.89, tempo 0.95 ("Dora grave").
"""
import os
import subprocess
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

CACHE = os.path.expanduser("~/.cache/hyperframes/tts")
src, out = sys.argv[1], sys.argv[2]
VOICE = sys.argv[3] if len(sys.argv) > 3 else "ef_dora"
# "grave": unos 2 semitonos abajo, ritmo un poco más pausado
PITCH = float(sys.argv[4]) if len(sys.argv) > 4 else 0.89
TEMPO = float(sys.argv[5]) if len(sys.argv) > 5 else 0.95
PREFIX = sys.argv[6] if len(sys.argv) > 6 else "q"
os.makedirs(out, exist_ok=True)
k = Kokoro(os.path.join(CACHE, "models", "kokoro-v1.0.onnx"), os.path.join(CACHE, "voices", "voices-v1.0.bin"))
lines = [l.strip() for l in open(src, encoding="utf-8") if l.strip()]
for i, text in enumerate(lines, 1):
    samples, sr = k.create(text, voice=VOICE, speed=1.0, lang="es-419")
    raw, done = os.path.join(out, f"p{i}.wav"), os.path.join(out, f"{PREFIX}{i}.wav")
    sf.write(raw, samples, sr)
    trim = "silenceremove=start_periods=1:start_threshold=-45dB"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af",
                    f"rubberband=pitch={PITCH}:tempo={TEMPO}:formant=preserved,{trim},areverse,{trim},areverse",
                    "-ar", "44100", done], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", done],
                             capture_output=True, text=True).stdout)
    print(f"{i}\t{d:.3f}\t{text}")
