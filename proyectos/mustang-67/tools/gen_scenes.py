#!/usr/bin/env python3
"""Escenas del documental «Mustang '67» (compositions/*.html) hechas con scene_kit.

Fase 2: cada toma posada en su estado final (storyboard, sin "anim").
Uso: python3 tools/gen_scenes.py  (desde proyectos/mustang-67)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_kit import *  # noqa: F401,F403
from scene_kit import cam, rise, pop, wipe, bar_in, word, word_after, draw_line, draw_label, counter, end_card_shot, ACCENT, H, P, W, block, bar_row, label, ph, pt, write_scenes, ICON_FOLLOW, ICON_SHARE, PILL_CSS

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
ph("p07", pos=(0.36, 0.55), focus=(0.3, 0.55))            # convertible '67 azul
ph("p08", pos=(0.33, 0.6), focus=(0.3, 0.6))              # fastback GT rojo '67
ph("p09", mode="fitw", zoom=1.6, dx=100, top=600, focus=(0.4, 0.6), feather=8)  # Shelby GT500 '67 original
ph("p10", mode="fitw", zoom=1.55, dx=40, focus=(0.5, 0.6), feather=10)  # Eleanor (réplica), de perfil
ph("p11", pos=(0.35, 0.6), focus=(0.3, 0.62))             # fastback GT verde '67 (cierre)
END = dict(src="p01", pos=(0.33, 0.55), focus=(0.25, 0.55))

# ---------------------------------------------------------------- tomas (tiempos relativos a su escena)
# inicio absoluto de cada escena (para sincronizar con palabras.json)
T = dict(e1=0.0, e2=7.0, e3=17.4, e4=23.8, e5=37.3, e6=45.3, e7=53.8, e8=62.1, e9=66.1)


def at(w, scene, d=0.0):
    """Segundo (relativo a la escena) de la primera palabra `w` dicha desde que empieza la escena."""
    return round(word_after(w, T[scene], T[scene]) + d, 3)


def grow(sel, t, dur=0.6, origin="50% 50%"):
    return f'tl.from("{sel}",{{scaleX:0,transformOrigin:"{origin}",duration:{dur},ease:"power2.out"}},{t:.3f});'


# ---------------------------------------------------------------- E1 gancho
f01 = dict(id="f01", start=0, dur=7.0, photo=P["p01"], shade_top=True, over=[
    block("f01", 1, '<span style="display:block">MUSTANG</span><span class="acc" style="display:block;font-size:220px;line-height:.9">’67</span>',
          top=300, cls="title xl"),
    block("f01", 2, '<span style="background:rgba(10,8,5,.55);padding:4px 14px;border-radius:6px">El año en que tuvo que crecer</span>', top=640, cls="kick"),
], anim=[
    cam("f01", 0, 7.0, 1.0, 1.10, entry=False),
    rise("#f01-t2", at("agrandar", "e1", -0.1)),
])

# ---------------------------------------------------------------- E2 origen
f02 = dict(id="f02", start=0, dur=5.0, photo=P["p02"], shade_top=True, over=[
    block("f02", 1, "1964", top=320, cls="big"),
    block("f02", 2, "Feria Mundial de Nueva York", top=530, cls="kick"),
], anim=[
    cam("f02", 0, 5.0, 1.0, 1.07),
    pop("#f02-t1", at("1964", "e2", -0.1)),
    rise("#f02-t2", at("Feria", "e2", -0.08)),
])
f03 = dict(id="f03", start=5.0, dur=5.4, paper=True, over=[
    block("f03", 1, "PRIMER AÑO", top=330, cls="title ink"),
    bar_row("f03", 1, 620, 100000, 418000, "Pronóstico de Ford", "~100,000", color="#8a8170"),
    bar_row("f03", 2, 800, 418000, 418000, "Vendidos", "~418,000"),
    block("f03", 3, "Abr 1964 – abr 1965 · The Henry Ford, Hagerty", top=960, cls="note ink"),
], anim=[
    cam("f03", 5.0, 5.4, 1.0, 1.05),
    rise("#f03-t1", 5.15),
    bar_in("f03", 1, at("100,000", "e2", -0.1)),
    rise("#f03-t3", at("100,000", "e2", 0.4), dist=16),
    bar_in("f03", 2, at("vendió", "e2", -0.05), dur=1.1),
])

# ---------------------------------------------------------------- E3 competencia
f04 = dict(id="f04", start=0, dur=6.4, photo=P["p03"], shade_top=True, over=[
    block("f04", 1, "NACEN LOS", top=300, cls="kick"),
    block("f04", 2, "PONY CARS", top=352, cls="title xl"),
    label("f04", 1, pt(P["p03"], 0.84, 0.52), (150, 720), "CHEVROLET CAMARO 1967", align="left"),
], anim=[
    cam("f04", 0, 6.4, 1.0, 1.08),
    rise("#f04-t1", at("categoría", "e3", -0.3)),
    pop("#f04-t2", at("pony", "e3", -0.1)),
    draw_label("f04", 1, at("Chevrolet", "e3", -0.1)),
])

# ---------------------------------------------------------------- E4 rediseño
f05 = dict(id="f05", start=0, dur=5.5, photo=P["p04"], shade_top=True, over=[
    block("f05", 1, "PRIMER GRAN<br>REDISEÑO", top=300, cls="title"),
    '<svg id="f05-dim" class="leader dimline" viewBox="0 0 1080 1920" width="1080" height="1920">'
    '<line x1="150" y1="1180" x2="930" y2="1180"/>'
    '<path d="M120 1180 l40 -22 v44 z"/><path d="M960 1180 l-40 -22 v44 z"/>'
    '<line x1="120" y1="1130" x2="120" y2="1230" style="stroke-width:4"/>'
    '<line x1="960" y1="1130" x2="960" y2="1230" style="stroke-width:4"/></svg>',
    block("f05", 2, "MÁS ANCHO", top=1086, cls="kick", extra="text-align:center;color:#F2B705;font-size:48px"),
], anim=[
    cam("f05", 0, 5.5, 1.0, 1.06),
    rise("#f05-t1", at("primer", "e4", -0.1)),
    grow("#f05-dim", at("carrocería", "e4", 0.1), dur=0.7, origin="540px 1180px"),
    rise("#f05-t2", at("ancha", "e4", -0.08)),
])
f06 = dict(id="f06", start=5.5, dur=8.0, photo=P["p05"], shade_top=True, over=[
    block("f06", 1, "V8 BLOQUE<br>GRANDE", top=300, cls="title"),
    label("f06", 1, pt(P["p05"], 0.44, 0.27), (560, 760), "390 pulg³ · 6.4 L", align="left"),
    block("f06", 2, '<span id="f06-hp">320</span> <span style="font-size:80px">hp</span>', top=880, cls="big", extra="font-size:200px"),
    block("f06", 3, "brutos", top=1080, cls="note"),
], anim=[
    cam("f06", 5.5, 8.0, 1.0, 1.12),
    rise("#f06-t1", at("V8", "e4", -0.1)),
    draw_label("f06", 1, at("390", "e4", -0.1)),
    rise("#f06-t2", at("320", "e4", -0.15), dur=0.3),
    counter("#f06-hp", at("320", "e4", -0.1), 0, 320, dur=1.0),
    rise("#f06-t3", at("caballos", "e4", 0.0), dist=14),
])

# ---------------------------------------------------------------- E5 versiones
f07 = dict(id="f07", start=0, dur=1.7, photo=P["p06"], shade_top=True, over=[
    block("f07", 1, "CUPÉ", top=300, cls="title xl"),
], anim=[cam("f07", 0, 1.7, 1.0, 1.05), pop("#f07-t1", at("cupé", "e5", -0.12), dur=0.35)])
f08 = dict(id="f08", start=1.7, dur=0.8, photo=P["p07"], shade_top=True, over=[
    block("f08", 1, "CONVERTIBLE", top=300, cls="title xl"),
], anim=[cam("f08", 1.7, 0.8, 1.0, 1.04), pop("#f08-t1", at("convertible", "e5", -0.12), dur=0.3)])
f09 = dict(id="f09", start=2.5, dur=1.3, photo=P["p08"], shade_top=True, over=[
    block("f09", 1, "FASTBACK", top=300, cls="title xl"),
], anim=[cam("f09", 2.5, 1.3, 1.0, 1.05), pop("#f09-t1", at("fastback", "e5", -0.12), dur=0.35)])
f10 = dict(id="f10", start=3.8, dur=4.2, paper=True, over=[
    block("f10", 1, "PRODUCCIÓN 1967", top=320, cls="kick ink"),
    block("f10", 2, '<span id="f10-n">472,121</span>', top=380, cls="big", extra="color:#1F1A14;text-shadow:none;font-size:200px"),
    bar_row("f10", 1, 720, 356271, 356271, "Cupé", "356,271"),
    bar_row("f10", 2, 880, 71042, 356271, "Fastback", "71,042"),
    bar_row("f10", 3, 1040, 44808, 356271, "Convertible", "44,808"),
    block("f10", 3, "Año modelo 1967 · MustangSpecs", top=1130, cls="note ink"),
], anim=[
    cam("f10", 3.8, 4.2, 1.0, 1.05),
    rise("#f10-t1", 3.95, dist=16),
    rise("#f10-t2", at("salieron", "e5", -0.1), dur=0.3),
    counter("#f10-n", at("salieron", "e5", 0.0), 0, 472121, dur=1.8),
    bar_in("f10", 1, at("472,000", "e5", -0.1)),
    bar_in("f10", 2, at("472,000", "e5", 0.15)),
    bar_in("f10", 3, at("472,000", "e5", 0.4)),
    rise("#f10-t3", at("472,000", "e5", 0.6), dist=14),
])

# ---------------------------------------------------------------- E6 Shelby (foto de un GT500 1967 original)
f11 = dict(id="f11", start=0, dur=8.5, photo=P["p09"], over=[
    '<div style="position:absolute;left:0;right:0;top:0;height:1000px;background:linear-gradient(#0b0906 0%,#0b0906 80%,rgba(11,9,6,0) 100%)"></div>',
    block("f11", 1, "CARROLL SHELBY · 1967", top=300, cls="kick"),
    block("f11", 2, 'SHELBY <span style="color:#F2B705">GT500</span>', top=350, cls="title xl", extra="font-size:112px;white-space:nowrap"),
    '<div id="f11-band" style="position:absolute;left:120px;top:500px;width:840px;height:10px;background:#F2B705;transform-origin:0 50%"></div>',
    block("f11", 4, "V8 428", top=540, cls="title", extra="font-size:96px;white-space:nowrap"),
    block("f11", 5, "7.0 litros", top=572, left=460, width=420, cls="kick", extra="font-size:52px"),
    block("f11", 6, '<span id="f11-hp">355</span> <span style="font-size:72px">hp</span>', top=660, cls="big",
          extra="font-size:170px;white-space:nowrap"),
    block("f11", 7, "brutos", top=770, left=600, width=300, cls="kick", extra="font-size:40px"),
], anim=[
    cam("f11", 0, 8.5, 1.0, 1.06),
    rise("#f11-t1", at("Carroll", "e6", -0.1), dist=16),
    pop("#f11-t2", at("GT500", "e6", -0.1)),
    grow("#f11-band", at("GT500", "e6", 0.3), dur=0.6, origin="0% 50%"),
    rise("#f11-t4", at("V8", "e6", -0.1)),
    rise("#f11-t5", at("siete", "e6", -0.1), dist=16),
    rise("#f11-t6", at("355", "e6", -0.15), dur=0.3),
    counter("#f11-hp", at("355", "e6", -0.1), 0, 355, dur=1.0),
    rise("#f11-t7", at("caballos", "e6", 0.0), dist=14),
])

# ---------------------------------------------------------------- E7 Eleanor
f12 = dict(id="f12", start=0, dur=8.3, photo=P["p10"], shade_top=True, over=[
    block("f12", 1, "EN EL CINE", top=300, cls="kick"),
    block("f12", 2, "«60 SEGUNDOS» (2000)", top=352, cls="title", extra="font-size:72px"),
    block("f12", 3, "ELEANOR", top=1060, cls="title xl acc"),
    block("f12", 4, "Réplica en exhibición", top=480, cls="note"),
], anim=[
    cam("f12", 0, 8.3, 1.0, 1.07),
    rise("#f12-t1", at("2000", "e7", -0.1)),
    rise("#f12-t4", at("transformado", "e7", -0.1), dist=14),
    rise("#f12-t2", at("estrella", "e7", -0.1)),
    pop("#f12-t3", at("Eleanor", "e7", -0.1)),
])

# ---------------------------------------------------------------- E8 cierre
f13 = dict(id="f13", start=0, dur=4.0, photo=P["p11"], shade_top=True, over=[
    block("f13", 1, '<span id="f13-a" style="display:block">ÍCONO</span><span id="f13-b" class="acc" style="display:block">DESDE 1967</span>', top=300, cls="title xl"),
], anim=[
    cam("f13", 0, 4.0, 1.0, 1.08),
    rise("#f13-a", at("ícono", "e8", -0.1)),
    rise("#f13-b", at("ícono", "e8", 0.2)),
])

# ---------------------------------------------------------------- E9 final
f14, END_CSS = end_card_shot("f14", dict(END, bg="#000"), T["e9"], dur=6.1)

PAPER_CSS = "#f03-cam,#f03-push,#f10-cam,#f10-push{transform-origin:120px 760px}"
SCENES = {
    "e1-gancho": (7.0, [f01]),
    "e2-origen": (10.4, [f02, f03], PAPER_CSS),
    "e3-competencia": (6.4, [f04]),
    "e4-rediseno": (13.5, [f05, f06], SUB_CSS),
    "e5-versiones": (8.0, [f07, f08, f09, f10], PAPER_CSS),
    "e6-shelby": (8.5, [f11], PAPER_CSS),
    "e7-eleanor": (8.3, [f12]),
    "e8-cierre": (4.0, [f13]),
    "e9-final": (6.1, [f14], END_CSS),
}
IDS = {k: k.split("-")[0] for k in SCENES}

if __name__ == "__main__":
    write_scenes(SCENES, IDS)
