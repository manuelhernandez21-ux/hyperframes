#!/usr/bin/env python3
"""Música original del documental «Apolo 11»: piano en arpegio, cuerdas, corno y pulso de pizzicato.

100 BPM, de Re menor (misterio) a Fa mayor (la caminata y el cierre). Se escribe como MIDI y la
interpreta FluidSynth con FluidR3_GM (licencia MIT). Las secciones siguen los cortes (segundos absolutos).
Uso: python3 tools/make_music_space.py   (escribe video/assets/audio/musica.wav)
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
TPB, SPB = 480, 0.6
E = SPB / 2  # corchea

# (inicio, fin, acordes, intensidad 0-1, capas); cada tramo reparte sus acordes entre dos cortes
SECTIONS = [
    (0.0, 5.9, ["Dm", "Bb"], 0.45, "piano pad"),                       # gancho
    (5.9, 9.0, ["F"], 0.75, "piano pad low timp"),                     # despegue
    (9.0, 16.4, ["C", "Dm", "Bb"], 0.60, "piano pad low"),             # alunizaje
    (16.4, 23.0, ["Dm", "Am"], 0.45, "pizz pad"),                      # la computadora
    (23.0, 31.0, ["Dm", "Am", "Bb"], 0.55, "pizz piano pad"),          # memoria tejida
    (31.0, 38.0, ["F", "C", "Bb"], 0.85, "piano pad low horn timp"),   # caminata: clímax
    (38.0, 43.2, ["Dm", "C"], 0.70, "piano pad low"),                  # muestras
    (43.2, 47.9, ["Bb", "C"], 0.50, "piano pad"),                      # remate
    (47.9, 52.6, ["Bb", "C"], 0.70, "pad low horn"),                   # frase final
    (52.6, END, ["F"], 0.80, "piano pad low horn timp"),               # pantalla final
]
CHORDS = {"Dm": (38, [62, 65, 69]), "Bb": (34, [62, 65, 70]), "F": (41, [60, 65, 69]),
          "C": (36, [60, 64, 67]), "Am": (33, [60, 64, 69])}
MELODY = {"F": 72, "C": 67, "Bb": 74, "Dm": 69, "Am": 64}
# nombre: (canal, programa GM, volumen)
CH = {"piano": (0, 0, 118), "pad": (1, 48, 54), "low": (2, 43, 58), "horn": (3, 60, 50),
      "pizz": (4, 45, 92), "timp": (5, 47, 84)}
notes = []


def n(ch, t, d, p, v):
    notes.append((ch, t, d, p, max(1, min(127, int(v)))))


for a, b, prog, power, layers in SECTIONS:
    step = (b - a) / len(prog)
    for k, name in enumerate(prog):
        t0, (bass, tri) = a + k * step, CHORDS[name]
        layer = layers.split()
        for p in [bass + 12, *tri]:
            n("pad", t0, step * 1.02, p, 40 + 45 * power)
        if "low" in layer:
            n("low", t0, step, bass, 50 + 45 * power)
        if "horn" in layer:
            n("horn", t0, step * 0.97, MELODY[name] - 12, 45 + 45 * power)
        if "timp" in layer and k == 0:
            n("timp", t0, 1.5, bass + 12 if bass < 38 else bass, 60 + 45 * power)
        shape = [bass + 12, tri[0], tri[1], tri[2], tri[0] + 12, tri[2], tri[1], tri[0]]
        final = b == END
        count = 8 if final else int(step / E + 0.01)  # al final, un solo arpegio que queda sonando
        for i in range(count):
            if "piano" in layer:
                n("piano", t0 + i * E, END - t0 - i * E if final else E * 1.8, shape[i % 8],
                  38 + 42 * power + (10 if i % 8 == 0 else 0))
            if "pizz" in layer:
                n("pizz", t0 + i * E, E * 0.8, shape[(i * 3) % 8], 50 + 40 * power + (12 if i % 4 == 0 else 0))

mid = mido.MidiFile(ticks_per_beat=TPB)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(60 / SPB), time=0))
mid.tracks.append(meta)


def tick(s):
    return int(round(s / SPB * TPB))


for name, (c, prog, vol) in CH.items():
    ev = [(0, 0, mido.Message("program_change", channel=c, program=prog)),
          (0, 0, mido.Message("control_change", channel=c, control=7, value=vol)),
          (0, 0, mido.Message("control_change", channel=c, control=91, value=70))]
    for ch, t0, d, p, v in notes:
        if ch == name:
            ev.append((tick(t0), 2, mido.Message("note_on", channel=c, note=p, velocity=v)))
            ev.append((max(tick(t0) + 1, tick(min(END, t0 + d)) - 1), 1, mido.Message("note_off", channel=c, note=p)))
    ev.sort(key=lambda e: e[:2])
    tr, last = mido.MidiTrack(), 0
    for tk, _, msg in ev:
        tr.append(msg.copy(time=tk - last))
        last = tk
    mid.tracks.append(tr)

os.makedirs(OUT, exist_ok=True)
mpath, raw = os.path.join(OUT, "musica.mid"), os.path.join(OUT, "musica-raw.wav")
mid.save(mpath)
subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "48000", "-o", "synth.reverb.room-size=0.8",
                "-o", "synth.reverb.level=0.6", "-F", raw, SF2, mpath], check=True)
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af",
                f"apad,atrim=0:{END},loudnorm=I=-20:TP=-2:LRA=14", "-ar", "48000", os.path.join(OUT, "musica.wav")], check=True)
os.remove(raw)
print("musica.wav", len(notes), "notas,", f"{END:.1f}s")
