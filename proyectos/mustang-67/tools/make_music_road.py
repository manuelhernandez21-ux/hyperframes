#!/usr/bin/env python3
"""Música original «de carretera» estilo años 60 para el documental del Mustang '67.

Batería, bajo eléctrico con patrón boogie, guitarra limpia con trémolo y órgano, en La mayor
a 120 BPM. Se escribe como MIDI y la interpreta FluidSynth con FluidR3_GM (licencia MIT).
Las secciones siguen los cortes de la película (segundos absolutos).

Uso: python3 tools/make_music_road.py   (escribe video/assets/audio/musica.wav)
"""
import os
import re
import subprocess

import mido

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")
html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
END = float(re.search(r'data-composition-id="main"[^>]*?data-duration="([\d.]+)"', html, re.S).group(1))
OUT = os.path.join(ROOT, "assets", "audio")
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
BPM, TPB = 120, 480
SPB = 60 / BPM
BAR = 4 * SPB  # 2 s

# cortes de escena (gen_scenes.py: T)
E2, E3, E4, E5, E6, E7, E8, E9 = 7.0, 17.4, 23.8, 37.3, 45.3, 53.8, 62.1, 66.1

# canal: (programa GM, volumen)
CH = {"bass": (0, 33, 100), "gtr": (1, 27, 84), "trem": (2, 27, 78), "organ": (3, 16, 62), "drums": (9, 0, 104)}
notes = []  # (canal, inicio s, dur s, nota, vel)


def n(ch, t, d, p, v):
    if t < END:
        notes.append((ch, t, d, p, max(1, min(127, int(v)))))


ROOT_NOTE = {"A": 45, "D": 50, "E": 52}  # bajo (A2, D3, E3)
TRIAD = {"A": [57, 61, 64], "D": [57, 62, 66], "E": [56, 59, 64]}
PROG = ["A", "A", "D", "A", "E", "D", "A", "E"]  # 8 compases que se repiten


def chord_at(bar):
    return PROG[bar % len(PROG)]


def section(t):
    if t < E2:
        return "intro"
    if t < E3:
        return "past"
    if t < E8:
        return "drive"
    if t < E9:
        return "break"
    return "end"


BOOGIE = [0, 4, 7, 9, 10, 9, 7, 4]  # raíz, 3ª, 5ª, 6ª, 7ªm... clásico de los 60

nbars = int(END / BAR) + 1
for b in range(nbars):
    t0 = b * BAR
    c = chord_at(b)
    r = ROOT_NOTE[c]
    sec = section(t0 + 0.01)
    lift = 1.0 if t0 < E5 else 1.08  # un poco más de empuje en la segunda mitad
    if sec == "intro":
        # guitarra con trémolo (corcheas repetidas) + bombo en 1 y charles
        for i in range(8):
            n("trem", t0 + i * SPB / 2, SPB / 2 * 0.9, TRIAD[c][i % 3] + 12 * (i % 2 == 0), 64 + 6 * (b % 2))
        for k in range(4):
            if k in (0, 2):
                n("drums", t0 + k * SPB, 0.2, 36, 90)
            n("drums", t0 + k * SPB, 0.1, 42, 52)
            n("drums", t0 + k * SPB + SPB / 2, 0.1, 42, 40)
        if b >= 2:
            for i, s in enumerate(BOOGIE[::2]):
                n("bass", t0 + i * SPB, SPB * 0.9, r + s, 84)
    elif sec == "past":
        # pasado: más suave, órgano y bajo en negras, aro de caja y charles
        for p in TRIAD[c]:
            n("organ", t0, BAR * 0.98, p, 54)
        for i in range(4):
            n("bass", t0 + i * SPB, SPB * 0.85, r + (0 if i % 2 == 0 else 7), 76)
            n("drums", t0 + i * SPB, 0.1, 42, 46)
            if i in (1, 3):
                n("drums", t0 + i * SPB, 0.1, 37, 60)
    elif sec == "drive":
        # groove completo: bombo 1 y 3, caja 2 y 4, charles en corcheas, bajo boogie, guitarra en 2 y 4
        for k in range(4):
            if k in (0, 2):
                n("drums", t0 + k * SPB, 0.2, 36, 100 * lift)
            if k == 2:
                n("drums", t0 + k * SPB + SPB / 2, 0.2, 36, 78 * lift)
            if k in (1, 3):
                n("drums", t0 + k * SPB, 0.2, 38, 96 * lift)
                for p in TRIAD[c]:
                    n("gtr", t0 + k * SPB, SPB * 0.45, p, 80 * lift)
            n("drums", t0 + k * SPB, 0.1, 42, 62)
            n("drums", t0 + k * SPB + SPB / 2, 0.1, 42, 48)
        for i, s in enumerate(BOOGIE):
            n("bass", t0 + i * SPB / 2, SPB / 2 * 0.9, r + s, 92 * lift)
        for p in TRIAD[c]:
            n("organ", t0, BAR * 0.98, p - 12, 46)
        if b % 8 == 7:  # redoble de toms al final de cada vuelta
            for i, tom in enumerate([50, 48, 47, 45]):
                n("drums", t0 + 3 * SPB + i * SPB / 4, 0.12, tom, 84)

# cortes de capítulo: platillo y la guitarra con trémolo vuelve en los momentos fuertes
for t in (E3, E4, E5, E6, E7):
    n("drums", t, 1.6, 49, 92)
for t0, t1 in ((E6, E6 + 4 * BAR / 2), (E7, E8 - 0.2)):
    t = t0
    i = 0
    while t < t1:
        c = chord_at(int(t / BAR))
        n("trem", t, SPB / 2 * 0.9, TRIAD[c][i % 3] + 12, 58)
        t += SPB / 2
        i += 1

# pausa antes del cierre: acorde sostenido y platillo suave que crece
for p in [45, 57, 61, 64]:
    n("organ", E8, E9 - E8, p, 48)
n("bass", E8, E9 - E8, 45, 60)
for i in range(12):
    n("drums", E9 - 1.2 + i * 0.1, 0.1, 51, 30 + i * 6)
# final: golpe en La con platillo, todo suena hasta el fundido
n("drums", E9, 2.5, 49, 104)
n("drums", E9, 0.3, 36, 110)
for p in [45, 57, 61, 64, 69]:
    n("gtr", E9, END - E9, p, 86)
    n("organ", E9, END - E9, p, 58)
n("bass", E9, END - E9, 33, 92)

# ----------------------------------------------------------------- MIDI
mid = mido.MidiFile(ticks_per_beat=TPB)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
mid.tracks.append(meta)
tick = lambda s: int(round(s / SPB * TPB))  # noqa: E731
for name, (c, prog, vol) in CH.items():
    ev = [(0, mido.Message("control_change", channel=c, control=7, value=vol)),
          (0, mido.Message("control_change", channel=c, control=91, value=40))]
    if c != 9:
        ev.insert(0, (0, mido.Message("program_change", channel=c, program=prog)))
    for ch, t0, d, p, v in notes:
        if ch != name:
            continue
        t1 = min(END, t0 + d)
        ev.append((tick(t0), mido.Message("note_on", channel=c, note=p, velocity=v)))
        ev.append((max(tick(t0) + 1, tick(t1) - 1), mido.Message("note_off", channel=c, note=p, velocity=0)))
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
subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "48000", "-o", "synth.reverb.room-size=0.5",
                "-o", "synth.reverb.level=0.4", "-F", raw, SF2, mpath], check=True)
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af",
                f"atrim=0:{END},loudnorm=I=-20:TP=-2:LRA=14", "-ar", "48000", os.path.join(OUT, "musica.wav")], check=True)
os.remove(raw)
print("musica.wav", len(notes), "notas,", f"{END:.1f}s")
