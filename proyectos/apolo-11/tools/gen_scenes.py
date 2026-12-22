#!/usr/bin/env python3
"""Escenas del documental «Apolo 11» (compositions/*.html) hechas con scene_kit.

Fase 3: E1–E3 animadas con la voz real (palabras.json); E4–E8 siguen posadas hasta la Fase 4.
Uso: python3 tools/gen_scenes.py  (desde proyectos/apolo-11)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit  # noqa: E402
from scene_kit import block, end_card_stack, label, ph, pt, write_scenes, P, PILL_CSS  # noqa: E402
from scene_kit import cam, rise, pop, draw_label, word_after  # noqa: E402


SUB_CSS = """
.subdemo{position:absolute;left:140px;width:800px;bottom:480px;text-align:center;
  font-family:"Inter",sans-serif;font-weight:900;font-size:58px;line-height:1.12;color:#fff;
  text-shadow:0 0 3px rgba(0,0,0,.9),0 3px 12px rgba(0,0,0,.75)}
.subdemo span{background:rgba(10,8,5,.42);padding:4px 14px;border-radius:6px;
  -webkit-box-decoration-break:clone;box-decoration-break:clone}
.subdemo b{color:#F2B705;font-weight:900}
.rope circle{fill:none;stroke:#1F1A14;stroke-width:10}
.rope path{fill:none;stroke:#B8731E;stroke-width:6}
.rope text{font-family:Oswald,sans-serif;font-weight:700;font-size:56px;fill:#1F1A14;text-anchor:middle}
""" + PILL_CSS


def sub(text, hot):
    """Subtítulo de muestra: `hot` es la palabra que se está diciendo (amarilla)."""
    return f'<div class="subdemo"><span>{text.replace(hot, f"<b>{hot}</b>", 1)}</span></div>'


# ---------------------------------------------------------------- fotos (NASA, dominio público)
ph("p01", pos=(0.45, 0.4), focus=(0.45, 0.35))   # AS11-40-5903 Aldrin, visor
ph("p02", pos=(0.4, 0.45), focus=(0.36, 0.3))    # despegue del Saturno V
ph("p03", pos=(0.5, 0.55), focus=(0.5, 0.5))     # AS11-40-5927 módulo lunar Eagle en la superficie
ph("p04", pos=(0.45, 0.5), focus=(0.45, 0.5))    # AS11-37-5448 Mar de la Tranquilidad desde órbita
ph("p05", pos=(0.55, 0.5), focus=(0.6, 0.45))    # AS11-40-5875 Aldrin y la bandera
ph("p06", pos=(0.55, 0.6), focus=(0.6, 0.7))     # AS11-40-5878 huella
ph("p07", pos=(0.4, 0.55), focus=(0.4, 0.5))     # S69-39996 llegada de las muestras
ph("p08", pos=(0.5, 0.45), focus=(0.5, 0.4))     # AS11-44-6550 la Tierra sobre el horizonte lunar
ph("p09", mode="fitw", zoom=1.15, top=640, focus=(0.5, 0.45), feather=8)     # S69-31739 tripulación
ph("p10", pos=(0.45, 0.6), focus=(0.45, 0.65))   # AS11-44-6642 el Eagle y la Tierra

END = dict(src="p01", pos=(0.45, 0.4), focus=(0.45, 0.35))

# inicio absoluto de cada escena (sincroniza con palabras.json)
T = dict(e1=0.0, e2=5.9, e3=9.0, e4=16.4, e5=23.0, e6=31.0, e7=38.0, e8=43.2, e9=52.6)


def at(w, scene, d=0.0):
    """Segundo (relativo a la escena) de la primera palabra `w` dicha desde que empieza la escena."""
    return round(scene_kit.word_after(w, T[scene], T[scene]) + d, 3)


# ---------------------------------------------------------------- E1 gancho
f01 = dict(id="f01", start=0, dur=5.9, photo=P["p01"], shade_top=True, over=[
    block("f01", 1, '<span style="display:block">APOLO</span><span class="acc" style="display:block;font-size:220px;line-height:.9">11</span>',
          top=300, cls="title xl"),
    block("f01", 2, '<span style="background:rgba(10,8,5,.55);padding:4px 14px;border-radius:6px">Menos memoria que tu celular</span>', top=710, cls="kick"),
], anim=[
    cam("f01", 0, 5.9, 1.0, 1.10, entry=False),
    rise("#f01-t2", at("menos", "e1", -0.1)),
])

# ---------------------------------------------------------------- E2 misión
f02 = dict(id="f02", start=0, dur=3.1, photo=P["p02"], shade_top=True, over=[
    block("f02", 1, "JULIO DE 1969", top=300, cls="kick"),
    block("f02", 2, "SATURNO V", top=352, cls="title xl"),
], anim=[
    cam("f02", 0, 3.1, 1.0, 1.07),
    rise("#f02-t1", at("misión", "e2", -0.1)),
    pop("#f02-t2", at("Apolo", "e2", -0.1)),
])

# ---------------------------------------------------------------- E3 alunizaje
f03 = dict(id="f03", start=0, dur=4.9, photo=P["p03"], shade_top=True, over=[
    block("f03", 1, "20 DE JULIO", top=300, cls="kick"),
    block("f03", 2, "1969", top=352, cls="big"),
    label("f03", 1, pt(P["p03"], 0.5, 0.45), (380, 720), "MÓDULO LUNAR EAGLE", align="left"),
], anim=[
    cam("f03", 0, 4.9, 1.0, 1.08),
    rise("#f03-t1", at("20", "e3", -0.1)),
    pop("#f03-t2", at("1969", "e3", -0.1)),
    draw_label("f03", 1, at("Eagle", "e3", -0.1)),
])
f04 = dict(id="f04", start=4.9, dur=2.5, photo=P["p04"], shade_top=True, over=[
    block("f04", 1, "MAR DE LA<br>TRANQUILIDAD", top=300, cls="title"),
], anim=[
    cam("f04", 4.9, 2.5, 1.0, 1.06),
    rise("#f04-t1", at("Mar", "e3", -0.1)),
])

# ---------------------------------------------------------------- E4 la computadora (lámina; foto del DSKY pendiente)
f05 = dict(id="f05", start=0, dur=6.6, paper=True, over=[
    block("f05", 1, "COMPUTADORA<br>DE GUIADO", top=320, cls="title ink"),
    block("f05", 2, '≈4 <span style="font-size:110px">KB</span>', top=620, cls="big",
          extra="color:#1F1A14;text-shadow:none;font-size:240px"),
    block("f05", 3, "de memoria para trabajar", top=900, cls="kick ink", extra="font-size:46px"),
    block("f05", 4, "2,048 palabras · NASA, «Computers in Spaceflight»", top=1000, cls="note ink"),
], anim=[
    cam("f05", 0, 6.6, 1.0, 1.05),  # Fase 3: solo cámara (para el corte de entrada); revelados en la Fase 4
])

# ---------------------------------------------------------------- E5 memoria tejida (lámina con diagrama)
ROPE = ['<svg id="f06-rope" class="diag rope" viewBox="0 0 1080 1920" width="1080" height="1920">']
for i, bit in enumerate([1, 0, 1, 1, 0]):
    x = 200 + i * 170
    ROPE.append(f'<circle cx="{x}" cy="820" r="56"/>')
    ROPE.append(f'<text x="{x}" y="1000">{bit}</text>')
d = "M120 820"
for i, bit in enumerate([1, 0, 1, 1, 0]):
    x = 200 + i * 170
    d += f" L{x - 56} 820 L{x + 56} 820" if bit else f" L{x - 85} 820 Q{x} 720 {x + 85} 820"
d += " L960 820"
ROPE.append(f'<path d="{d}"/></svg>')
f06 = dict(id="f06", start=0, dur=8.0, paper=True, over=[
    block("f06", 1, "PROGRAMA<br>TEJIDO A MANO", top=320, cls="title ink"),
    "".join(ROPE),
    block("f06", 2, "El hilo pasa por dentro del anillo: 1 · por fuera: 0", top=1080, cls="note ink"),
])

# ---------------------------------------------------------------- E6 caminata
f07 = dict(id="f07", start=0, dur=2.6, photo=P["p09"], shade_top=True, over=[
    block("f07", 1, "LA TRIPULACIÓN", top=300, cls="kick"),
    label("f07", 1, pt(P["p09"], 0.2, 0.32), (150, 520), "ARMSTRONG", align="left"),
    label("f07", 2, pt(P["p09"], 0.8, 0.33), (930, 600), "ALDRIN", align="right"),
])
f08 = dict(id="f08", start=2.6, dur=2.8, photo=P["p05"], shade_top=True, over=[
    block("f08", 1, '≈2 <span style="font-size:90px">H</span> 30 <span style="font-size:90px">MIN</span>', top=300, cls="big",
          extra="font-size:170px;white-space:nowrap"),
    block("f08", 2, "caminando sobre la Luna", top=520, cls="kick"),
])
f09 = dict(id="f09", start=5.4, dur=1.6, photo=P["p06"], shade_top=True, over=[
    block("f09", 1, "UNA HUELLA", top=300, cls="title xl"),
])

# ---------------------------------------------------------------- E7 muestras
f10 = dict(id="f10", start=0, dur=5.2, photo=P["p07"], shade_top=True, over=[
    block("f10", 1, '21.7 <span style="font-size:90px">kg</span>', top=300, cls="big", extra="font-size:200px"),
    block("f10", 2, "de rocas y suelo lunar", top=530, cls="kick"),
    block("f10", 3, "Llegada de las muestras a Houston, 1969", top=600, cls="note"),
])

# ---------------------------------------------------------------- E8 remate y cierre
f11 = dict(id="f11", start=0, dur=4.8, photo=P["p08"], shade_top=True, over=[
    block("f11", 1, "MENOS MEMORIA<br>QUE UNA FOTO<br>DE TU CELULAR", top=300, cls="title"),
])
f12 = dict(id="f12", start=4.8, dur=4.6, photo=P["p10"], shade_top=True, over=[
    block("f12", 1, '<span style="display:block">EL SALTO MÁS GRANDE</span><span class="acc" style="display:block">LA COMPUTADORA MÁS PEQUEÑA</span>',
          top=300, cls="title", extra="font-size:62px"),
])

# ---------------------------------------------------------------- E9 final
f13, END_CSS = end_card_stack("f13", dict(END, bg="#000"), T["e9"], dur=6.0)

PAPER_CSS = "#f05-cam,#f05-push,#f06-cam,#f06-push{transform-origin:120px 760px}"
SCENES = {
    "e1-gancho": (5.9, [f01], SUB_CSS),
    "e2-mision": (3.1, [f02]),
    "e3-alunizaje": (7.4, [f03, f04]),
    "e4-computadora": (6.6, [f05], PAPER_CSS),
    "e5-memoria": (8.0, [f06], SUB_CSS + PAPER_CSS),
    "e6-caminata": (7.0, [f07, f08, f09]),
    "e7-muestras": (5.2, [f10]),
    "e8-cierre": (9.4, [f11, f12]),
    "e9-final": (6.0, [f13], END_CSS),
}
IDS = {k: k.split("-")[0] for k in SCENES}

if __name__ == "__main__":
    write_scenes(SCENES, IDS)
