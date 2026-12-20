#!/usr/bin/env python3
"""Mezcla final: narración + música + viento + agua + efectos (+ llamadas reales del águila si existen).

- La música se ecualiza (menos grave, hueco en la zona de la voz) y se agacha sola bajo la voz
  (sidechain). Efectos con mesura: un tic por etiqueta, golpe grave en las cifras, un barrido al robar.
- Llamadas del águila: solo grabaciones reales. Si hay archivos en video/assets/audio/aguila/
  (p. ej. NPS Yellowstone, dominio público), el primero suena en el gancho y el segundo en el cierre.
- Volumen final para TikTok: -14 LUFS integrados, pico real -1.5 dB.
Uso: python3 tools/mix_audio.py   (escribe video/assets/audio/mezcla.wav)
"""
import glob
import json
import os
import subprocess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")
A = os.path.join(ROOT, "assets", "audio")
SFX = ("/root/.claude/plugins/synced/08460ef2-e1a3-42fe-b83c-b5c03e41c7b4_42dfec1e-468b-4eda-9278-8213d683d29b/"
       "hyperframes/skills/hyperframes/media-use/audio/assets/sfx")
END = 100.0
MUSIC_DB = -6.0  # volumen de la música de fondo (dB); más negativo = más baja
WORDS = json.load(open(os.path.join(ROOT, "assets", "voice", "palabras.json"), encoding="utf-8"))


def word(w, n=1):
    hits = [d["t"] for d in WORDS if d["w"].strip("«»\",.:;…").lower() == w.lower()]
    return hits[n - 1]


# (archivo, segundo, volumen) — los segundos siguen a las animaciones (gen_scenes.py)
cues = [
    ("whoosh-cinematic", 0.0, 0.22),
    # etiquetas anatómicas y rótulos: un tic suave cuando se dibuja cada línea
    ("click-soft", word("no") - 0.05, 0.32), ("click-soft", word("no") + 0.25, 0.32), ("click-soft", word("no") + 0.55, 0.32),
    ("whoosh-short", word("palabra") - 0.05, 0.30),           # tachado de BALD
    ("click-soft", word("alas") + 0.1, 0.28),                  # la regla se tiende
    ("click-soft", word("machos") - 0.15, 0.28), ("click-soft", word("machos") + 0.2, 0.28), ("click-soft", word("rozan") + 0.05, 0.32),
    ("click-soft", word("ganchudo") - 0.2, 0.30), ("click-soft", word("garras") - 0.05, 0.30),
    ("click-soft", word("hasta"), 0.28),                       # NORTE DE MÉXICO
    ("whoosh-short", word("roba") - 0.1, 0.32),
    ("click-soft", word("pescadora") - 0.15, 0.28),
    ("click-soft", word("tres") - 0.1, 0.26), ("click-soft", word("seis") - 0.1, 0.26),
    ("impact-bass-1", word("cuatrocientas") - 0.05, 0.50),    # 417
    ("impact-bass-2", word("hoy") - 0.1 + 1.4, 0.38),          # el contador llega a 71,400
]
calls = sorted(glob.glob(os.path.join(A, "aguila", "*.*")))
call_cues = list(zip(calls[:2], [0.9, word("volar") + 0.9], [0.55, 0.45]))

inputs, filt, mixin = [], [], []


def add(path):
    inputs.extend(["-i", path])
    return len(inputs) // 2 - 1


vo = add(os.path.join(ROOT, "assets", "voice", "narracion.wav"))
mu = add(os.path.join(A, "musica.wav"))
wi = add(os.path.join(A, "viento.wav"))
wa = add(os.path.join(A, "agua.wav"))
filt.append(f"[{vo}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:{END},asplit=2[vo][sc]")
filt.append(f"[{mu}:a]highpass=f=38,bass=g=-5:f=110,equalizer=f=2600:t=o:w=1.4:g=-4,acompressor=threshold=0.08:ratio=3:attack=30:release=400:makeup=1.3,volume={MUSIC_DB}dB[mu]")
filt.append(f"[{wi}:a]highpass=f=120,volume=0.16[wi]")
filt.append(f"[{wa}:a]volume=0.20[wa]")
mixin += ["[mu]", "[wi]", "[wa]"]
for i, (name, at, vol) in enumerate(cues):
    k = add(os.path.join(SFX, name + ".mp3"))
    ms = max(0, int(round(at * 1000)))
    filt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{i}]")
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
print("mezcla.wav", len(cues), "efectos,", len(call_cues), "llamadas reales del águila")
