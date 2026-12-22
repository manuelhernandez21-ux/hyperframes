#!/usr/bin/env python3
"""Música original del documental, escrita como MIDI e interpretada con FluidSynth y el
soundfont FluidR3_GM (licencia MIT). Cada sección sigue el arco del guion, en segundos de la película.

Uso: python tools/make_music.py   (necesita mido y fluidsynth; escribe video/assets/audio/musica.wav)
"""
import os
import re
import subprocess

import mido

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")


def film_end(default):
    """Duración de la película: data-duration del #root de video/index.html (así todo sigue al montaje)."""
    try:
        html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        return float(re.search(r'data-composition-id="main"[^>]*?data-duration="([\d.]+)"', html, re.S).group(1))
    except (OSError, AttributeError):
        return default


END = film_end(100.0)
OUT = os.path.join(ROOT, "assets", "audio")
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
BPM, TPB = 72, 480
SPB = 60 / BPM  # segundos por pulso


def tick(s):
    return int(round(s / SPB * TPB))


# canal: (programa GM, volumen CC7)
CH = {
    "pad": (48, 92),     # String Ensemble 1
    "bass": (43, 96),    # Contrabass
    "harp": (46, 84),    # Harp
    "horn": (60, 88),    # French Horn
    "timp": (47, 100),   # Timpani
    "vln": (49, 70),     # String Ensemble 2 (violines agudos, lentos)
    "cello": (42, 98),   # Cello solo
    "piano": (0, 80),    # Piano
    "choir": (52, 64),   # Choir Aahs
}
CHN = {k: i if i < 9 else i + 1 for i, k in enumerate(CH)}  # se salta el canal 10 (percusión)
notes = []  # (canal, inicio, dur, nota, velocidad)
expr = {k: [] for k in CH}  # envolventes de expresión (CC11): [(segundo, valor)]

CHORDS = {
    "Dm": (38, [50, 57, 62, 65]), "Bb": (34, [50, 58, 62, 65]), "F": (41, [48, 57, 60, 65]),
    "C": (36, [48, 55, 60, 64]), "Gm": (43, [50, 55, 58, 62]), "A": (45, [49, 57, 61, 64]),
    "D": (38, [50, 57, 62, 66]), "G": (43, [50, 55, 59, 62]), "Csus": (36, [48, 53, 60, 65]),
}


def n(ch, t, d, p, v):
    notes.append((ch, t, d, p, max(1, min(127, int(v)))))


def chord(t, d, name, v=60, bass=True, pad=True):
    b, pd = CHORDS[name]
    if bass:
        n("bass", t, d, b, v + 6)
    if pad:
        for p in pd:
            n("pad", t, d, p, v)


def arpeggio(t, d, name, step, v=50, up=12):
    _, pd = CHORDS[name]
    seq = [pd[0] + up, pd[1] + up, pd[2] + up, pd[3] + up, pd[2] + up, pd[1] + up]
    i, x = 0, t
    while x < t + d - 0.05:
        n("harp", x, step * 2.2, seq[i % len(seq)], v + (6 if i % 6 == 0 else 0))
        i += 1
        x += step


def ostinato(t, d, name, step, v=58):
    b, _ = CHORDS[name]
    i, x = 0, t
    while x < t + d - 0.05:
        n("cello", x, step * 0.9, b + 12 + (7 if i % 2 else 0), v + (10 if i % 4 == 0 else 0))
        i += 1
        x += step


def roll(t, d, p, v0, v1):
    k, x = 0, t
    steps = max(1, int(d / 0.07))
    while x < t + d:
        n("timp", x, 0.08, p, v0 + (v1 - v0) * k / steps)
        k += 1
        x += 0.07


def ramp(ch, pts):
    expr[ch].extend(pts)


def prog(t0, names, each, **kw):
    for i, c in enumerate(names):
        chord(t0 + i * each, each, c, **kw)
    return t0 + len(names) * each


# ================= EDITA DESDE AQUÍ: una sección por acto del guion, en segundos de la película.
# Abajo, la partitura del águila calva como ejemplo (re menor -> re mayor).
# ---- 1. Gancho (0-6): acorde grave de cuerdas, violines suspendidos, redoble que crece hacia el corte
chord(0, 6, "Dm", v=58)
n("vln", 0.8, 5.2, 69, 50)
roll(4.3, 1.7, 38, 30, 84)
ramp("pad", [(0, 70), (5.8, 110), (6.0, 96)])
ramp("vln", [(0, 40), (5.9, 100)])

# ---- 2. Identidad y anatomía (6-29): asombro; arpa sobre i-VI-III-VII
t = 6.0
for rep in range(2):
    for c in ["Dm", "Bb", "F", "C"]:
        chord(t, 2.75, c, v=52)
        arpeggio(t, 2.75, c, SPB / 2, v=46)
        t += 2.75
for c in ["Dm", "Bb", "F"]:
    chord(t, 2.0, c, v=56)
    arpeggio(t, 2.0, c, SPB / 2, v=50)
    t += 2.0
chord(t, 29.0 - t, "C", v=58)  # 28 -> 29
arpeggio(t, 29.0 - t, "C", SPB / 2, v=52)
n("timp", 6.0, 0.5, 38, 70)
n("timp", 17.0, 0.5, 38, 64)
ramp("pad", [(6.2, 78), (16.5, 88), (17.2, 80), (28.8, 96)])

# ---- 3. Hábitat y caza (29-50.5): pulso de chelos, timbal en cada cambio, trompa
t = 29.0
seq = ["Dm", "Bb", "F", "C"] * 2 + ["Dm", "Bb"]
melody = {"Dm": [57, 62], "Bb": [65, 62], "F": [60, 57], "C": [64, 67]}
k = 0
while t < 50.4:
    c = seq[k % len(seq)]
    d = min(2.5, 50.5 - t)
    chord(t, d, c, v=58)
    ostinato(t, d, c, SPB / 2, v=56 if t < 37.5 else 64)
    n("timp", t, 0.4, CHORDS[c][0] + 12 if CHORDS[c][0] < 40 else CHORDS[c][0], 66 if t < 37.5 else 80)
    if t >= 37.5:
        m = melody[c]
        n("horn", t, d * 0.55, m[0], 70)
        n("horn", t + d * 0.55, d * 0.45, m[1], 66)
    t += d
    k += 1
ramp("cello", [(29, 70), (37.4, 84), (46, 100), (50.3, 90)])
ramp("horn", [(37.5, 70), (46.2, 104), (50.4, 80)])

# ---- 4. Nido (50.5-66): cálido, piano; la voz calla 64.1-66 y la música respira
t = 50.5
for c, d in [("F", 3.0), ("C", 3.0), ("Dm", 3.0), ("Bb", 3.0), ("F", 2.6)]:
    chord(t, d, c, v=54)
    t += d
pmel = [(50.6, 72), (51.6, 69), (52.6, 65), (53.6, 67), (54.6, 64), (55.6, 67), (56.6, 69), (57.6, 65),
        (58.6, 62), (59.6, 65), (60.6, 70), (61.6, 69), (62.6, 65), (63.4, 69)]
for s, p in pmel:
    n("piano", s, 1.4, p, 58)
    n("piano", s, 1.4, p - 12, 44)
chord(64.1, 1.9, "Csus", v=70)
n("vln", 64.1, 1.9, 72, 66)
n("choir", 64.1, 1.9, 65, 56)
ramp("pad", [(50.5, 82), (63.8, 84), (65.3, 112), (66.0, 80)])
ramp("vln", [(64.1, 60), (65.6, 110), (66.0, 60)])

# ---- 5. Declive (66-76.5): menor, escaso; chelo solo; golpe con el 417
chord(66.0, 3.5, "Dm", v=44)
chord(69.5, 3.5, "Gm", v=44)
chord(73.0, 3.5, "A", v=46)
for s, d, p in [(66.3, 1.6, 62), (67.9, 1.6, 60), (69.5, 1.7, 58), (71.2, 1.7, 57), (73.0, 1.0, 55), (74.0, 2.4, 57)]:
    n("cello", s, d, p, 66)
n("timp", 74.0, 1.2, 33, 96)
n("bass", 74.0, 2.4, 33, 90)
ramp("pad", [(66.0, 70), (73.8, 64), (74.1, 92), (76.4, 76)])
ramp("cello", [(66, 96), (76.4, 96)])

# ---- 6. Regreso (76.5-82): crescendo; vuelven el pulso y la trompa; redoble hacia el cierre
t = 76.5
for c, d in [("F", 1.4), ("C", 1.4), ("Dm", 1.4), ("Bb", 1.3)]:
    chord(t, d, c, v=64)
    ostinato(t, d, c, SPB / 2, v=66)
    t += d
for s, d, p in [(76.5, 1.4, 60), (77.9, 1.4, 64), (79.3, 1.4, 65), (80.7, 1.3, 70)]:
    n("horn", s, d, p, 78)
roll(80.2, 1.8, 38, 40, 100)
ramp("pad", [(76.5, 76), (81.9, 118)])
ramp("horn", [(76.5, 74), (81.9, 112)])
ramp("cello", [(76.5, 80), (81.9, 110)])

# ---- 7. Cierre (82-93): re mayor; tema de trompa; acorde final que se sostiene
t = 82.0
for c, d in [("D", 2.75), ("G", 2.75), ("A", 2.1), ("D", 93.0 - 89.6)]:
    chord(t, d, c, v=66)
    arpeggio(t, d, c, SPB / 2, v=52)
    t += d
for s, d, p in [(82.0, 1.4, 66), (83.4, 1.35, 69), (84.75, 1.4, 67), (86.15, 1.35, 71), (87.5, 2.1, 69), (89.6, 3.4, 74)]:
    n("horn", s, d, p, 82)
n("choir", 89.6, 3.4, 62, 60)
n("choir", 89.6, 3.4, 66, 56)
n("vln", 89.6, 3.4, 78, 56)
n("timp", 82.0, 0.8, 38, 92)
n("timp", 89.6, 1.0, 38, 84)

# ---- 8. Despedida (93-100): bajo la invitación, cuerdas y arpa suaves (D - G);
#         cuando termina la voz, el acorde final se abre y se apaga sin prisa
chord(93.0, 1.6, "D", v=50)
arpeggio(93.0, 1.6, "D", SPB / 2, v=40)
chord(94.6, 1.6, "G", v=50)
arpeggio(94.6, 1.6, "G", SPB / 2, v=40)
chord(96.2, 3.8, "D", v=58)
arpeggio(96.2, 1.7, "D", SPB / 2, v=44)
n("harp", 96.2, 3.8, 50, 52)
n("horn", 96.2, 3.8, 62, 70)
n("choir", 96.2, 3.8, 66, 50)
n("vln", 96.2, 3.8, 74, 48)
ramp("pad", [(82.0, 100), (89.4, 96), (90.2, 112), (91.2, 104), (93.0, 78), (96.0, 74), (96.6, 96), (98.0, 88), (100.0, 0)])
ramp("horn", [(82.0, 96), (91.0, 100), (93.0, 60), (96.2, 80), (98.0, 80), (100.0, 0)])
ramp("harp", [(82.0, 90), (91.0, 90), (93.0, 80), (98.0, 80), (100.0, 0)])
ramp("choir", [(89.6, 80), (91.0, 96), (93.0, 50), (96.2, 76), (98.0, 76), (100.0, 0)])
ramp("vln", [(89.6, 70), (91.0, 96), (93.0, 50), (96.2, 70), (98.0, 70), (100.0, 0)])
ramp("bass", [(0, 100), (91.0, 100), (93.0, 84), (98.0, 84), (100.0, 0)])

# ---------------------------------------------------------------- escribir MIDI
mid = mido.MidiFile(ticks_per_beat=TPB)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
mid.tracks.append(meta)
for name, (prog_no, vol) in CH.items():
    c = CHN[name]
    ev = [(0, mido.Message("program_change", channel=c, program=prog_no)),
          (0, mido.Message("control_change", channel=c, control=7, value=vol)),
          (0, mido.Message("control_change", channel=c, control=91, value=70)),  # reverb
          (0, mido.Message("control_change", channel=c, control=11, value=100))]
    pts = sorted(expr[name])
    for (s0, v0), (s1, v1) in zip(pts, pts[1:]):  # rampas lineales cada 0.1 s
        k = 0
        while s0 + k * 0.1 < s1:
            x = s0 + k * 0.1
            ev.append((tick(x), mido.Message("control_change", channel=c, control=11,
                                             value=int(v0 + (v1 - v0) * (x - s0) / (s1 - s0)))))
            k += 1
    if pts:
        ev.append((tick(pts[-1][0]), mido.Message("control_change", channel=c, control=11, value=int(pts[-1][1]))))
    for ch, t0, d, p, v in notes:
        if ch != name:
            continue
        t1 = min(END, t0 + d)
        ev.append((tick(t0), mido.Message("note_on", channel=c, note=p, velocity=v)))
        ev.append((tick(t1) - 1, mido.Message("note_off", channel=c, note=p, velocity=0)))
    ev.sort(key=lambda e: (e[0], 0 if e[1].type == "note_off" else 1))
    tr, last = mido.MidiTrack(), 0
    for tk, msg in ev:
        tr.append(msg.copy(time=max(0, tk - last)))
        last = max(last, tk)
    mid.tracks.append(tr)

os.makedirs(OUT, exist_ok=True)
mpath = os.path.join(OUT, "musica.mid")
mid.save(mpath)
raw = os.path.join(OUT, "musica-raw.wav")
subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.7", "-r", "48000", "-o", "synth.reverb.room-size=0.8",
                "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.level=0.6", "-F", raw, SF2, mpath], check=True)
# recorte exacto a END y normalización (la mezcla final la baja bajo la voz)
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af",
                f"atrim=0:{END},loudnorm=I=-20:TP=-2:LRA=14", "-ar", "48000", os.path.join(OUT, "musica.wav")], check=True)
os.remove(raw)
print("musica.wav", len(notes), "notas")
