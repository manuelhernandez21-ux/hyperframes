#!/usr/bin/env python3
"""Genera las escenas (compositions/*.html) del documental a partir de la lista de tomas.

Fase 2: cada toma posada en su estado final (storyboard).
Fase 3+: las tomas con "anim" llevan cámara y revelados sincronizados con la voz (palabras.json).
Uso: python3 tools/gen_scenes.py  (desde proyectos/aguila-calva)
"""
import json
import os
from html import escape

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")
PHOTOS = os.path.join(ROOT, "assets", "photos")
W, H = 1080, 1920
ACCENT = "#F2B705"


def img_size(name):
    with Image.open(os.path.join(PHOTOS, name + ".jpg")) as im:
        return im.size


def make_sepia(name):
    """Versión 'histórica' de una foto (sepia al 70 %), escrita junto al original."""
    src = os.path.join(PHOTOS, name + ".jpg")
    dst = os.path.join(PHOTOS, name + "-sepia.jpg")
    with Image.open(src) as im:
        g = im.convert("L")
        sep = Image.merge("RGB", [g.point(lambda v: min(255, int(v * 1.07 + 12))),
                                  g.point(lambda v: int(v * 0.93 + 6)),
                                  g.point(lambda v: int(v * 0.74))])
        Image.blend(im.convert("RGB"), sep, 0.7).save(dst, quality=92)


# ---------------------------------------------------------------- photo geometry
def geom(photo):
    """Devuelve (left, top, width, height) en px del <img> según su modo."""
    iw, ih = img_size(photo["src"])
    mode = photo.get("mode", "cover")
    if mode == "cover":
        s = max(W / iw, H / ih) * photo.get("zoom", 1.0)
        dw, dh = iw * s, ih * s
        px, py = photo.get("pos", (0.5, 0.5))
        # el punto (px, py) de la imagen queda en el centro del encuadre, sin salirse
        left = min(0, max(W - dw, W / 2 - px * dw))
        top = min(0, max(H - dh, H / 2 - py * dh))
        return left, top, dw, dh
    if mode == "fitw":
        dw = W * photo.get("zoom", 1.0)
        dh = ih * dw / iw
        left = (W - dw) / 2 + photo.get("dx", 0)
        top = photo.get("top", (H - dh) / 2)
        return left, top, dw, dh
    raise ValueError(mode)


def pt(photo, u, v):
    left, top, dw, dh = geom(photo)
    return left + u * dw, top + v * dh


def edge_colors(name):
    """Color medio de la fila superior e inferior de la foto (para extender el cielo)."""
    with Image.open(os.path.join(PHOTOS, name + ".jpg")) as im:
        im = im.convert("RGB")
        w, h = im.size
        band = max(2, h // 60)
        top = im.crop((0, 0, w, band)).resize((1, 1)).getpixel((0, 0))
        bot = im.crop((0, h - band, w, h)).resize((1, 1)).getpixel((0, 0))
    return "#%02x%02x%02x" % top, "#%02x%02x%02x" % bot


def photo_html(sid, photo):
    left, top, dw, dh = geom(photo)
    ox, oy = pt(photo, *photo["focus"]) if "focus" in photo else (W / 2, H / 2)
    src = photo["src"] + ("-sepia" if photo.get("sepia") else "")
    if photo.get("sepia"):
        make_sepia(photo["src"])
    bg = photo.get("bg", "#14110d")
    style = f"left:{left:.0f}px;top:{top:.0f}px;width:{dw:.0f}px;height:{dh:.0f}px"
    if photo.get("mode") == "fitw":
        # el cielo de la foto continúa arriba y abajo: fondo del color de sus bordes y bordes difuminados
        ct, cb = edge_colors(src)
        if photo.get("edge") == "top":
            cb = ct
        t0, t1 = max(0, top) / H * 100, min(H, top + dh) / H * 100
        bg = f"linear-gradient({ct} 0%,{ct} {t0:.1f}%,{cb} {t1:.1f}%,{cb} 100%)"
        f = photo.get("feather", 12)
        mask = f"linear-gradient(transparent 0%,#000 {f}%,#000 {100 - f}%,transparent 100%)"
        style += f";-webkit-mask-image:{mask};mask-image:{mask}"
    return (
        f'<div class="ground" style="background:{bg}"></div>'
        f'<div id="{sid}-cam" class="cam" style="transform-origin:{ox:.0f}px {oy:.0f}px">'
        f'<div id="{sid}-push" class="cam" style="transform-origin:{ox:.0f}px {oy:.0f}px">'
        f'<img id="{sid}-img" class="photo" src="assets/photos/{src}.jpg" alt="" style="{style}" />'
        f"</div></div>"
    )


# ---------------------------------------------------------------- overlays
LEN = {}


def label(sid, n, anchor, at, text, align="left"):
    """Punto amarillo en el ancla, línea guía y rótulo."""
    (ax, ay), (tx, ty) = anchor, at
    L = ((tx - ax) ** 2 + (ty - ay) ** 2) ** 0.5 + 2
    LEN[f"{sid}-{n}"] = round(L)
    svg = (
        f'<svg id="{sid}-ln{n}" class="leader" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
        f'<line x1="{ax:.0f}" y1="{ay:.0f}" x2="{tx:.0f}" y2="{ty:.0f}" '
        f'style="stroke-dasharray:{L:.0f}" />'
        f'<circle cx="{ax:.0f}" cy="{ay:.0f}" r="9" /></svg>'
    )
    if align == "left":
        pos = f"left:{tx + 14:.0f}px;top:{ty - 28:.0f}px"
    else:
        pos = f"right:{W - tx + 14:.0f}px;top:{ty - 28:.0f}px;text-align:right"
    return svg + f'<div id="{sid}-lb{n}" class="lbl" style="{pos}">{text}</div>'


def block(sid, n, html, left=120, top=300, width=768, cls="title", extra=""):
    return (
        f'<div id="{sid}-t{n}" class="{cls}" style="left:{left}px;top:{top}px;width:{width}px;{extra}">'
        f"{html}</div>"
    )


# ---------------------------------------------------------------- animation helpers (JS for the scene timeline)
VOICE = os.path.join(ROOT, "assets", "voice", "palabras.json")
WORDS = json.load(open(VOICE, encoding="utf-8")) if os.path.exists(VOICE) else []


def word(w, host, n=1):
    """Segundo (relativo a la escena que empieza en `host`) en que se dice la n-ésima `w`."""
    hits = [d["t"] for d in WORDS if d["w"].strip("«»\",.:;…").lower() == w.lower()]
    return round(hits[n - 1] - host, 3)


PUSH = 0.035  # empujón de cámara en cada corte (capa #id-push, encima del Ken Burns)


def cam(sid, t0, dur, s0, s1, entry=True, exit=True):
    """Cámara con intención: Ken Burns lineal (#id-cam) y, en cada corte, un empujón (#id-push)
    que acelera hacia el corte al salir y entra todavía en movimiento: la cámara nunca se detiene."""
    k = 1 + PUSH if entry else 1.0  # el empujón de entrada parte de 1-PUSH: compensar para no ver bordes
    js = f'tl.fromTo("#{sid}-cam",{{scale:{s0 * k:.4f}}},{{scale:{s1 * k:.4f},duration:{dur},ease:"none"}},{t0});'
    if entry:
        js += (f'tl.fromTo("#{sid}-push",{{scale:{1 - PUSH:.4f}}},{{scale:1,duration:0.4,ease:"power3.out",'
               f'immediateRender:false}},{t0});')
    if exit:
        js += (f'tl.fromTo("#{sid}-push",{{scale:1}},{{scale:{1 + PUSH:.4f},duration:0.3,ease:"power2.in",'
               f'immediateRender:false}},{t0 + dur - 0.3:.3f});')
    return js


def rise(sel, t, dist=36, dur=0.4):
    return f'tl.from("{sel}",{{y:{dist},autoAlpha:0,duration:{dur},ease:"power3.out"}},{t:.3f});'


def wipe(sel, t, dur=0.6):
    return (f'tl.fromTo("{sel}",{{clipPath:"inset(-20% 100% -20% -6%)"}},'
            f'{{clipPath:"inset(-20% -6% -20% -6%)",duration:{dur},ease:"power2.out"}},{t:.3f});')


def draw_label(sid, n, t):
    """Punto que aparece, línea que se dibuja hacia el rótulo, rótulo que llega."""
    return (f'tl.from("#{sid}-ln{n} circle",{{scale:0,transformOrigin:"50% 50%",duration:0.3,ease:"back.out(1.6)"}},{t:.3f});'
            f'tl.fromTo("#{sid}-ln{n} line",{{strokeDashoffset:{LEN[f"{sid}-{n}"]}}},{{strokeDashoffset:0,duration:0.4,ease:"power2.out"}},{t + 0.08:.3f});'
            + rise(f"#{sid}-lb{n}", t + 0.3, dist=20, dur=0.35))


# ---------------------------------------------------------------- CSS shared by every scene
CSS = """
#root{position:absolute;inset:0;overflow:hidden;font-family:"Inter",sans-serif;color:#fff}
.shot{position:absolute;inset:0;overflow:hidden}
.ground{position:absolute;inset:0}
.cam{position:absolute;inset:0}
.photo{position:absolute;display:block;max-width:none}
.vig{position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(ellipse 85% 70% at 50% 45%,rgba(0,0,0,0) 60%,rgba(0,0,0,.30) 100%)}
.shade-top{position:absolute;left:0;right:0;top:0;height:760px;
  background:linear-gradient(rgba(0,0,0,.50),rgba(0,0,0,0))}
.shade-bot{position:absolute;left:0;right:0;bottom:0;height:900px;
  background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.55))}
.title,.kick,.big,.lbl,.stamp,.note{position:absolute;text-shadow:0 2px 14px rgba(0,0,0,.55)}
.title{font-family:"Oswald",sans-serif;font-weight:700;font-size:88px;line-height:1.02;
  text-transform:uppercase;letter-spacing:.02em}
.title.xl{font-size:132px;line-height:.98}
.kick{font-family:"Inter",sans-serif;font-weight:700;font-size:40px;line-height:1.25}
.big{font-family:"Oswald",sans-serif;font-weight:700;font-size:220px;line-height:.9;color:#F2B705}
.note{font-family:"Inter",sans-serif;font-weight:700;font-size:30px;line-height:1.3;opacity:.92}
.acc{color:#F2B705}
.strike{position:relative;display:inline-block}
.strike .bar{position:absolute;left:-6px;right:-6px;top:52%;height:10px;background:#F2B705;
  transform:rotate(-4deg);transform-origin:0 50%}
.dim{position:absolute;inset:0;background:#000;opacity:0}
.lbl{font-family:"Inter",sans-serif;font-weight:700;font-size:40px;line-height:1.1;white-space:nowrap}
.leader{position:absolute;left:0;top:0;overflow:visible}
.leader line{stroke:#F2B705;stroke-width:3}
.leader circle{fill:#F2B705;stroke:#fff;stroke-width:3}
.diag{position:absolute;left:0;top:0;overflow:visible}
.paper{position:absolute;inset:0;background:#EDE6D6}
.paper::after{content:"";position:absolute;inset:0;opacity:.35;
  background-image:radial-gradient(rgba(60,45,20,.18) 1px,transparent 1.2px);background-size:5px 5px}
.ink{color:#1F1A14;text-shadow:none}
"""


def scene_file(cid, dur, shots, extra_css=""):
    body, js = [], []
    for sh in shots:
        sid = sh["id"]
        inner = []
        if "photo" in sh:
            inner.append(photo_html(sid, sh["photo"]))
        if sh.get("paper"):
            inner.append('<div class="paper"></div>')
        if sh.get("raw_under"):
            inner.append(sh["raw_under"])
        if sh.get("vig", "photo" in sh):
            inner.append('<div class="vig"></div>')
        if sh.get("shade_top"):
            inner.append('<div class="shade-top"></div>')
        if sh.get("shade_bot", "photo" in sh):
            inner.append('<div class="shade-bot"></div>')
        inner.extend(sh.get("over", []))
        js.extend(sh.get("anim", []))
        body.append(
            f'<div id="{sid}" class="clip shot" data-start="{sh["start"]}" data-duration="{sh["dur"]}" '
            f'data-track-index="0">' + "".join(inner) + "</div>"
        )
    return f"""<template>
  <style>{CSS}{extra_css}</style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    {"".join(body)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    {"".join(js)}
    tl.set({{}}, {{}}, {dur});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


# ================================================================ THE SHOTS
P = {}  # foto por toma (para calcular anclas)


def ph(key, **kw):
    P[key] = dict(src=key, **kw)
    return P[key]


scenes = {}

# ---------------- E1 Gancho (0-6)
s01 = ph("s01-vuelo", pos=(0.56, 0.5), focus=(0.62, 0.42))
s02 = ph("s02-cabeza", pos=(0.56, 0.52), focus=(0.36, 0.42))
scenes["e1-gancho"] = (6, [
    dict(id="f01", start=0, dur=3.2, photo=s01, shade_top=True, over=[
        block("f01", 1, 'El águila<br/><span class="acc">calva</span>', top=320, cls="title xl"),
        block("f01", 2, "Ave nacional de EE.&nbsp;UU.", top=600, cls="kick"),
    ], anim=[
        # el título está en pantalla desde el fotograma 0 (gancho); el dato llega con "nacional"
        cam("f01", 0, 3.2, 1.0, 1.07, entry=False),
        rise("#f01-t2", word("nacional", 0) - 0.1),
    ]),
    dict(id="f02", start=3.2, dur=2.8, photo=s02, over=['<div id="f02-dim" class="dim"></div>'], anim=[
        # empuje hacia el ojo; con "desaparecer" la imagen se apaga
        cam("f02", 3.2, 2.8, 1.0, 1.16),
        f'tl.to("#f02-dim",{{opacity:0.62,duration:{6.0 - word("desaparecer", 0):.2f},ease:"power1.in"}},{word("desaparecer", 0):.3f});',
    ]),
])

# ---------------- E2 Identidad (6-17)
s03 = ph("s03-retrato", mode="fitw", zoom=1.4, top=420, dx=-76, feather=6, focus=(0.55, 0.35))
s04 = ph("s04-cuerpo", pos=(0.5, 0.5), focus=(0.52, 0.3))
s04b = dict(s04, zoom=1.35, pos=(0.47, 0.14), focus=(0.52, 0.16))
E2 = 6.0
scenes["e2-identidad"] = (11, [
    dict(id="f03", start=0, dur=5.4, photo=s03, over=[
        block("f03", 1, '<i style="font-style:italic;text-transform:none">Haliaeetus</i>', top=300, cls="title", extra="font-size:84px"),
        block("f03", 2, '= águila <span class="acc">marina</span>', top=400, cls="kick", extra="font-size:46px"),
        block("f03", 3, '<i style="font-style:italic;text-transform:none">leucocephalus</i>', top=480, cls="title", extra="font-size:84px"),
        block("f03", 4, '= cabeza <span class="acc">blanca</span>', top=580, cls="kick", extra="font-size:46px"),
    ], anim=[
        # el nombre se escribe al decirlo; cada traducción llega con su palabra
        cam("f03", 0, 5.4, 1.0, 1.06),
        wipe("#f03-t1", word("Haliaeetus", E2) - 0.05),
        wipe("#f03-t3", word("leucocephalus", E2) - 0.05, dur=0.7),
        rise("#f03-t2", word("águila", E2, 2) - 0.05),
        rise("#f03-t4", word("cabeza", E2) - 0.05),
    ]),
    dict(id="f04b", start=5.4, dur=2.2, photo=s04, over=[
        label("f04b", 1, pt(s04, 0.56, 0.18), (700, 330), "CABEZA<br/>BLANCA"),
        label("f04b", 2, pt(s04, 0.37, 0.205), (150, 560), "PICO AMARILLO"),
        label("f04b", 3, pt(s04, 0.62, 0.42), (700, 760), "CUERPO<br/>MARRÓN"),
    ], anim=[
        cam("f04b", 5.4, 2.2, 1.0, 1.05),
        draw_label("f04b", 1, word("no", E2) - 0.05),
        draw_label("f04b", 2, word("no", E2) + 0.25),
        draw_label("f04b", 3, word("no", E2) + 0.55),
    ]),
    dict(id="f04", start=7.6, dur=3.4, photo=s04b, over=[
        block("f04", 1, '<span class="strike">Bald<span id="f04-bar" class="bar"></span></span><br/>'
              '<span id="f04-eq" style="display:inline-block">= <span class="acc">blanco</span></span>', top=760, cls="title xl"),
        block("f04", 2, "uso antiguo del inglés", top=1030, cls="kick"),
    ], anim=[
        # BALD entra con el corte; se tacha; pausa; "= BLANCO" aterriza (la pausa es la coma dramática)
        cam("f04", 7.6, 3.4, 1.0, 1.06),
        'tl.set("#f04-eq",{autoAlpha:0},0);',
        rise("#f04 .strike", 7.6, dist=28, dur=0.35),
        f'tl.fromTo("#f04-bar",{{scaleX:0,rotation:-4}},{{scaleX:1,rotation:-4,duration:0.35,ease:"power2.out"}},{word("palabra", E2) - 0.05:.3f});',
        rise("#f04-t2", word("antigua", E2) - 0.1),
        f'tl.fromTo("#f04-eq",{{autoAlpha:0,y:30,scale:0.86}},{{autoAlpha:1,y:0,scale:1,duration:0.45,ease:"back.out(1.6)"}},{word("significaba", E2) + 0.2:.3f});',
    ]),
])

# ---------------- E3 Anatomía (17-30)
s05 = ph("s05-alas", mode="fitw", zoom=1.1, top=420, dx=6)
s06 = ph("s06-pico", pos=(0.36, 0.4))
s07 = ph("s07-garras", pos=(0.47, 0.62), zoom=1.15)
s08 = ph("s08-ojos", mode="fitw", zoom=1.25, top=240, feather=8)
wl, wr = pt(s05, 0.14, 0.27), pt(s05, 0.79, 0.62)
bar_y = 610
f05_over = [
    f'<svg id="f05-dim" class="leader" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    f'<line x1="{wl[0]:.0f}" y1="{wl[1]:.0f}" x2="{wl[0]:.0f}" y2="{bar_y}" style="stroke-dasharray:8 8;stroke:#fff;stroke-width:2"/>'
    f'<line x1="{wr[0]:.0f}" y1="{wr[1]:.0f}" x2="{wr[0]:.0f}" y2="{bar_y}" style="stroke-dasharray:8 8;stroke:#fff;stroke-width:2"/>'
    f'<line x1="{wl[0]:.0f}" y1="{bar_y}" x2="{wr[0]:.0f}" y2="{bar_y}" style="stroke-width:6"/>'
    f'<line x1="{wl[0]:.0f}" y1="{bar_y-22}" x2="{wl[0]:.0f}" y2="{bar_y+22}" style="stroke-width:6"/>'
    f'<line x1="{wr[0]:.0f}" y1="{bar_y-22}" x2="{wr[0]:.0f}" y2="{bar_y+22}" style="stroke-width:6"/></svg>',
    block("f05", 1, '≈ 2 m', left=int((wl[0] + wr[0]) / 2) - 200, top=bar_y - 128, width=400, cls="title",
          extra="text-align:center;font-size:96px;color:#F2B705"),
    block("f05", 2, 'Envergadura', top=300, cls="title"),
]

# Comparación a escala sobre papel: 1 m = 300 px
def bar(n, y, length_m, color, label_txt, value_txt):
    px = 300 * length_m
    return (
        f'<div id="f05b-bar{n}" style="position:absolute;left:120px;top:{y}px;width:{px:.0f}px;height:34px;'
        f'background:{color};border-radius:3px"></div>'
        f'<div id="f05b-lab{n}" class="kick ink" style="left:120px;top:{y-58}px;font-size:36px">{label_txt} '
        f'<b style="font-family:Oswald;font-size:44px">{value_txt}</b></div>'
    )


scenes["e3-anatomia"] = (13, [
    dict(id="f05", start=0, dur=3.4, photo=s05, shade_bot=False, shade_top=True, over=f05_over),
    dict(id="f05b", start=3.4, dur=2.8, paper=True, over=[
        block("f05b", 1, 'Hembras:<br/><span class="acc" style="color:#C98F00">hasta 2.4 m</span>', top=300, cls="title ink"),
        block("f05b", 2, "Las hembras son ~25 % más grandes que los machos.", top=500, cls="kick ink", extra="font-size:34px;width:700px"),
        bar(1, 720, 1.7, "#8C8270", "Tus brazos abiertos", "~1.70 m"),
        bar(2, 860, 2.0, "#1F1A14", "Envergadura promedio", "~2 m"),
        bar(3, 1000, 2.4, "#F2B705", "Hembras grandes", "hasta 2.4 m"),
    ]),
    dict(id="f06", start=6.2, dur=2.2, photo=s06, over=[
        label("f06", 1, pt(s06, 0.17, 0.37), (300, 960), "PICO GANCHUDO"),
    ]),
    dict(id="f07", start=8.4, dur=2.2, photo=s07, over=[
        label("f07", 1, pt(s07, 0.44, 0.64), (140, 800), "GARRAS AFILADAS"),
    ]),
    dict(id="f08", start=10.6, dur=2.4, photo=s08, shade_top=True, over=[
        block("f08", 1, 'Vista mucho<br/>más <span class="acc">aguda</span>', top=300, cls="title"),
        block("f08", 2, "que la nuestra", top=490, cls="kick"),
    ]),
])

# ---------------- E4 Hábitat (30-39)
s10 = ph("s10-arbol", mode="fitw", zoom=1.0, top=280, feather=8)
map_svg_path = os.path.join(ROOT, "assets", "maps", "range.svg")
if os.path.exists(map_svg_path):
    map_html = f'<img id="f09-map" src="assets/maps/range.svg" alt="" style="position:absolute;left:170px;top:450px;width:720px" />'
else:
    map_html = f'<img id="f09-map" src="assets/photos/mapa-ph.png" alt="" style="position:absolute;left:170px;top:450px;width:720px;border-radius:8px" />'
scenes["e4-habitat"] = (9, [
    dict(id="f09", start=0, dur=5.0, paper=True, vig=False, shade_bot=False, over=[
        map_html,
        block("f09", 1, 'Dónde <span style="color:#C98F00">vive</span>', top=300, cls="title ink"),
        f'<div id="f09-legend" class="note ink" style="left:120px;top:396px;width:820px;opacity:1;font-size:28px">'
        f'<span style="color:#7A4FC4">■</span> todo el año &nbsp; <span style="color:#E88A2E">■</span> cría (verano) &nbsp; '
        f'<span style="color:#5E8FD0">■</span> invierno</div>',
        label("f09", 1, (170 + 0.40 * 720, 450 + 0.79 * 750), (560, 1010), '<span class="ink" style="text-shadow:none">NORTE<br/>DE MÉXICO</span>'),
    ]),
    dict(id="f10", start=5.0, dur=4.0, photo=s10, shade_top=True, over=[
        block("f10", 1, 'Siempre cerca<br/>del <span class="acc">agua</span>', top=300, cls="title"),
        block("f10", 2, "lagos · ríos · costas", top=500, cls="kick"),
    ]),
])

# ---------------- E5 Caza (39-52)
s11 = ph("s11-pez", pos=(0.62, 0.5))
s12 = ph("s12-carrona", mode="fitw", zoom=3.4, top=-380, dx=60, bg="#9a9a96")
s13 = ph("s13-pescadora", pos=(0.36, 0.42))
scenes["e5-caza"] = (13, [
    dict(id="f11", start=0, dur=4.0, photo=s11, shade_top=True, over=[
        block("f11", 1, 'Sobre todo<br/><span class="acc">peces</span>', top=300, cls="title xl"),
    ]),
    dict(id="f12", start=4.0, dur=3.6, photo=s12, shade_top=True, over=[
        block("f12", 1, 'También', top=300, cls="kick"),
        block("f12", 2, 'Aves<br/>Pequeños<br/>mamíferos<br/><span class="acc">Carroña</span>', top=360, cls="title"),
    ]),
    dict(id="f13", start=7.6, dur=5.4, photo=s13, over=[
        block("f13", 1, 'Y a veces…<br/><span class="acc">roba</span>', top=660, width=380, cls="title xl"),
        label("f13", 1, pt(s13, 0.29, 0.17), (600, 560), "ÁGUILA<br/>PESCADORA"),
    ]),
])

# ---------------- E6 Nido (52-67)
s14 = ph("s14-nido", mode="fitw", zoom=1.0, top=300, feather=8)
s16 = ph("s16-polluelos", pos=(0.42, 0.5))
s17 = ph("s17-juvenil", pos=(0.62, 0.4))
nest = dict(w=2.9, h=6.0, person=1.7)
S = 85  # px por metro en el diagrama
base_y = 1050
nx = 440
f15_svg = (
    f'<svg id="f15-diag" class="diag" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    # nido: trapecio de ramas
    f'<path d="M{nx} {base_y - S*nest["h"]:.0f} L{nx + S*nest["w"]:.0f} {base_y - S*nest["h"]:.0f} '
    f'L{nx + S*nest["w"]*0.86:.0f} {base_y} L{nx + S*nest["w"]*0.14:.0f} {base_y} Z" '
    f'style="fill:#6B4E2E;stroke:#3B2A16;stroke-width:4"/>'
    + "".join(
        f'<line x1="{nx + 10 + (i*37)%int(S*nest["w"]-20)}" y1="{base_y - S*nest["h"] + 30 + i*26}" '
        f'x2="{nx + 60 + (i*53)%int(S*nest["w"]-60)}" y2="{base_y - S*nest["h"] + 52 + i*26}" '
        f'style="stroke:#9C7A4E;stroke-width:5"/>'
        for i in range(int((S*nest["h"] - 70) // 26))
    )
    # persona 1.70 m
    + f'<g style="fill:#1F1A14">'
    f'<circle cx="300" cy="{base_y - S*1.7 + 13:.0f}" r="13"/>'
    f'<rect x="286" y="{base_y - S*1.7 + 30:.0f}" width="28" height="{S*1.7*0.45:.0f}" rx="10"/>'
    f'<rect x="288" y="{base_y - S*1.7*0.5:.0f}" width="11" height="{S*1.7*0.5:.0f}" rx="5"/>'
    f'<rect x="301" y="{base_y - S*1.7*0.5:.0f}" width="11" height="{S*1.7*0.5:.0f}" rx="5"/></g>'
    # cotas
    f'<line x1="{nx}" y1="{base_y - S*nest["h"] - 40:.0f}" x2="{nx + S*nest["w"]:.0f}" y2="{base_y - S*nest["h"] - 40:.0f}" style="stroke:#C98F00;stroke-width:6"/>'
    f'<line x1="{nx + S*nest["w"] + 40:.0f}" y1="{base_y - S*nest["h"]:.0f}" x2="{nx + S*nest["w"] + 40:.0f}" y2="{base_y}" style="stroke:#C98F00;stroke-width:6"/>'
    f'<line x1="120" y1="{base_y}" x2="960" y2="{base_y}" style="stroke:#1F1A14;stroke-width:3"/>'
    "</svg>"
)
scenes["e6-nido"] = (15, [
    dict(id="f14", start=0, dur=4.5, photo=s14, shade_top=True, over=[
        block("f14", 1, 'Los nidos<br/>más <span class="acc">grandes</span>', top=300, cls="title"),
        block("f14", 2, "de Norteamérica", top=490, cls="kick"),
    ]),
    dict(id="f15", start=4.5, dur=4.5, paper=True, vig=False, shade_bot=False, over=[
        f15_svg,
        block("f15", 1, 'El nido <span style="color:#C98F00">récord</span>', top=300, cls="title ink"),
        f'<div id="f15-w" class="title ink" style="left:{nx + 20}px;top:{base_y - S*nest["h"] - 130:.0f}px;font-size:72px;color:#C98F00">2.9 m</div>',
        f'<div id="f15-h" class="title ink" style="left:{nx + S*nest["w"] + 60:.0f}px;top:{base_y - S*nest["h"]/2 - 110:.0f}px;font-size:72px;color:#C98F00">6 m</div>',
        f'<div id="f15-p" class="kick ink" style="left:200px;top:{base_y - S*1.7 - 90:.0f}px;font-size:30px">persona<br/>1.70 m</div>',
    ]),
    dict(id="f16", start=9.0, dur=3.6, photo=s16, shade_top=True, over=[
        block("f16", 1, '1–3 huevos', top=300, cls="title"),
        block("f16", 2, '~35 días de incubación · ambos padres', top=398, cls="kick"),
    ]),
    dict(id="f17", start=12.6, dur=2.4, photo=s17, over=[
        block("f17", 1, 'Cabeza blanca:<br/><span class="acc">~5 años</span>', top=820, width=520, cls="title"),
    ]),
])

# ---------------- E7 Conservación (67-83)
s18 = ph("s21-vuelo", mode="fitw", zoom=1.25, top=520, dx=40, sepia=True)
s19 = ph("s16-huevos", mode="fitw", zoom=1.9, top=420, dx=-513, sepia=True, feather=4)
s21 = dict(P["s21-vuelo"])
s21.update(sepia=False)
crack = (
    f'<svg id="f19-crack" class="leader" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    f'<path d="M548 640 L520 720 L566 790 L528 870 L580 950 L556 1010" style="fill:none;stroke:#1a1208;stroke-width:6;stroke-linejoin:round"/>'
    "</svg>"
)
scenes["e7-conservacion"] = (16, [
    dict(id="f18", start=0, dur=3.9, photo=s18, shade_top=True, over=[
        block("f18", 1, 'Caza<br/>Pérdida de hábitat<br/><span style="background:#F2B705;color:#14110d;padding:2px 14px 0;text-shadow:none;display:inline-block;margin-top:18px;line-height:1">DDT</span>', top=300, cls="title"),
    ]),
    dict(id="f19", start=3.9, dur=2.7, photo=s19, shade_bot=False, over=[
        crack,
        block("f19", 1, 'Cascarones<br/><span class="acc">frágiles</span>', top=300, cls="title"),
        f'<div id="f19-n" class="note" style="left:120px;top:1640px;width:700px;font-size:24px" data-layout-ignore>Huevos reales; grieta ilustrativa</div>',
    ]),
    dict(id="f20", start=6.6, dur=3.1, paper=True, vig=False, shade_bot=False, raw_under='<div class="paper-sepia"></div>', over=[
        f'<div id="f20-n" class="big" style="left:120px;top:520px;font-size:340px;color:#7A2E1A">417</div>',
        block("f20", 1, 'parejas', top=860, cls="title ink"),
        block("f20", 2, '1963 · Estados Unidos continental', top=970, cls="kick ink", extra="font-size:36px"),
        block("f20", 3, 'Fuente: USFWS', top=1030, cls="note ink", extra="font-size:28px"),
    ]),
    dict(id="f21", start=9.7, dur=6.3, photo=s21, shade_top=True, over=[
        block("f21", 1, '1972 · DDT prohibido<br/>2007 · fuera de peligro', top=300, cls="kick", extra="font-size:40px"),
        f'<div id="f21-n" class="big" style="left:120px;top:420px;font-size:210px">71,400</div>',
        block("f21", 2, 'parejas hoy', top=610, cls="title"),
        block("f21", 3, 'USFWS, 2020 (datos 2018–2019)', top=710, cls="note", extra="font-size:28px"),
    ]),
], ".paper-sepia{position:absolute;inset:0;background:#d9c7a3;mix-blend-mode:multiply}")

# ---------------- E8 Cierre (83-93)
s22 = ph("s22-vuelo", mode="fitw", zoom=1.05, top=560, dx=-20, edge="top", feather=22)
s23 = ph("s23-paisaje", pos=(0.5, 0.5))
scenes["e8-cierre"] = (10, [
    dict(id="f22", start=0, dur=3.2, photo=s22, shade_bot=False),
    dict(id="f23", start=3.2, dur=6.8, photo=s23, shade_top=True, over=[
        block("f23", 1, 'Protejamos<br/>la vida<br/><span class="acc">silvestre.</span>', top=300, cls="title xl"),
        f'<div id="f23-cred" class="note" style="left:120px;top:1700px;width:760px;font-size:22px" data-layout-ignore>'
        f"Imágenes: USFWS, NPS y autores de Wikimedia Commons (CC BY / CC BY-SA). Créditos completos en la descripción.</div>",
    ]),
])

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
ids = {
    "e1-gancho": "e1", "e2-identidad": "e2", "e3-anatomia": "e3", "e4-habitat": "e4",
    "e5-caza": "e5", "e6-nido": "e6", "e7-conservacion": "e7", "e8-cierre": "e8",
}
for name, spec in scenes.items():
    dur, shots, *css = spec
    with open(os.path.join(ROOT, "compositions", name + ".html"), "w") as fh:
        fh.write(scene_file(ids[name], dur, shots, css[0] if css else ""))
print("ok", len(scenes), "escenas")
