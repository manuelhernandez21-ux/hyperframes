#!/usr/bin/env python3
"""Prepara los clips de video para las tomas: recorte vertical 1080x1920, tramo, velocidad, sin sonido.

Lee video/assets/video/clips.json, una lista de:
  {"in": "v01-vuelo.mp4",   # archivo original en <proyecto>/clips-originales/
   "name": "v01-vuelo",     # salida: video/assets/video/<name>.mp4 (la toma lo usa con ph("<name>", video=True))
   "start": 1.5,            # segundo del original donde empieza el tramo
   "dur": 3.4,              # duración de la toma en la película (s)
   "x": 0.5,                # centro horizontal del recorte (0 = izquierda, 1 = derecha), para clips horizontales
   "speed": 1.0,            # 0.5 = cámara lenta al doble (necesita 2x dur de material)
   "zoom": 1.0,             # >1 recorta más cerrado
   # opcionales: el clip ocupa una franja y el resto es un color liso con borde difuminado
   "top": 680,              # px donde empieza la franja (deja aire arriba para títulos)
   "h": 1240,               # alto de la franja en px (por defecto lo que queda hasta abajo)
   "fitw": 1.0,             # el clip cubre al menos este múltiplo del ancho (para mostrar más del original)
   "pad": "auto",           # color de relleno: "auto" lo toma del borde superior del clip, o "#rrggbb"
   "feather": 110,          # px de degradado en los bordes de la franja
   "grade": "curves=...",   # filtro ffmpeg de color, opcional (p. ej. bajar un fondo blanco a cielo nublado)
   "hold": 0.7}             # s que se congela el último cuadro (cuando el clip es corto y la toma acaba en fundido)
Uso: python3 tools/prep_clips.py   (desde <proyecto>)
"""
import json
import os
import subprocess
import tempfile

from PIL import Image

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


def edge_color(src, t, vf):
    """Color medio de la fila superior del recorte (para que el relleno continúe el fondo)."""
    with tempfile.TemporaryDirectory() as d:
        png = os.path.join(d, "f.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", vf, png],
                       check=True)
        with Image.open(png) as im:
            im = im.convert("RGB")
            r, g, b = im.crop((0, 0, im.width, 6)).resize((1, 1)).getpixel((0, 0))
    return "#%02x%02x%02x" % (r, g, b)


specs = json.load(open(os.path.join(OUT, "clips.json"), encoding="utf-8"))
for c in specs:
    src = os.path.join(SRC, c["in"])
    iw, ih, idur = probe(src)
    speed, dur, zoom = c.get("speed", 1.0), c["dur"], c.get("zoom", 1.0)
    hold = c.get("hold", 0)
    need = (dur - hold) * speed + 0.2  # material del original que se consume (+ margen)
    if c.get("start", 0) + need > idur:
        raise SystemExit(f'{c["in"]}: el tramo pide {need:.1f}s desde {c.get("start", 0)}s pero el clip dura {idur:.1f}s')
    top = c.get("top")
    ch = c.get("h", H - (top or 0))
    if top is None:
        top = (H - ch) // 2
    # escala para cubrir la franja de 1080 x ch (con zoom) y recorta en x / y
    s = max(W * c.get("fitw", 1.0) / iw, ch / ih) * zoom
    sw, sh = int(round(iw * s / 2) * 2), int(round(ih * s / 2) * 2)
    vis = min(ch, H - top)  # alto visible de la franja
    cx = min(max(0, c.get("x", 0.5) * sw - W / 2), sw - W)
    cy = min(max(0, c.get("y", 0.5) * sh - vis / 2), sh - vis)
    base = f"scale={sw}:{sh}:flags=lanczos,crop={W}:{vis}:{cx:.0f}:{cy:.0f}"
    vf = f"setpts=PTS/{speed},fps={FPS},{base}"
    if (top, vis) != (0, H):
        pad = c.get("pad", "auto")
        if pad == "auto":
            pad = edge_color(src, c.get("start", 0), base)
        f = c.get("feather", 110)
        hexc = pad.lstrip("#")
        rgb = tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4))
        vf += f",pad={W}:{H}:0:{top}:color={pad}"
        grad = []
        if top > 0:  # degradado del color de relleno hacia el clip, en el borde superior
            grad.append((top, f"255*(1-Y/{f})"))
        if top + vis < H:  # y en el inferior
            grad.append((top + vis - f, f"255*(Y/{f})"))
        for i, (gy, alpha) in enumerate(grad):
            vf += (f"[v{i}];color=c={pad}:s={W}x{f},format=rgba,"
                   f"geq=r={rgb[0]}:g={rgb[1]}:b={rgb[2]}:a='{alpha}'[g{i}];[v{i}][g{i}]overlay=0:{gy}")
    if c.get("grade"):
        vf += "," + c["grade"]
    if hold:
        vf += f",tpad=stop_mode=clone:stop_duration={hold}"
    vf += ",unsharp=5:5:0.4,format=yuv420p"
    dst = os.path.join(OUT, c["name"] + ".mp4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(c.get("start", 0)), "-i", src,
                    "-t", f"{need / speed + hold:.3f}", "-filter_complex", vf, "-an", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "16", "-g", "15", "-movflags", "+faststart", dst], check=True)
    print(f'{c["name"]}.mp4  {iw}x{ih} -> {W}x{H}  (x{s:.2f}{", lento" if speed < 1 else ""})'
          + ("  ¡OJO: escalado >2x, se verá suave!" if s > 2 else ""))
