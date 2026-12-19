#!/usr/bin/env python3
"""EJEMPLO COMPLETO: las 9 escenas del documental del águila calva (100 s), hechas con scene_kit.

Sirve de modelo de tabla de tomas: cada toma = foto + cámara + revelados atados a palabras de la voz.
Las fotos y palabras.json son de ese proyecto; para un video nuevo, copia la estructura, no los valores.
(En el original, la escena E9 se escribió a mano; hoy se haría con end_card_shot().)
"""
from scene_kit import *  # noqa: F401,F403

# ================================================================ THE SHOTS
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

# ---------------- E3 Anatomía (17-29)
E3 = 17.0
s05 = ph("s05-alas", mode="fitw", zoom=1.1, top=420, dx=6, focus=(0.5, 0.45))
s06 = ph("s06-pico", pos=(0.36, 0.4), focus=(0.2, 0.38))
s07 = ph("s07-garras", pos=(0.47, 0.62), zoom=1.15, focus=(0.45, 0.62))
s08 = ph("s08-ojos", mode="fitw", zoom=1.25, top=240, feather=8, focus=(0.5, 0.3))
wl, wr = pt(s05, 0.14, 0.27), pt(s05, 0.79, 0.62)
bar_y = 610
f05_over = [
    f'<svg id="f05-dim" class="leader" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    f'<g id="f05-v"><line x1="{wl[0]:.0f}" y1="{wl[1]:.0f}" x2="{wl[0]:.0f}" y2="{bar_y}" style="stroke-dasharray:8 8;stroke:#fff;stroke-width:2"/>'
    f'<line x1="{wr[0]:.0f}" y1="{wr[1]:.0f}" x2="{wr[0]:.0f}" y2="{bar_y}" style="stroke-dasharray:8 8;stroke:#fff;stroke-width:2"/></g>'
    f'<line id="f05-bar" x1="{wl[0]:.0f}" y1="{bar_y}" x2="{wr[0]:.0f}" y2="{bar_y}" style="stroke-width:6"/>'
    f'<line id="f05-tl" x1="{wl[0]:.0f}" y1="{bar_y-22}" x2="{wl[0]:.0f}" y2="{bar_y+22}" style="stroke-width:6"/>'
    f'<line id="f05-tr" x1="{wr[0]:.0f}" y1="{bar_y-22}" x2="{wr[0]:.0f}" y2="{bar_y+22}" style="stroke-width:6"/></svg>',
    block("f05", 1, '≈ 2 m', left=int((wl[0] + wr[0]) / 2) - 200, top=bar_y - 128, width=400, cls="title",
          extra="text-align:center;font-size:96px;color:#F2B705"),
    block("f05", 2, 'Envergadura', top=300, cls="title"),
]


# Comparación a escala sobre papel: 1 m = 300 px
def bar(n, y, length_m, color, label_txt, value_txt):
    px = 300 * length_m
    return (
        f'<div id="f05b-bar{n}" style="position:absolute;left:120px;top:{y}px;width:{px:.0f}px;height:34px;'
        f'background:{color};border-radius:3px;transform-origin:0 50%"></div>'
        f'<div id="f05b-lab{n}" class="kick ink" style="left:120px;top:{y-58}px;font-size:36px">{label_txt} '
        f'<b style="font-family:Oswald;font-size:44px">{value_txt}</b></div>'
    )


def bars_in(n, t, dur=0.6):
    return (rise(f"#f05b-lab{n}", t, dist=16, dur=0.3)
            + f'tl.from("#f05b-bar{n}",{{scaleX:0,duration:{dur},ease:"power2.out"}},{t + 0.05:.3f});')


scenes["e3-anatomia"] = (12, [
    dict(id="f05", start=0, dur=2.3, photo=s05, shade_bot=False, shade_top=True, over=f05_over, anim=[
        # "Sus alas miden unos dos metros": la regla se tiende de punta a punta y llega la cifra
        cam("f05", 0, 2.3, 1.0, 1.05),
        rise("#f05-t2", 0.1),
        f'tl.from("#f05-v",{{autoAlpha:0,duration:0.3}},{word("alas", E3):.3f});',
        f'tl.from("#f05-bar",{{scaleX:0,transformOrigin:"0% 50%",duration:0.6,ease:"power2.inOut"}},{word("alas", E3) + 0.1:.3f});',
        f'tl.from("#f05-tl, #f05-tr",{{scaleY:0,transformOrigin:"50% 50%",duration:0.25,stagger:0.5,ease:"back.out(1.6)"}},{word("alas", E3) + 0.05:.3f});',
        pop("#f05-t1", word("dos", E3) - 0.1, origin="50% 50%"),
    ]),
    dict(id="f05b", start=2.3, dur=4.1, paper=True, over=[
        block("f05b", 1, 'Hembras:<br/><span id="f05b-acc" class="acc" style="color:#C98F00;display:inline-block">hasta 2.4 m</span>', top=300, cls="title ink"),
        block("f05b", 2, "Las hembras son ~25 % más grandes que los machos.", top=500, cls="kick ink", extra="font-size:34px;width:700px"),
        bar(1, 720, 1.7, "#8C8270", "Tus brazos abiertos", "~1.70 m"),
        bar(2, 860, 2.0, "#1F1A14", "Envergadura promedio", "~2 m"),
        bar(3, 1000, 2.4, "#F2B705", "Hembras grandes", "hasta 2.4 m"),
    ], anim=[
        # barras a escala: tú, el promedio y, con "rozan", la hembra grande
        cam("f05b", 2.3, 4.1, 1.0, 1.03),
        rise("#f05b-t1", 2.4),
        'tl.set("#f05b-acc",{autoAlpha:0},0);',
        rise("#f05b-t2", word("grandes", E3) - 0.1),
        bars_in(1, word("machos", E3) - 0.2),
        bars_in(2, word("machos", E3) + 0.15),
        bars_in(3, word("rozan", E3), dur=0.9),
        pop("#f05b-acc", word("dos", E3, 2)),
    ]),
    dict(id="f06", start=6.4, dur=1.2, photo=s06, over=[
        label("f06", 1, pt(s06, 0.17, 0.37), (300, 960), "PICO GANCHUDO"),
    ], anim=[
        cam("f06", 6.4, 1.2, 1.0, 1.04),
        draw_label("f06", 1, word("ganchudo", E3) - 0.2),
    ]),
    dict(id="f07", start=7.6, dur=1.0, photo=s07, over=[
        label("f07", 1, pt(s07, 0.44, 0.64), (140, 800), "GARRAS AFILADAS"),
    ], anim=[
        cam("f07", 7.6, 1.0, 1.0, 1.04),
        draw_label("f07", 1, word("garras", E3) - 0.05),
    ]),
    dict(id="f08", start=8.6, dur=3.4, photo=s08, shade_top=True, over=[
        block("f08", 1, 'Vista mucho<br/>más <span class="acc">aguda</span>', top=300, cls="title"),
        block("f08", 2, "que la nuestra", top=490, cls="kick"),
    ], anim=[
        # la mirada de frente: empuje hacia los ojos
        cam("f08", 8.6, 3.4, 1.0, 1.09),
        rise("#f08-t1", word("vista", E3) - 0.1),
        rise("#f08-t2", word("nuestra", E3) - 0.25),
    ]),
])

# ---------------- E4 Hábitat (29-37.5)
E4 = 29.0
s10 = ph("s10-arbol", mode="fitw", zoom=1.0, top=280, feather=8, focus=(0.6, 0.45))
map_svg_path = os.path.join(ROOT, "assets", "maps", "range.svg")
if os.path.exists(map_svg_path):
    map_html = f'<img id="f09-map" src="assets/maps/range.svg" alt="" style="position:absolute;left:170px;top:450px;width:720px" />'
else:
    map_html = f'<img id="f09-map" src="assets/photos/mapa-ph.png" alt="" style="position:absolute;left:170px;top:450px;width:720px;border-radius:8px" />'
scenes["e4-habitat"] = (8.5, [
    dict(id="f09", start=0, dur=4.0, paper=True, vig=False, shade_bot=False, over=[
        map_html,
        block("f09", 1, 'Dónde <span style="color:#C98F00">vive</span>', top=300, cls="title ink"),
        f'<div id="f09-legend" class="note ink" style="left:120px;top:396px;width:820px;opacity:1;font-size:28px">'
        f'<span style="color:#7A4FC4">■</span> todo el año &nbsp; <span style="color:#E88A2E">■</span> cría (verano) &nbsp; '
        f'<span style="color:#5E8FD0">■</span> invierno</div>',
        label("f09", 1, (170 + 0.40 * 720, 450 + 0.79 * 750), (560, 1010), '<span class="ink" style="text-shadow:none">NORTE<br/>DE MÉXICO</span>'),
    ], anim=[
        # "desde Alaska... hasta el norte de México": el mapa se descubre de norte a sur
        cam("f09", 0, 4.0, 1.0, 1.04),
        rise("#f09-t1", 0.1),
        rise("#f09-legend", 0.35, dist=14, dur=0.3),
        f'tl.fromTo("#f09-map",{{clipPath:"inset(0% 0% 100% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",'
        f'duration:{word("México", E4) - word("Alaska", E4) + 0.3:.2f},ease:"power1.inOut"}},{word("Alaska", E4) - 0.15:.3f});',
        draw_label("f09", 1, word("hasta", E4)),
    ]),
    dict(id="f10", start=4.0, dur=4.5, photo=s10, shade_top=True, over=[
        block("f10", 1, 'Siempre cerca<br/>del <span class="acc">agua</span>', top=300, cls="title"),
        block("f10", 2, '<span id="f10-k1" style="display:inline-block">lagos ·</span> '
              '<span id="f10-k2" style="display:inline-block">ríos ·</span> '
              '<span id="f10-k3" style="display:inline-block">costas</span>', top=500, cls="kick"),
    ], anim=[
        cam("f10", 4.0, 4.5, 1.0, 1.07),
        rise("#f10-t1", 4.05),
        rise("#f10-k1", word("lagos", E4) - 0.05, dist=18, dur=0.3),
        rise("#f10-k2", word("ríos", E4) - 0.05, dist=18, dur=0.3),
        rise("#f10-k3", word("costas", E4) - 0.05, dist=18, dur=0.3),
    ]),
])

# ---------------- E5 Caza (37.5-50.5)
E5 = 37.5
s11 = ph("s11-pez", pos=(0.62, 0.5), focus=(0.62, 0.78))
s12 = ph("s12-carrona", mode="fitw", zoom=3.4, top=-380, dx=60, bg="#9a9a96", origin=(540, 1280))
s13 = ph("s13-pescadora", pos=(0.36, 0.42), focus=(0.4, 0.3))
scenes["e5-caza"] = (13, [
    dict(id="f11", start=0, dur=4.1, photo=s11, shade_top=True, over=[
        block("f11", 1, 'Sobre todo<br/><span id="f11-acc" class="acc" style="display:inline-block">peces</span>', top=300, cls="title xl"),
    ], anim=[
        # "desciende y los atrapa con sus garras": la cámara va hacia las garras y el pez
        cam("f11", 0, 4.1, 1.0, 1.12),
        'tl.set("#f11-acc",{autoAlpha:0},0);',
        rise("#f11-t1", 0.15),
        pop("#f11-acc", word("peces", E5) - 0.1),
    ]),
    dict(id="f12", start=4.1, dur=3.0, photo=s12, shade_top=True, over=[
        block("f12", 1, 'También', top=300, cls="kick"),
        block("f12", 2, '<span id="f12-a" style="display:block">Aves</span><span id="f12-b" style="display:block">Pequeños<br/>mamíferos</span>'
              '<span id="f12-c" class="acc" style="display:block">Carroña</span>', top=360, cls="title"),
    ], anim=[
        cam("f12", 4.1, 3.0, 1.0, 1.05),
        rise("#f12-t1", word("También", E5) - 0.05, dist=18, dur=0.3),
        rise("#f12-a", word("aves", E5) - 0.1),
        rise("#f12-b", word("pequeños", E5) - 0.1),
        rise("#f12-c", word("carroña", E5) - 0.1),
    ]),
    dict(id="f13", start=7.1, dur=5.9, photo=s13, over=[
        '<div class="shade-left"></div>',
        block("f13", 1, 'Y a veces…<br/><span id="f13-acc" class="acc" style="display:inline-block">roba</span>', top=660, width=380, cls="title xl"),
        label("f13", 1, pt(s13, 0.29, 0.17), (600, 560), "ÁGUILA<br/>PESCADORA"),
    ], anim=[
        # la persecución: pausa breve antes de "roba" (coma dramática)
        cam("f13", 7.1, 5.9, 1.0, 1.08),
        'tl.set("#f13-acc",{autoAlpha:0},0);',
        rise("#f13-t1", word("veces", E5) - 0.4),
        pop("#f13-acc", word("roba", E5) - 0.05, dur=0.5),
        draw_label("f13", 1, word("pescadora", E5) - 0.15),
    ]),
])

# ---------------- E6 Nido (50.5-66)
E6 = 50.5
s14 = ph("s14-nido", mode="fitw", zoom=1.0, top=300, feather=8, origin=(570, 655))
s16 = ph("s16-polluelos", pos=(0.42, 0.5), focus=(0.45, 0.45))
s17 = ph("s17-juvenil", pos=(0.62, 0.4), focus=(0.5, 0.35))
nest = dict(w=2.9, h=6.0, person=1.7)
S = 85  # px por metro en el diagrama
base_y = 1050
nx = 440
NW, NH = S * nest["w"], S * nest["h"]
f15_svg = (
    f'<svg id="f15-diag" class="diag" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    f'<line id="f15-ground" x1="120" y1="{base_y}" x2="960" y2="{base_y}" style="stroke:#1F1A14;stroke-width:3"/>'
    # nido: trapecio de ramas (crece desde el suelo)
    f'<g id="f15-nest"><path d="M{nx} {base_y - NH:.0f} L{nx + NW:.0f} {base_y - NH:.0f} '
    f'L{nx + NW*0.86:.0f} {base_y} L{nx + NW*0.14:.0f} {base_y} Z" '
    f'style="fill:#6B4E2E;stroke:#3B2A16;stroke-width:4"/>'
    + "".join(
        f'<line x1="{nx + 10 + (i*37)%int(NW-20)}" y1="{base_y - NH + 30 + i*26}" '
        f'x2="{nx + 60 + (i*53)%int(NW-60)}" y2="{base_y - NH + 52 + i*26}" '
        f'style="stroke:#9C7A4E;stroke-width:5"/>'
        for i in range(int((NH - 70) // 26))
    )
    + "</g>"
    # persona 1.70 m
    + f'<g id="f15-person" style="fill:#1F1A14">'
    f'<circle cx="300" cy="{base_y - S*1.7 + 13:.0f}" r="13"/>'
    f'<rect x="286" y="{base_y - S*1.7 + 30:.0f}" width="28" height="{S*1.7*0.45:.0f}" rx="10"/>'
    f'<rect x="288" y="{base_y - S*1.7*0.5:.0f}" width="11" height="{S*1.7*0.5:.0f}" rx="5"/>'
    f'<rect x="301" y="{base_y - S*1.7*0.5:.0f}" width="11" height="{S*1.7*0.5:.0f}" rx="5"/></g>'
    # cotas
    f'<line id="f15-cw" x1="{nx}" y1="{base_y - NH - 40:.0f}" x2="{nx + NW:.0f}" y2="{base_y - NH - 40:.0f}" style="stroke:#C98F00;stroke-width:6"/>'
    f'<line id="f15-ch" x1="{nx + NW + 40:.0f}" y1="{base_y}" x2="{nx + NW + 40:.0f}" y2="{base_y - NH:.0f}" style="stroke:#C98F00;stroke-width:6"/>'
    "</svg>"
)
scenes["e6-nido"] = (15.5, [
    dict(id="f14", start=0, dur=6.6, photo=s14, shade_top=True, over=[
        block("f14", 1, 'Los nidos<br/>más <span class="acc">grandes</span>', top=300, cls="title"),
        block("f14", 2, "de Norteamérica", top=490, cls="kick"),
    ], anim=[
        # cámara con intención: del árbol al nido, que llega cuando se nombra
        cam("f14", 0, 6.6, 1.0, 1.16),
        rise("#f14-t1", word("nidos", E6) - 0.15),
        rise("#f14-t2", word("Norteamérica", E6) - 0.1),
    ]),
    dict(id="f15", start=6.6, dur=3.5, paper=True, vig=False, shade_bot=False, over=[
        f15_svg,
        block("f15", 1, 'El nido <span style="color:#C98F00">récord</span>', top=300, cls="title ink"),
        f'<div id="f15-w" class="title ink" style="left:{nx + 20}px;top:{base_y - NH - 130:.0f}px;font-size:72px;color:#C98F00">2.9 m</div>',
        f'<div id="f15-h" class="title ink" style="left:{nx + NW + 60:.0f}px;top:{base_y - NH/2 - 110:.0f}px;font-size:72px;color:#C98F00">6 m</div>',
        f'<div id="f15-p" class="kick ink" style="left:200px;top:{base_y - S*1.7 - 90:.0f}px;font-size:30px">persona<br/>1.70 m</div>',
    ], anim=[
        # la persona da la escala; el nido crece del suelo; cada cota llega con su cifra
        cam("f15", 6.6, 3.5, 1.0, 1.03),
        rise("#f15-t1", 6.7),
        rise("#f15-person, #f15-p", 6.75, dist=14, dur=0.3),
        f'tl.from("#f15-nest",{{scaleY:0,transformOrigin:"50% 100%",duration:0.9,ease:"power3.out"}},{word("récord", E6):.3f});',
        draw_line("#f15-cw", word("tres", E6) - 0.1, NW, dur=0.4),
        rise("#f15-w", word("tres", E6), dist=16, dur=0.3),
        draw_line("#f15-ch", word("seis", E6) - 0.1, NH, dur=0.5),
        rise("#f15-h", word("seis", E6), dist=16, dur=0.3),
    ]),
    dict(id="f16", start=10.1, dur=3.5, photo=s16, shade_top=True, over=[
        block("f16", 1, '1–3 huevos', top=300, cls="title"),
        block("f16", 2, '~35 días de incubación · ambos padres', top=398, cls="kick"),
    ], anim=[
        cam("f16", 10.1, 3.5, 1.0, 1.06),
        rise("#f16-t1", word("Ambos", E6) - 0.05),
        rise("#f16-t2", word("incuban", E6) - 0.1),
    ]),
    dict(id="f17", start=13.6, dur=1.9, photo=s17, over=[
        block("f17", 1, 'Cabeza blanca:<br/><span id="f17-acc" class="acc" style="display:inline-block">~5 años</span>', top=820, width=520, cls="title"),
    ], anim=[
        # pausa de la voz: la imagen habla
        cam("f17", 13.6, 1.9, 1.0, 1.05),
        'tl.set("#f17-acc",{autoAlpha:0},0);',
        rise("#f17-t1", 13.75),
        pop("#f17-acc", 14.35),
    ]),
])

# ---------------- E7 Conservación (66-82)
E7 = 66.0
s18 = ph("s21-vuelo", mode="fitw", zoom=1.25, top=520, dx=40, sepia=True, focus=(0.5, 0.4))
s19 = ph("s16-huevos", mode="fitw", zoom=1.9, top=420, dx=-513, sepia=True, feather=4, origin=(560, 820))
s21 = dict(P["s21-vuelo"])
s21.update(sepia=False)
CRACK = [(548, 640), (520, 720), (566, 790), (528, 870), (580, 950), (556, 1010)]
crack_len = sum(((CRACK[i + 1][0] - CRACK[i][0]) ** 2 + (CRACK[i + 1][1] - CRACK[i][1]) ** 2) ** 0.5 for i in range(len(CRACK) - 1))
crack = (
    f'<svg class="leader" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    f'<path id="f19-crack" d="M' + " L".join(f"{x} {y}" for x, y in CRACK) + '" '
    'style="fill:none;stroke:#1a1208;stroke-width:6;stroke-linejoin:round"/>'
    "</svg>"
)
DDT_PILL = 'background:#F2B705;color:#14110d;padding:2px 14px 0;text-shadow:none;display:inline-block;margin-top:18px;line-height:1'
scenes["e7-conservacion"] = (16, [
    dict(id="f18", start=0, dur=4.2, photo=s18, shade_top=True, over=[
        block("f18", 1, '<span id="f18-a" style="display:block">Caza</span><span id="f18-b" style="display:block">Pérdida de hábitat</span>'
              f'<span id="f18-c" style="{DDT_PILL}">DDT</span>', top=300, cls="title"),
    ], anim=[
        # la historia se vuelve sepia: cada amenaza llega con su palabra
        cam("f18", 0, 4.2, 1.0, 1.06),
        rise("#f18-a", word("caza", E7) - 0.1),
        rise("#f18-b", word("pérdida", E7) - 0.1),
        pop("#f18-c", word("DDT", E7) - 0.05),
    ]),
    dict(id="f19", start=4.2, dur=2.5, photo=s19, shade_bot=False, over=[
        crack,
        block("f19", 1, 'Cascarones<br/><span class="acc">frágiles</span>', top=300, cls="title"),
        f'<div id="f19-n" class="note" style="left:120px;top:1640px;width:700px;font-size:24px" data-layout-ignore>Huevos reales; grieta ilustrativa</div>',
    ], anim=[
        cam("f19", 4.2, 2.5, 1.0, 1.05),
        rise("#f19-t1", word("adelgazaba", E7) - 0.1),
        rise("#f19-n", word("adelgazaba", E7) + 0.2, dist=10, dur=0.3),
        draw_line("#f19-crack", word("cascarones", E7) - 0.05, crack_len, dur=0.7),
    ]),
    dict(id="f20", start=6.7, dur=3.8, paper=True, vig=False, shade_bot=False, raw_under='<div class="paper-sepia"></div>', over=[
        f'<div id="f20-n" class="big" style="left:120px;top:520px;font-size:340px;color:#7A2E1A">417</div>',
        block("f20", 1, 'parejas', top=860, cls="title ink"),
        block("f20", 2, '1963 · Estados Unidos continental', top=970, cls="kick ink", extra="font-size:36px"),
        block("f20", 3, 'Fuente: USFWS', top=1030, cls="note ink", extra="font-size:28px"),
    ], anim=[
        # el año primero; pausa; la cifra cae con peso
        cam("f20", 6.7, 3.8, 1.0, 1.03),
        rise("#f20-t2", 6.85, dist=16, dur=0.35),
        pop("#f20-n", word("cuatrocientas", E7) - 0.05, dur=0.5),
        rise("#f20-t1", word("parejas", E7) - 0.1),
        rise("#f20-t3", word("parejas", E7) + 0.2, dist=10, dur=0.3),
    ]),
    dict(id="f21", start=10.5, dur=5.5, photo=s21, shade_top=True, over=[
        block("f21", 1, '<span id="f21-a" style="display:block">1972 · DDT prohibido</span>'
              '<span id="f21-b" style="display:block">2007 · fuera de peligro</span>', top=300, cls="kick", extra="font-size:40px"),
        f'<div id="f21-n" class="big" style="left:120px;top:420px;font-size:210px">417</div>',
        block("f21", 2, 'parejas hoy', top=610, cls="title"),
        block("f21", 3, 'USFWS, 2020 (datos 2018–2019)', top=710, cls="note", extra="font-size:28px"),
    ], anim=[
        # vuelve el color; los hitos llegan con sus palabras y la cifra sube de 417 a 71,400
        cam("f21", 10.5, 5.5, 1.0, 1.07),
        rise("#f21-a", word("prohibir", E7) - 0.1),
        rise("#f21-b", word("protegerla", E7) - 0.1),
        rise("#f21-n, #f21-t2", word("hoy", E7) - 0.25),
        counter("#f21-n", word("hoy", E7) - 0.1, 417, 71400, 1.4),
        rise("#f21-t3", word("hoy", E7) + 0.2, dist=10, dur=0.3),
    ]),
], ".paper-sepia{position:absolute;inset:0;background:#d9c7a3;mix-blend-mode:multiply}")

# ---------------- E8 Cierre (82-93)
E8 = 82.0
s22 = ph("s22-vuelo", mode="fitw", zoom=1.05, top=560, dx=-20, edge="top", feather=22, focus=(0.55, 0.4))
s23 = ph("s23-paisaje", pos=(0.5, 0.5), focus=(0.45, 0.6))
scenes["e8-cierre"] = (11, [
    dict(id="f22", start=0, dur=3.1, photo=s22, shade_bot=False, anim=[
        # sin texto: la imagen respira mientras la voz dice "más que un símbolo"
        cam("f22", 0, 3.1, 1.0, 1.06),
    ]),
    dict(id="f23", start=3.1, dur=7.9, photo=s23, shade_top=True, over=[
        block("f23", 1, '<span id="f23-a" style="display:block">Protejamos</span><span id="f23-b" style="display:block">la vida</span>'
              '<span id="f23-c" class="acc" style="display:block">silvestre.</span>', top=300, cls="title xl"),
        f'<div id="f23-cred" class="note" style="left:120px;top:1700px;width:760px;font-size:22px" data-layout-ignore>'
        f"Imágenes: USFWS, NPS y autores de Wikimedia Commons (CC BY / CC BY-SA). Créditos completos en la descripción.</div>",
    ], anim=[
        # llegada: la cámara se aleja y el águila se vuelve pequeña sobre el paisaje
        cam("f23", 3.1, 7.9, 1.12, 1.0),
        rise("#f23-a", word("protegemos", E8) - 0.05),
        rise("#f23-b", word("vida", E8) - 0.1),
        pop("#f23-c", word("silvestre", E8) - 0.05, dur=0.5),
        rise("#f23-cred", word("volar", E8) + 0.6, dist=10, dur=0.4),
    ]),
])

# ---------------- E9 Despedida (93-100): invitación a seguir y compartir; termina con aire
E9 = 93.0



s24 = dict(P["s08-ojos"])
s24.update(top=560, feather=10)
ICON_FOLLOW = ('<svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true"><path d="M12 5v14M5 12h14" '
               'stroke="currentColor" stroke-width="3.2" stroke-linecap="round" fill="none"/></svg>')
ICON_SHARE = ('<svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true"><path d="M14 5l7 6.5-7 6.5v-4'
              'c-5 0-8.5 1.6-11 5 1-5.2 4-9.8 11-10.6z" fill="currentColor"/></svg>')
scenes["e9-final"] = (7, [
    dict(id="f24", start=0, dur=7, photo=s24, shade_top=True, over=[
        block("f24", 1, '<span id="f24-a" style="display:block">Sígueme</span>'
              '<span id="f24-b" class="acc" style="display:block">para más</span>', top=300, cls="title xl"),
        f'<div id="f24-p1" class="pill" style="left:120px;top:604px;background:#F2B705;color:#1F1A14">{ICON_FOLLOW}Seguir</div>',
        f'<div id="f24-p2" class="pill" style="left:420px;top:604px;background:#fff;color:#1F1A14">{ICON_SHARE}Compartir</div>',
        '<div id="f24-fade" class="dim"></div>',
    ], anim=[
        # la cámara sigue entrando hacia la mirada; cada botón llega con su palabra; al final, aire y fundido
        cam("f24", 0, 7, 1.0, 1.08, exit=False),
        rise("#f24-a", word_after("sígueme", E9, E9) - 0.1),
        rise("#f24-b", word_after("para", E9, E9) - 0.05),
        pop("#f24-p1", word_after("más", E9, E9) - 0.1),
        pop("#f24-p2", word_after("comparte", E9, E9) - 0.05),
        'tl.to("#f24-fade",{opacity:1,duration:1.3,ease:"power1.in"},5.7);',
    ]),
], ".pill{position:absolute;display:flex;align-items:center;gap:12px;height:96px;padding:0 34px 0 26px;"
   "border-radius:48px;font-family:'Inter',sans-serif;font-weight:800;font-size:40px;"
   "box-shadow:0 6px 24px rgba(0,0,0,.35)}")

ids = {
    "e1-gancho": "e1", "e2-identidad": "e2", "e3-anatomia": "e3", "e4-habitat": "e4",
    "e5-caza": "e5", "e6-nido": "e6", "e7-conservacion": "e7", "e8-cierre": "e8", "e9-final": "e9",
}
write_scenes(scenes, ids)
