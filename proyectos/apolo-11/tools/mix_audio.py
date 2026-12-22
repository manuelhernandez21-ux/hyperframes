#!/usr/bin/env python3
"""Mezcla final: narración + música + viento + agua + efectos (+ llamadas reales del animal si existen).

- La música se ecualiza (menos grave, hueco en la zona de la voz) y se agacha sola bajo la voz
  (sidechain). Efectos con mesura: un tic por etiqueta, golpe grave en las cifras, un barrido al robar.
- Llamadas del animal: solo grabaciones reales. Si hay archivos en video/assets/audio/llamadas/
  (p. ej. NPS Yellowstone, dominio público), el primero suena en el gancho y el segundo en el cierre.
- Volumen final para TikTok: -14 LUFS integrados, pico real -1.5 dB.
Uso: python3 tools/mix_audio.py   (escribe video/assets/audio/mezcla.wav)
"""
import glob
import json
import os
import re
import subprocess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")


def film_end(default):
    """Duración de la película: data-duration del #root de video/index.html (así todo sigue al montaje)."""
    try:
        html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        return float(re.search(r'data-composition-id="main"[^>]*?data-duration="([\d.]+)"', html, re.S).group(1))
    except (OSError, AttributeError):
        return default


END = film_end(100.0)
A = os.path.join(ROOT, "assets", "audio")
# efectos de la skill media-use de HyperFrames (licencia Pixabay); o define HF_SFX_DIR
SFX = os.environ.get("HF_SFX_DIR") or next(iter(sorted(
    glob.glob(os.path.expanduser("~/.claude/plugins/**/media-use/audio/assets/sfx"), recursive=True)
    + glob.glob(os.path.expanduser("~/.claude/skills/**/media-use/audio/assets/sfx"), recursive=True))), "")
WORDS = json.load(open(os.path.join(ROOT, "assets", "voice", "palabras.json"), encoding="utf-8"))


def word(w, n=1):
    hits = [d["t"] for d in WORDS if d["w"].strip("«»\",.:;…").lower() == w.lower()]
    return hits[n - 1]


# (efecto, segundo, volumen): cada efecto va atado a la palabra o animación que lo causa.
cues = [
    ("whoosh-cinematic", 0.0, 0.22),
    ("whoosh-cinematic", 5.9 - 0.15, 0.20),                  # corte al despegue
    ("impact-bass-1", word("1969") - 0.1, 0.20),
    ("click-soft", word("módulo") - 0.2, 0.30),              # etiqueta del Eagle
    ("impact-bass-2", word("4") - 0.1, 0.20),                # 4 KB
    ("whoosh-short", word("hilos") - 0.05, 0.20),            # el hilo empieza a tejerse
    ("click-soft", word("Neil") - 0.05, 0.30),
    ("click-soft", word("Buzz") - 0.05, 0.30),
    ("impact-bass-1", word("dos") - 0.1, 0.18),              # 2 h 30 min
    ("impact-bass-2", word("22") - 0.1, 0.20),               # 21.7 kg
    ("click-soft", word("like") - 0.1, 0.34),                # botones finales
    ("click-soft", word("sígueme") - 0.1, 0.34),
    ("click-soft", word("comparte") - 0.1, 0.34),
]
calls = sorted(glob.glob(os.path.join(A, "llamadas", "*.*")))
call_cues = list(zip(calls[:1], [0.0], [0.6]))  # grabación real de la misión, si el usuario la sube

inputs, filt, mixin = [], [], []


def add(path):
    inputs.extend(["-i", path])
    return len(inputs) // 2 - 1


vo = add(os.path.join(ROOT, "assets", "voice", "narracion.wav"))
mu = add(os.path.join(A, "musica.wav"))
filt.append(f"[{vo}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:{END},asplit=2[vo][sc]")
filt.append(f"[{mu}:a]highpass=f=38,bass=g=-5:f=110,equalizer=f=2600:t=o:w=1.4:g=-4,acompressor=threshold=0.08:ratio=3:attack=30:release=400:makeup=1.3,volume=-6dB[mu]")  # música 6 dB más baja (preferencia del usuario en el video anterior)
mixin += ["[mu]"]
for i, (name, at, vol) in enumerate(cues):
    k = add(os.path.join(SFX, name + ".mp3"))
    ms = max(0, int(round(at * 1000)))
    filt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:1.1,afade=t=out:st=0.5:d=0.6,volume={vol},adelay={ms}|{ms}[s{i}]")
    mixin.append(f"[s{i}]")
for i, (path, at, vol) in enumerate(call_cues):
    k = add(path)
    ms = int(round(at * 1000))
    filt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=300,volume={vol},adelay={ms}|{ms}[c{i}]")
    mixin.append(f"[c{i}]")
filt.append("".join(mixin) + f"amix=inputs={len(mixin)}:normalize=0:duration=longest,atrim=0:{END}[bed]")
# la cama baja ~8 dB mientras habla la narradora y vuelve en las pausas
filt.append("[bed][sc]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=900:knee=4[duck]")
filt.append(f"[duck][vo]amix=inputs=2:normalize=0,atrim=0:{END}[sum]")
pre = os.path.join(A, "mezcla_pre.wav")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
                "-map", "[sum]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le", pre], check=True)
# loudnorm en dos pasadas (modo lineal): sube o baja todo igual, sin bombeo
ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", pre, "-af", ln + ":print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
m = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln2 = (f"{ln}:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
       f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
out = os.path.join(A, "mezcla.wav")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", pre, "-af",
                f"{ln2},afade=t=out:st={END - 0.6}:d=0.6", "-ar", "48000", "-ac", "2", out], check=True)
os.remove(pre)
print("mezcla.wav", len(cues), "efectos,", len(call_cues), "llamadas reales del animal")
