#!/usr/bin/env python3
"""Coloca cada frase de video/assets/voice/frases.json en su segundo y escribe narracion.wav.

También añade a frases.json la duración ("end") de cada frase, que usan los subtítulos.
"""
import json
import os
import subprocess

V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video", "assets", "voice")
spec = json.load(open(os.path.join(V, "frases.json"), encoding="utf-8"))
args, filt = [], []
for i, p in enumerate(spec):
    f = os.path.join(V, "frases", p["file"])
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                             capture_output=True, text=True).stdout)
    p["end"] = round(p["start"] + d, 3)
    args += ["-i", f]
    ms = int(round(p["start"] * 1000))
    filt.append(f"[{i}:a]adelay={ms}|{ms},aformat=channel_layouts=mono[a{i}]")
total = max(p["end"] for p in spec) + 0.6
filt.append("".join(f"[a{i}]" for i in range(len(spec))) + f"amix=inputs={len(spec)}:normalize=0,apad,atrim=0:{total:.2f},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, "-filter_complex", ";".join(filt),
                "-map", "[out]", "-ar", "48000", "-ac", "2", os.path.join(V, "narracion.wav")], check=True)
json.dump(spec, open(os.path.join(V, "frases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"narracion.wav {total:.2f}s, {len(spec)} frases")
