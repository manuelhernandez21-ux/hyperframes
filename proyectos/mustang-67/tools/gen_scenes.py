#!/usr/bin/env python3
"""Escenas del documental «Mustang '67» (compositions/*.html) hechas con scene_kit.

Fase 2: cada toma posada en su estado final (storyboard, sin "anim").
Uso: python3 tools/gen_scenes.py  (desde proyectos/mustang-67)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_kit import *  # noqa: F401,F403
from scene_kit import cam, rise, pop, wipe, bar_in, word, draw_line, ACCENT, H, P, W, block, bar_row, label, ph, pt, write_scenes, ICON_FOLLOW, ICON_SHARE, PILL_CSS

# Muestra de subtítulo en la posición nueva (más abajo y centrado), solo para el storyboard.
SUB_CSS = """
.subdemo{position:absolute;left:140px;width:800px;bottom:480px;text-align:center;
  font-family:"Inter",sans-serif;font-weight:900;font-size:58px;line-height:1.12;color:#fff;
  text-shadow:0 0 3px rgba(0,0,0,.9),0 3px 12px rgba(0,0,0,.75)}
.subdemo span{background:rgba(10,8,5,.42);padding:4px 14px;border-radius:6px;
  -webkit-box-decoration-break:clone;box-decoration-break:clone}
.subdemo b{color:#F2B705;font-weight:900}
.pend{position:absolute;inset:0;background:#1b1712;
  background-image:repeating-linear-gradient(45deg,rgba(242,183,5,.08) 0 30px,transparent 30px 60px)}
.dimline line{stroke:#F2B705;stroke-width:6}
.dimline path{fill:#F2B705}
""" + PILL_CSS


def sub(text, hot):
    """Subtítulo de muestra: `hot` es la palabra que se está diciendo (amarilla)."""
    return f'<div class="subdemo"><span>{text.replace(hot, f"<b>{hot}</b>", 1)}</span></div>'


def pending(sid, what, why):
    return [
        '<div class="pend"></div>',
        block(sid, 1, "FOTO PENDIENTE", top=640, cls="kick", extra="color:#F2B705;text-align:center"),
        block(sid, 2, what, top=720, cls="title", extra="text-align:center"),
        block(sid, 3, why, top=960, cls="note", extra="text-align:center"),
    ]


# ---------------------------------------------------------------- fotos
ph("p01", pos=(0.33, 0.55), focus=(0.25, 0.55))           # fastback verde '67, la parrilla
ph("p02", pos=(0.5, 0.5), focus=(0.5, 0.5), sepia=True)   # convertible 1965 (el primero), en sepia
ph("p03", pos=(0.72, 0.55), focus=(0.83, 0.52))           # Camaro 1967
ph("p04", pos=(0.33, 0.6), focus=(0.3, 0.6))              # fastback GT negro '67 de frente
ph("p05", pos=(0.45, 0.45), focus=(0.44, 0.28))           # vano del motor 390
ph("p06", pos=(0.62, 0.55), focus=(0.62, 0.55))           # hardtop (cupé) '67
ph("p08", pos=(0.33, 0.6), focus=(0.3, 0.6))              # fastback GT rojo '67
ph("p10", mode="fitw", zoom=1.55, dx=40, focus=(0.5, 0.6), feather=10)  # Eleanor (réplica), de perfil
ph("p11", pos=(0.35, 0.6), focus=(0.3, 0.62))             # fastback GT verde '67 (cierre)
END = dict(src="p01", pos=(0.33, 0.55), focus=(0.25, 0.55))

# ---------------------------------------------------------------- tomas (tiempos relativos a su escena)
E1, E2 = 0.0, 7.2  # inicio absoluto de cada escena animada (para word())
f01 = dict(id="f01", start=0, dur=7.2, photo=P["p01"], shade_top=True, over=[
    block("f01", 1, '<span style="display:block">MUSTANG</span><span id="f01-yr" class="acc" style="display:block;font-size:220px;line-height:.9">’67</span>',
          top=300, cls="title xl"),
    block("f01", 2, '<span style="background:rgba(10,8,5,.55);padding:4px 14px;border-radius:6px">El año en que tuvo que crecer</span>', top=640, cls="kick"),
], anim=[
    cam("f01", 0, 7.2, 1.0, 1.10, entry=False),
    rise("#f01-t2", word("agrandar", E1) - 0.1),
])

f02 = dict(id="f02", start=0, dur=5.1, photo=P["p02"], shade_top=True, over=[
    block("f02", 1, "1964", top=320, cls="big"),
    block("f02", 2, "Feria Mundial de Nueva York", top=530, cls="kick"),
], anim=[
    cam("f02", 0, 5.1, 1.0, 1.07),
    pop("#f02-t1", word("1964", E2) - 0.1),
    rise("#f02-t2", word("Feria", E2) - 0.08),
])
f03 = dict(id="f03", start=5.1, dur=5.9, paper=True, over=[
    block("f03", 1, "PRIMER AÑO", top=330, cls="title ink"),
    bar_row("f03", 1, 620, 100000, 418000, "Pronóstico de Ford", "~100,000", color="#8a8170"),
    bar_row("f03", 2, 800, 418000, 418000, "Vendidos", "~418,000"),
    block("f03", 3, "Abr 1964 – abr 1965 · The Henry Ford, Hagerty", top=960, cls="note ink"),
], anim=[
    cam("f03", 5.1, 5.9, 1.0, 1.05),
    rise("#f03-t1", 5.25),
    bar_in("f03", 1, word("100,000", E2) - 0.1),
    bar_in("f03", 2, word("vendió", E2) - 0.05, dur=1.1),
    rise("#f03-t3", word("100,000", E2) + 0.4, dist=16),
])

f04 = dict(id="f04", start=0, dur=7.0, photo=P["p03"], shade_top=True, over=[
    block("f04", 1, "NACEN LOS", top=300, cls="kick"),
    block("f04", 2, "PONY CARS", top=352, cls="title xl"),
    label("f04", 1, pt(P["p03"], 0.84, 0.52), (300, 760), "CHEVROLET CAMARO 1967", align="left"),
    sub("y Chevrolet respondió con el Camaro.", "Camaro."),
])

ax = pt(P["p04"], 0.04, 0.72)
f05 = dict(id="f05", start=0, dur=6.5, photo=P["p04"], shade_top=True, over=[
    block("f05", 1, "PRIMER GRAN<br>REDISEÑO", top=300, cls="title"),
    '<svg class="leader dimline" viewBox="0 0 1080 1920" width="1080" height="1920">'
    '<line x1="150" y1="1180" x2="930" y2="1180"/>'
    '<path d="M120 1180 l40 -22 v44 z"/><path d="M960 1180 l-40 -22 v44 z"/>'
    '<line x1="120" y1="1130" x2="120" y2="1230" style="stroke-width:4"/>'
    '<line x1="960" y1="1130" x2="960" y2="1230" style="stroke-width:4"/></svg>',
    block("f05", 2, "MÁS ANCHO", top=1086, cls="kick", extra="text-align:center;color:#F2B705;font-size:48px"),
    sub("una carrocería más ancha y,", "ancha"),
])
f06 = dict(id="f06", start=6.5, dur=6.5, photo=P["p05"], shade_top=True, over=[
    block("f06", 1, "V8 BLOQUE<br>GRANDE", top=300, cls="title"),
    label("f06", 1, pt(P["p05"], 0.44, 0.27), (560, 760), "390 pulg³ · 6.4 L", align="left"),
    block("f06", 2, '320 <span style="font-size:80px">hp</span>', top=880, cls="big", extra="font-size:200px"),
    block("f06", 3, "brutos", top=1080, cls="note"),
    sub("y trescientos veinte caballos.", "veinte"),
])

f07 = dict(id="f07", start=0, dur=1.5, photo=P["p06"], shade_top=True, over=[
    block("f07", 1, "CUPÉ", top=300, cls="title xl"),
    sub("Se vendía como cupé,", "cupé,"),
])
f08 = dict(id="f08", start=1.5, dur=1.5, over=pending("f08", "CONVERTIBLE 1967", "Aquí va la foto del convertible ’67 que falta") + [
    sub("convertible y fastback.", "convertible")])
f09 = dict(id="f09", start=3.0, dur=1.6, photo=P["p08"], shade_top=True, over=[
    block("f09", 1, "FASTBACK", top=300, cls="title xl"),
    sub("convertible y fastback.", "fastback."),
])
f10 = dict(id="f10", start=4.6, dur=3.4, paper=True, over=[
    block("f10", 1, "PRODUCCIÓN 1967", top=320, cls="kick ink"),
    block("f10", 2, "472,121", top=380, cls="big", extra="color:#1F1A14;text-shadow:none;font-size:200px"),
    bar_row("f10", 1, 720, 356271, 356271, "Cupé", "356,271"),
    bar_row("f10", 2, 880, 71042, 356271, "Fastback", "71,042"),
    bar_row("f10", 3, 1040, 44808, 356271, "Convertible", "44,808"),
    block("f10", 3, "Año modelo 1967 · MustangSpecs", top=1130, cls="note ink"),
    sub("salieron de fábrica cuatrocientos setenta y dos mil.", "dos"),
])

f11 = dict(id="f11", start=0, dur=8.0, over=pending("f11", "SHELBY GT500 1967", "Falta un GT500 original del 67 (no réplica)") + [
    block("f11", 4, 'SHELBY <span class="acc">GT500</span>', top=300, cls="title"),
    block("f11", 5, "V8 428 · 7.0 L · 355 hp brutos", top=1110, cls="kick", extra="text-align:center"),
    sub("con un V8 de siete litros", "siete")])

f12 = dict(id="f12", start=0, dur=8.0, photo=P["p10"], shade_top=True, over=[
    block("f12", 1, "EN EL CINE", top=300, cls="kick"),
    block("f12", 2, "«60 SEGUNDOS» (2000)", top=352, cls="title", extra="font-size:72px"),
    block("f12", 3, "ELEANOR", top=1090, cls="title xl acc"),
    sub("fue la estrella de «60 segundos»: Eleanor.", "Eleanor."),
])

f13 = dict(id="f13", start=0, dur=4.0, photo=P["p11"], shade_top=True, over=[
    block("f13", 1, 'ÍCONO<br><span class="acc">DESDE 1967</span>', top=300, cls="title xl"),
    sub("sigue siendo un ícono.", "ícono."),
])

f14 = dict(id="f14", start=0, dur=5.0, photo=dict(END, bg="#000"), shade_top=True, over=[
    '<div class="dim" style="opacity:.45"></div>',
    block("f14", 1, 'Sígueme<br><span class="acc">para más</span>', top=300, cls="title xl"),
    f'<div class="pill" style="left:120px;top:604px;background:{ACCENT};color:#1F1A14">{ICON_FOLLOW}Seguir</div>',
    f'<div class="pill" style="left:420px;top:604px;background:#fff;color:#1F1A14">{ICON_SHARE}Compartir</div>',
    sub("Sígueme para más, y comparte este video.", "comparte"),
])

SCENES = {
    "e1-gancho": (7.2, [f01], SUB_CSS),
    "e2-origen": (11.0, [f02, f03], SUB_CSS),
    "e3-competencia": (7.0, [f04], SUB_CSS),
    "e4-rediseno": (13.0, [f05, f06], SUB_CSS),
    "e5-versiones": (8.0, [f07, f08, f09, f10], SUB_CSS),
    "e6-shelby": (8.0, [f11], SUB_CSS),
    "e7-eleanor": (8.0, [f12], SUB_CSS),
    "e8-cierre": (4.0, [f13], SUB_CSS),
    "e9-final": (5.0, [f14], SUB_CSS),
}
IDS = {k: k.split("-")[0] for k in SCENES}

if __name__ == "__main__":
    write_scenes(SCENES, IDS)
