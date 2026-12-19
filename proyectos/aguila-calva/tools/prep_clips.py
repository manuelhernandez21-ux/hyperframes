#!/usr/bin/env python3
"""Prepara los clips de video para las tomas: recorte vertical 1080x1920, tramo, velocidad, sin sonido.

Lee video/assets/video/clips.json, una lista de:
  {"in": "v01-vuelo.mp4",   # archivo original en <proyecto>/clips-originales/
   "name": "v01-vuelo",     # salida: video/assets/video/<name>.mp4 (la toma lo usa con ph("<name>", video=True))
   "start": 1.5,            # segundo del original donde empieza el tramo
   "dur": 3.4,              # duración de la toma en la película (s)
   "x": 0.5,                # centro horizontal del recorte (0 = izquierda, 1 = derecha), para clips horizontales
   "speed": 1.0,            # 0.5 = cámara lenta al doble (necesita 2x dur de material)
   "zoom": 1.0}             # >1 recorta más cerrado
Uso: python3 tools/prep_clips.py   (desde <proyecto>)
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "clips-originales")
OUT = os.path.join(HERE, "..", "video", "assets", "video")
W, H, FPS = 1080, 1920, 30


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    return d["streams"][0]["width"], d["streams"][0]["height"], float(d["format"]["duration"])


specs = json.load(open(os.path.join(OUT, "clips.json"), encoding="utf-8"))
for c in specs:
    src = os.path.join(SRC, c["in"])
    iw, ih, idur = probe(src)
    speed, dur, zoom = c.get("speed", 1.0), c["dur"], c.get("zoom", 1.0)
    need = dur * speed + 0.2  # material del original que se consume (+ margen)
    if c.get("start", 0) + need > idur:
        raise SystemExit(f'{c["in"]}: el tramo pide {need:.1f}s desde {c.get("start", 0)}s pero el clip dura {idur:.1f}s')
    # escala para cubrir 1080x1920 (con zoom) y recorta en x
    s = max(W / iw, H / ih) * zoom
    sw, sh = int(round(iw * s / 2) * 2), int(round(ih * s / 2) * 2)
    cx = min(max(0, c.get("x", 0.5) * sw - W / 2), sw - W)
    cy = min(max(0, c.get("y", 0.5) * sh - H / 2), sh - H)
    vf = (f"setpts=PTS/{speed},fps={FPS},scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:{cx:.0f}:{cy:.0f},"
          f"unsharp=5:5:0.4,format=yuv420p")
    dst = os.path.join(OUT, c["name"] + ".mp4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(c.get("start", 0)), "-i", src,
                    "-t", f"{need / speed:.3f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                    "-g", "15", "-movflags", "+faststart", dst], check=True)
    print(f'{c["name"]}.mp4  {iw}x{ih} -> {W}x{H}  (x{s:.2f}{", lento" if speed < 1 else ""})'
          + ("  ¡OJO: escalado >2x, se verá suave!" if s > 2 else ""))
