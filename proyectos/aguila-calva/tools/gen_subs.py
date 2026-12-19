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

words = []  # (texto, inicio, fin)
for start, end, text in frames:
    toks = text.replace("…", " ").split()
    t0, t1 = start + 0.2, end - 0.25
    weights = [len(t.strip("«»\",.:;")) + 2 for t in toks]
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
    if gi + 1 < len(groups):
        ge = min(ge, groups[gi + 1][0][1])
    spans = []
    for wi, (tok, ws, we) in enumerate(g):
        wid = f"sw{gi}-{wi}"
        spans.append(f'<span id="{wid}" class="w">{escape(tok)}</span>')
        js.append(f'tl.set("#{wid}",{{color:"#F2B705"}},{ws - gs + gs:.2f});'
                  f'tl.set("#{wid}",{{color:"#FFFFFF"}},{we:.2f});')
    html.append(
        f'<div id="sg{gi}" class="clip grp" data-start="{gs:.2f}" data-duration="{ge - gs:.2f}" '
        f'data-track-index="0"><span class="scrim">' + " ".join(spans) + "</span></div>"
    )

out = f"""<template>
  <style>
    #root{{position:absolute;inset:0;pointer-events:none}}
    .grp{{position:absolute;left:120px;width:660px;bottom:672px;text-align:center;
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
    tl.set({{}}, {{}}, 93);
    window.__timelines["subs"] = tl;
  </script>
</template>
"""
open(os.path.join(ROOT, "compositions", "subtitulos.html"), "w", encoding="utf-8").write(out)
print("ok", len(groups), "grupos,", len(words) - words.count(None), "palabras")
