#!/usr/bin/env python3
"""Kit de escenas para documentales informativos verticales (HyperFrames, 1080x1920).

Copia este archivo a <proyecto>/tools/ junto a tu gen_scenes.py y haz `from scene_kit import *`.
Rutas: espera <proyecto>/video/assets/photos/*.jpg y <proyecto>/video/assets/voice/palabras.json.

Piezas:
- ph(), photo_html(): foto con modo "cover" o "fitw" (ancho completo con bordes difuminados).
- cam(): Ken Burns lineal (#id-cam) + empujón de corte (#id-push): la cámara nunca se detiene.
- rise / wipe / pop / draw_line / counter / draw_label: revelados en la palabra exacta de la voz.
- label(), block(): rótulos con línea guía y bloques de texto.
- bar_row/bar_in, timeline/timeline_in, quote: barras proporcionales, línea de tiempo vertical y citas.
- end_card_stack(): pantalla final con botones apilados Like / Sígueme / Comparte + fundido (estilo actual).
- end_card_shot(): pantalla final antigua «Sígueme para más» + botones Seguir / Compartir.
- scene_file(), write_scenes(): escriben compositions/<escena>.html.
Ejemplo completo (9 escenas, 26 tomas): ejemplo_escenas_aguila.py.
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
    ox, oy = photo.get("origin") or (pt(photo, *photo["focus"]) if "focus" in photo else (W / 2, H / 2))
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


def video_html(sid, photo, start, dur):
    """Clip de video en lugar de la foto: assets/video/<src>.mp4, ya recortado a 1080x1920 (prep_clips.py).
    El <video> es el elemento temporizado; sus capas de cámara (#id-cam, #id-push) no llevan tiempo, por eso
    va fuera de la toma, justo debajo de ella. Sin sonido: el audio es la mezcla."""
    ox, oy = photo.get("origin") or (W * photo.get("focus", (0.5, 0.5))[0], H * photo.get("focus", (0.5, 0.5))[1])
    return (
        f'<div id="{sid}-cam" class="cam" style="transform-origin:{ox:.0f}px {oy:.0f}px">'
        f'<div id="{sid}-push" class="cam" style="transform-origin:{ox:.0f}px {oy:.0f}px">'
        f'<video id="{sid}-img" class="clip photo" src="assets/video/{photo["src"]}.mp4" muted playsinline '
        f'data-start="{start}" data-duration="{dur}" data-media-start="{photo.get("media_start", 0)}" '
        f'data-track-index="1" data-hf-media-start-basis="local" style="left:0;top:0;width:{W}px;height:{H}px;object-fit:cover"></video>'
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


def pop(sel, t, dur=0.45, origin="0% 50%"):
    """Llegada con peso (crece hasta su tamaño: mismo signo que el empuje de cámara)."""
    return (f'tl.fromTo("{sel}",{{autoAlpha:0,y:24,scale:0.86}},'
            f'{{autoAlpha:1,y:0,scale:1,duration:{dur},ease:"back.out(1.6)",transformOrigin:"{origin}"}},{t:.3f});')


def draw_line(sel, t, length, dur=0.5):
    return (f'tl.fromTo("{sel}",{{strokeDasharray:{length:.0f},strokeDashoffset:{length:.0f}}},'
            f'{{strokeDashoffset:0,duration:{dur},ease:"power2.out"}},{t:.3f});')


def counter(sel, t, a, b, dur=1.4):
    return ('{const el=document.querySelector("' + sel + '"),o={v:' + str(a) + '};'
            'tl.fromTo(o,{v:' + str(a) + '},{v:' + str(b) + ',duration:' + str(dur) + ',ease:"power2.out",'
            'onUpdate:()=>{el.textContent=String(Math.round(o.v)).replace(/\\B(?=(\\d{3})+(?!\\d))/g,",")}},'
            + f"{t:.3f}" + ');}')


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
.shade-left{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.55),rgba(0,0,0,.25) 45%,rgba(0,0,0,0) 70%)}
"""


def scene_file(cid, dur, shots, extra_css=""):
    body, js = [], []
    for sh in shots:
        sid = sh["id"]
        inner = []
        is_video = "photo" in sh and sh["photo"].get("video")
        if is_video:
            body.append(video_html(sid, sh["photo"], sh["start"], sh["dur"]))
        elif "photo" in sh:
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
        if "photo" not in sh:  # papel/diagrama: toda la lámina va en la cámara
            inner = [f'<div id="{sid}-cam" class="cam"><div id="{sid}-push" class="cam">'] + inner + ["</div></div>"]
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


# ---------------------------------------------------------------- fotos y tiempos
P = {}  # foto por clave (para calcular anclas con pt())


def ph(key, **kw):
    """Registra una foto de assets/photos/<key>.jpg. kw: mode, pos, focus, origin, zoom, top, dx, feather, sepia..."""
    P[key] = dict(src=key, **kw)
    return P[key]


def word_after(w, t0, host):
    """Segundo (relativo a la escena `host`) de la primera `w` dicha a partir del segundo absoluto t0.
    Útil cuando la palabra se repite en el guion (p. ej. «más»)."""
    hit = next(d["t"] for d in WORDS if d["t"] >= t0 and d["w"].strip("«»\",.:;…¡!¿?").lower() == w.lower())
    return round(hit - host, 3)


# ---------------------------------------------------------------- infografías genéricas (sobre papel o foto)
def bar_row(sid, n, top, value, vmax, label_txt, value_txt, color=ACCENT, width=760, ink=True):
    """Barra horizontal proporcional (value/vmax del ancho), con rótulo encima. Para comparar cantidades
    o tamaños a escala. Revélala con bar_in(). ink=True: texto oscuro (sobre papel)."""
    px = width * value / vmax
    cls = "kick ink" if ink else "kick"
    return (
        f'<div id="{sid}-bar{n}" style="position:absolute;left:120px;top:{top}px;width:{px:.0f}px;height:34px;'
        f'background:{color};border-radius:3px;transform-origin:0 50%"></div>'
        f'<div id="{sid}-blab{n}" class="{cls}" style="left:120px;top:{top - 58}px;font-size:36px">{label_txt} '
        f'<b style="font-family:Oswald;font-size:44px">{value_txt}</b></div>'
    )


def bar_in(sid, n, t, dur=0.6):
    return (rise(f"#{sid}-blab{n}", t, dist=16, dur=0.3)
            + f'tl.from("#{sid}-bar{n}",{{scaleX:0,duration:{dur},ease:"power2.out"}},{t + 0.05:.3f});')


def timeline(sid, items, top=320, step=170, ink=True, color=ACCENT):
    """Línea de tiempo vertical (cabe en 9:16): items = [("1963", "texto breve"), ...].
    Cada hito tiene punto, año grande y texto; se revela con timeline_in(sid, i, t, step)."""
    txt = "#1F1A14" if ink else "#fff"
    out = [f'<svg id="{sid}-tl" class="leader" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    for i in range(1, len(items)):
        y0, y1 = top + 30 + (i - 1) * step, top + 30 + i * step
        out.append(f'<line id="{sid}-seg{i}" x1="150" y1="{y0}" x2="150" y2="{y1}" '
                   f'style="stroke:{txt};stroke-width:4;opacity:.45"/>')
    for i in range(len(items)):
        out.append(f'<circle id="{sid}-dot{i}" cx="150" cy="{top + 30 + i * step}" r="13" '
                   f'style="fill:{color};stroke:{txt};stroke-width:3"/>')
    out.append("</svg>")
    sh = "none" if ink else "0 2px 14px rgba(0,0,0,.55)"
    for i, (year, text) in enumerate(items):
        y = top + i * step
        out.append(f'<div id="{sid}-hito{i}" style="position:absolute;left:190px;top:{y - 12}px;width:690px;'
                   f'color:{txt};text-shadow:{sh}"><div style="font-family:Oswald;font-weight:700;font-size:64px;line-height:1">{year}</div>'
                   f'<div style="font-family:Inter;font-weight:700;font-size:34px;line-height:1.2">{text}</div></div>')
    return "".join(out)


def timeline_in(sid, i, t, step=170):
    """Revela el hito i en el segundo t: el tramo de línea llega a él, aparece el punto y sube el texto."""
    js = ""
    if i > 0:
        js += draw_line(f"#{sid}-seg{i}", t - 0.35, step, dur=0.35)
    js += (f'tl.from("#{sid}-dot{i}",{{scale:0,transformOrigin:"50% 50%",duration:0.3,ease:"back.out(1.6)"}},{t:.3f});'
           + rise(f"#{sid}-hito{i}", t + 0.05, dist=20, dur=0.35))
    return js


def quote(sid, text, author, top=360, ink=False):
    """Cita textual con su autor (solo citas verificadas, con fuente en la Fase 1).
    Revélala con rise(f"#{sid}-q", t) y rise(f"#{sid}-qa", t2)."""
    col = "#1F1A14" if ink else "#fff"
    sh = "none" if ink else "0 2px 14px rgba(0,0,0,.55)"
    return (f'<div style="position:absolute;left:120px;top:{top}px;width:768px;color:{col};text-shadow:{sh}">'
            f'<div id="{sid}-q" style="font-family:Oswald;font-weight:700;font-size:64px;line-height:1.08">'
            f'<span style="color:{ACCENT}">«</span>{text}<span style="color:{ACCENT}">»</span></div>'
            f'<div id="{sid}-qa" style="margin-top:22px;font-family:Inter;font-weight:700;font-size:38px">— {author}</div></div>')


# ---------------------------------------------------------------- pantalla final (CTA)
ICON_FOLLOW = ('<svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true"><path d="M12 5v14M5 12h14" '
               'stroke="currentColor" stroke-width="3.2" stroke-linecap="round" fill="none"/></svg>')
ICON_SHARE = ('<svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true"><path d="M14 5l7 6.5-7 6.5v-4'
              'c-5 0-8.5 1.6-11 5 1-5.2 4-9.8 11-10.6z" fill="currentColor"/></svg>')
PILL_CSS = (".pill{position:absolute;display:flex;align-items:center;gap:12px;height:96px;padding:0 34px 0 26px;"
            "border-radius:48px;font-family:'Inter',sans-serif;font-weight:800;font-size:40px;"
            "box-shadow:0 6px 24px rgba(0,0,0,.35)}")


def end_card_shot(sid, photo, host, dur=7.0, line1="Sígueme", line2="para más",
                  words=("sígueme", "para", "más", "comparte"), fade=1.3):
    """Toma final: el animal mira a cámara, la cámara sigue entrando, el texto y los botones llegan con
    las palabras de la frase final, y tras la voz quedan ~3 s de aire antes del fundido a negro.
    `words` = palabras de la voz que disparan: línea 1, línea 2, botón Seguir, botón Compartir.
    Devuelve (toma, css_extra). Usa la toma como única toma de su escena; pasa css_extra a scene_file."""
    w1, w2, w3, w4 = (word_after(w, host, host) for w in words)
    shot = dict(id=sid, start=0, dur=dur, photo=photo, shade_top=True, over=[
        block(sid, 1, f'<span id="{sid}-a" style="display:block">{line1}</span>'
              f'<span id="{sid}-b" class="acc" style="display:block">{line2}</span>', top=300, cls="title xl"),
        f'<div id="{sid}-p1" class="pill" style="left:120px;top:604px;background:{ACCENT};color:#1F1A14">{ICON_FOLLOW}Seguir</div>',
        f'<div id="{sid}-p2" class="pill" style="left:420px;top:604px;background:#fff;color:#1F1A14">{ICON_SHARE}Compartir</div>',
        f'<div id="{sid}-fade" class="dim"></div>',
    ], anim=[
        cam(sid, 0, dur, 1.0, 1.08, exit=False),
        rise(f"#{sid}-a", w1 - 0.1),
        rise(f"#{sid}-b", w2 - 0.05),
        pop(f"#{sid}-p1", w3 - 0.1),
        pop(f"#{sid}-p2", w4 - 0.05),
        f'tl.to("#{sid}-fade",{{opacity:1,duration:{fade},ease:"power1.in"}},{dur - fade:.2f});',
    ])
    return shot, PILL_CSS


# ---------------------------------------------------------------- pantalla final con botones apilados
STACK_CSS = (".btn{position:absolute;left:50%;transform:translateX(-50%);display:flex;align-items:center;"
             "justify-content:center;border-radius:60px;font-family:'Inter',sans-serif;font-weight:800;"
             "color:#1F1A14;box-shadow:0 6px 24px rgba(0,0,0,.35)}"
             ".btn-like{width:600px;height:116px;font-size:52px;background:#F2B15A}"
             ".btn-w{width:556px;height:104px;font-size:48px;background:#fff}"
             ".scrim{position:absolute;left:0;right:0;top:420px;height:860px;"
             "background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,.55),rgba(0,0,0,0) 70%)}")


def end_card_stack(sid, photo, host, dur=6.0, title=None, words=("like", "sígueme", "comparte"), fade=1.3):
    """Toma final con tres botones apilados y centrados: «Like» (ámbar), «Sígueme» y «Comparte» (blancos).
    Cada botón aparece cuando la voz dice su palabra (frase tipo «Dale like, sígueme y comparte»).
    `title`: rótulo opcional arriba de los botones. Devuelve (toma, css_extra)."""
    w1, w2, w3 = (word_after(w, host, host) for w in words)
    over = ['<div class="scrim"></div>']
    if title:
        over.append(block(sid, 1, title, top=560, left=0, width=W, cls="title",
                          extra="text-align:center;color:#F2B705;font-size:96px"))
    over += [
        f'<div id="{sid}-b1" class="btn btn-like" style="top:720px">Like</div>',
        f'<div id="{sid}-b2" class="btn btn-w" style="top:862px">Sígueme</div>',
        f'<div id="{sid}-b3" class="btn btn-w" style="top:992px">Comparte</div>',
        f'<div id="{sid}-fade" class="dim"></div>',
    ]
    anim = [cam(sid, 0, dur, 1.0, 1.08, exit=False)]
    if title:
        anim.append(rise(f"#{sid}-t1", max(0.1, w1 - 0.5)))
    anim += [
        f'tl.from("#{sid}-b1",{{scale:0.6,autoAlpha:0,duration:0.35,ease:"back.out(1.6)"}},{w1 - 0.1:.3f});',
        f'tl.from("#{sid}-b2",{{scale:0.6,autoAlpha:0,duration:0.35,ease:"back.out(1.6)"}},{w2 - 0.1:.3f});',
        f'tl.from("#{sid}-b3",{{scale:0.6,autoAlpha:0,duration:0.35,ease:"back.out(1.6)"}},{w3 - 0.1:.3f});',
        f'tl.to("#{sid}-fade",{{opacity:1,duration:{fade},ease:"power1.in"}},{dur - fade:.2f});',
    ]
    return dict(id=sid, start=0, dur=dur, photo=photo, shade_top=True, over=over, anim=anim), STACK_CSS


# ---------------------------------------------------------------- escribir
def write_scenes(scenes, ids):
    """scenes: {"e1-gancho": (duración, [tomas], css_extra?)}; ids: {"e1-gancho": "e1"}."""
    os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
    for name, spec in scenes.items():
        dur, shots, *css = spec
        with open(os.path.join(ROOT, "compositions", name + ".html"), "w") as fh:
            fh.write(scene_file(ids[name], dur, shots, css[0] if css else ""))
    print("ok", len(scenes), "escenas")
