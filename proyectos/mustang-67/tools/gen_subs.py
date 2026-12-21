#!/usr/bin/env python3
"""Subtítulos provisionales (Fase 2) a partir de la narración de STORYBOARD.md.

Los tiempos son estimados: cada frase se reparte en la ventana de su frame según la longitud de
sus palabras. En la Fase 5 se sustituyen por los tiempos reales de la voz (transcripción).
"""
import os
import re
from html import escape

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")
sb = open(os.path.join(ROOT, "STORYBOARD.md"), encoding="utf-8").read()

frames = []
for m in re.finditer(r"^## Frame (\d+): .*?\(([\d.]+)-([\d.]+)s\)\n(.*?)(?=^## |\Z)", sb, re.S | re.M):
    vo = re.search(r'^- voiceover: "(.*)"\s*$', m.group(4), re.M)
    win = re.search(r"^- voiceover_window: ([\d.]+)-([\d.]+)\s*$", m.group(4), re.M)
    a, b = (win.group(1), win.group(2)) if win else (m.group(2), m.group(3))
    if vo:
        frames.append((float(a), float(b), vo.group(1)))

# Frases ya grabadas (assets/voice/frases.json): tiempos reales de la voz; el resto, estimado.
pad, rec_file, rec_words = {}, {}, {}
fj = os.path.join(ROOT, "assets", "voice", "frases.json")
if os.path.exists(fj):
    import json
    recj = json.load(open(fj, encoding="utf-8"))
    rec = [(p["start"], p["end"], p["text"]) for p in recj]
    rec_file = {(p["start"], p["end"], p["text"]): os.path.join(ROOT, "assets", "voice", "frases", p["file"]) for p in recj}
    # tiempos reales por palabra (fit_voice.py, desde las marcas de ElevenLabs), relativos a la frase
    rec_words = {(p["start"], p["end"], p["text"]): p["words"] for p in recj if p.get("words")}
    until = max(e for _, e, _ in rec)
    frames = rec + [f for f in frames if f[0] >= until - 0.01]
    pad = {f: (0.0, 0.0) for f in rec}


def syllables(tok):
    core = tok.strip("«»\",.:;…")
    if core.isupper() and len(core) > 1:  # siglas: DDT = de-de-te
        return len(core)
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", tok.lower())))


def pauses(path):
    """Silencios internos de una frase grabada (inicio, fin), en segundos desde su comienzo."""
    import subprocess
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-32dB:d=0.07", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


def spread(toks, t0, t1, out):
    weights = [syllables(t) for t in toks]
    total, t = sum(weights), t0
    for tok, w in zip(toks, weights):
        d = (t1 - t0) * w / total
        out.append((tok, t, t + d))
        t += d


words = []  # (texto, inicio, fin)
for fr in frames:
    start, end, text = fr
    toks = text.replace("…", " ").split()
    if fr in rec_words:
        for tok, (_, a, b) in zip(toks, rec_words[fr]):
            words.append((tok, start + a, start + b))
        words.append(None)
        continue
    # grabadas: cada coma o dos puntos se ancla a la pausa real de la voz más cercana a su
    # posición estimada (por sílabas); si no hay una a menos de 0.45 s, queda la estimación
    if fr in rec_file:
        brk = [i for i, t in enumerate(toks[:-1]) if t[-1] in ",:;"]
        if brk:
            wts = [syllables(t) + (0.8 if t[-1] in ",:;" else 0) for t in toks]
            tot = sum(wts)
            ps = pauses(rec_file[fr])
            times, prev = [start], start
            for i in brk:
                est = start + (end - start) * sum(wts[:i + 1]) / tot
                cand = [p for p in ps if start + p[0] > prev and abs(start + (p[0] + p[1]) / 2 - est) < 0.45]
                if cand:
                    p = min(cand, key=lambda p: abs(start + (p[0] + p[1]) / 2 - est))
                    times += [start + p[0], start + p[1]]
                else:
                    times += [est, est]
                prev = times[-1]
            times.append(end)
            edges = [0] + [i + 1 for i in brk] + [len(toks)]
            for j in range(len(edges) - 1):
                spread(toks[edges[j]:edges[j + 1]], times[2 * j], times[2 * j + 1], words)
            words.append(None)
            continue
    a0, a1 = pad.get(fr, (0.2, 0.25))
    t0, t1 = start + a0, end - a1
    # peso por sílabas, y una pausa breve tras coma o dos puntos
    weights = [syllables(t) + (0.8 if t[-1] in ",:" else 0) for t in toks]
    total = sum(weights)
    t = t0
    for tok, w in zip(toks, weights):
        d = (t1 - t0) * w / total
        words.append((tok, t, t + d))
        t += d
    words.append(None)  # fin de frase

groups, cur = [], []
for w in words:
    if w is None:
        if cur:
            groups.append(cur)
        cur = []
        continue
    cur.append(w)
    if len(cur) >= 4 or w[0][-1] in ",.:;":
        groups.append(cur)
        cur = []

html, js = [], []
for gi, g in enumerate(groups):
    gs, ge = g[0][1], g[-1][2] + 0.12
    gs = round(gs, 2)
    if gi + 1 < len(groups):  # termina un fotograma antes del siguiente grupo: nunca dos a la vez
        ge = min(ge, round(groups[gi + 1][0][1], 2) - 0.04)
    ge = round(ge, 2)
    spans = []
    for wi, (tok, ws, we) in enumerate(g):
        wid = f"sw{gi}-{wi}"
        spans.append(f'<span id="{wid}" class="w">{escape(tok)}</span>')
        js.append(f'tl.set("#{wid}",{{color:"#F2B705"}},{ws - gs + gs:.2f});'
                  f'tl.set("#{wid}",{{color:"#FFFFFF"}},{we:.2f});')
    html.append(
        f'<div id="sg{gi}" class="clip grp" data-layout-allow-safe-zone data-start="{gs:.2f}" data-duration="{ge - gs:.2f}" '
        f'data-track-index="0"><span class="scrim">' + " ".join(spans) + "</span></div>"
    )

TOTAL = float(re.search(r'id="root"[^>]*?data-duration="([\d.]+)"', open(os.path.join(ROOT, "index.html")).read(), re.S).group(1))
out = f"""<template>
  <style>
    #root{{position:absolute;inset:0;pointer-events:none}}
    .grp{{position:absolute;left:140px;width:800px;bottom:480px;text-align:center;
      font-family:"Inter",sans-serif;font-weight:900;font-size:58px;line-height:1.12;color:#fff;
      text-shadow:0 0 3px rgba(0,0,0,.9),0 3px 12px rgba(0,0,0,.75);overflow:visible}}
    .scrim{{background:rgba(10,8,5,.42);padding:4px 14px;border-radius:6px;
      -webkit-box-decoration-break:clone;box-decoration-break:clone}}
  </style>
  <div id="root" data-composition-id="subs" data-width="1080" data-height="1920">
    {"".join(html)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    {"".join(js)}
    tl.set({{}}, {{}}, {TOTAL});
    window.__timelines["subs"] = tl;
  </script>
</template>
"""
open(os.path.join(ROOT, "compositions", "subtitulos.html"), "w", encoding="utf-8").write(out)
print("ok", len(groups), "grupos,", len(words) - words.count(None), "palabras")

# tiempos por palabra, para sincronizar las escenas con la voz (gen_scenes.py los lee)
import json as _json
_json.dump([{"w": w[0], "t": round(w[1], 3), "e": round(w[2], 3)} for w in words if w],
           open(os.path.join(ROOT, "assets", "voice", "palabras.json"), "w", encoding="utf-8"),
           ensure_ascii=False, indent=0)
