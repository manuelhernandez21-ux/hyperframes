#!/usr/bin/env python3
"""Ambiente del documental: viento y agua sintetizados con ruido filtrado (semilla fija: siempre igual).

Viento: ruido rosa en banda 150-1400 Hz con ráfagas lentas. Agua: ruido grave modulado como oleaje,
más un chapoteo fino en agudos. Cada capa sigue una envolvente en segundos de la película.
Uso: python3 tools/make_ambience.py   (escribe video/assets/audio/viento.wav y agua.wav)
"""
import os
import re
import wave

import numpy as np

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
SR = 48000
N = int(SR * END)
t = np.arange(N) / SR
rng = np.random.default_rng(1782)  # semilla fija: el ambiente sale igual en cada render


def band(x, lo, hi):
    """Filtro pasa-banda por FFT (suave en los bordes)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) * 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def pink(n):
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X / np.sqrt(np.maximum(f, 20)), n)


def slow(freqs, phases):
    return sum(np.sin(2 * np.pi * fr * t + ph) for fr, ph in zip(freqs, phases)) / len(freqs)


def env(points):
    """Envolvente lineal por puntos (segundo, ganancia)."""
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def norm(x, peak=0.5):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def write(name, left, right):
    data = np.stack([left, right], axis=1)
    data = np.clip(data, -1, 1)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((data * 32767).astype("<i2").tobytes())


os.makedirs(OUT, exist_ok=True)

# ===== EDITA las envolventes (segundo, ganancia) según las escenas de tu película.
# ---- viento: ráfagas lentas; fuerte en vuelos y en el gancho, de fondo en lo demás
gust = 0.55 + 0.45 * slow([0.07, 0.13, 0.031], [0.3, 1.7, 2.9])
wl = band(pink(N), 150, 1400) * gust
wr = band(pink(N), 150, 1400) * (0.55 + 0.45 * slow([0.06, 0.11, 0.037], [1.1, 0.4, 2.2]))
whistle = band(pink(N), 900, 2600) * np.clip(slow([0.05, 0.09], [0.8, 2.4]), 0, 1) * 0.25
wind_env = env([(0, 0), (0.4, 1.0), (6.0, 0.8), (6.5, 0.35), (16.8, 0.35), (17.2, 0.9), (19.3, 0.5), (23.4, 0.3),
                (29.0, 0.2), (33.0, 0.35), (37.5, 0.4), (44.6, 0.6), (50.5, 0.5), (57.1, 0.2), (60.6, 0.35),
                (66.0, 0.9), (70.2, 0.6), (72.7, 0.25), (76.5, 0.6), (82.0, 0.95), (85.1, 0.8), (91.0, 0.6), (93.0, 0.45), (98.0, 0.4), (100.0, 0)])
write("viento.wav", norm(wl + whistle) * wind_env, norm(wr + whistle) * wind_env)

# ---- agua: lago y río (cerca del agua, pesca, carroña en la orilla, el robo sobre el agua)
swell = np.clip(0.5 + 0.5 * slow([0.18, 0.27, 0.11], [0.2, 1.3, 2.6]), 0, 1) ** 1.6
lap = band(rng.standard_normal(N), 80, 700) * swell
trickle_env = np.clip(slow([1.7, 2.3, 3.1], [0.5, 1.9, 0.7]), 0, 1) ** 3
trickle = band(rng.standard_normal(N), 2500, 7000) * trickle_env * 0.35
water_env = env([(0, 0), (32.6, 0), (33.4, 0.7), (37.5, 0.8), (41.6, 0.9), (44.6, 0.7), (50.0, 0.6), (50.8, 0), (100.0, 0)])
ll = norm(lap + trickle) * water_env
rr = norm(np.roll(lap, 2400) + np.roll(trickle, 1200)) * water_env
write("agua.wav", ll, rr)
print("viento.wav agua.wav")
