"""Todos los sonidos, hechos en local y gratis.   python arte/sonidos.py carpeta_voces_piper web/son [voces: solo las voces]
Las voces dicen el nombre del equipo en cada golpe. Salen de Piper: libritts-high, hablante 343 (CC BY 4.0), y john (dominio público) y se afinan y acortan aquí."""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; rng = np.random.default_rng(3); SAL = Path(sys.argv[2]); SAL.mkdir(exist_ok=True)
t_ = lambda d: np.arange(int(d * SR)) / SR
def filtro(x, tipo, *f): return sosfilt(butter(2, f if len(f) > 1 else f[0], tipo, fs=SR, output="sos"), x)
def guarda(n, x, pico=.9, k="160k"):
    x = np.asarray(x); x = x / np.abs(x).max() * pico; x = x if x.ndim == 2 else x[:, None]; b = (x * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "-b:a", k, str(SAL / f"{n}.mp3")], input=b, check=True); print(n, round(len(x) / SR, 2), "s")

def ola(x, r, L=900):
    """cambia la duración sin tocar el tono (r > 1: más corto), casando la forma de onda"""
    H = L // 2; n = int(len(x) / r); o = np.zeros(n + L); w = np.zeros(n + L); v = np.hanning(L); p = 0; x = np.pad(x, (L, 2 * L)); q = L
    while p < n:
        c = int(p * r) + L
        if p: ref = x[q + H:q + H + H]; S = range(max(0, c - 260), min(len(x) - L - 1, c + 260), 4); c = max(S, key=lambda s: float(ref @ x[s:s + H]))
        o[p:p + L] += x[c:c + L] * v; w[p:p + L] += v; q = c; p += H
    return (o / np.maximum(w, .05))[:n]
def voz(texto, r, dur, quien, ritmo, fuerza=1.5, modelo="en_US-libritts-high"):
    from piper import PiperVoice, SynthesisConfig
    v = PiperVoice.load(str(Path(sys.argv[1]) / f"{modelo}.onnx")); x = np.concatenate([c.audio_float_array for c in v.synthesize(texto, SynthesisConfig(speaker_id=quien, length_scale=ritmo, noise_scale=.4, noise_w_scale=.3))]); sr = v.config.sample_rate
    e = np.sqrt(np.convolve(x ** 2, np.ones(220) / 220, "same")); i = np.where(e > e.max() * .02)[0]; x = x[max(0, i[0] - 100):i[-1] + 200]
    y = np.interp(np.arange(0, len(x), sr * r / SR), np.arange(len(x)), x); y = ola(y, len(y) / SR / dur) if len(y) / SR > dur * 1.03 else y
    y = np.tanh(y / np.abs(y).max() * fuerza); n = int(.018 * SR); y[-n:] *= np.linspace(1, 0, n); return y

def golpe(f0, d=.16): t = t_(d); return np.sin(2 * np.pi * (f0 * t + 60 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .045) + .5 * filtro(rng.normal(0, 1, len(t)), "low", 1800) * np.exp(-t / .012)
def nota(m, d, tipo="metal", v=1.0):
    f = 440 * 2 ** ((m - 69) / 12); t = t_(d + .25); e = np.minimum(1, t / .012) * np.where(t < d, 1 - .35 * np.minimum(1, t / .15), .65 * np.exp(-(t - d) / .07)); vib = 1 + .004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .25); p = 2 * np.pi * np.cumsum(f * vib) / SR
    if tipo == "metal": x = sum(np.sin(k * p + .1 * k) / k ** 1.05 * np.exp(-(k - 1) * .11 / (.35 + np.minimum(1, t / .05))) for k in range(1, 14))
    elif tipo == "campana": x = np.sin(p) * np.exp(-t / .35) + .5 * np.sin(2.76 * p) * np.exp(-t / .12) + .25 * np.sin(5.4 * p) * np.exp(-t / .05); e = np.minimum(1, t / .002)
    elif tipo == "punteo": x = sum(np.sin(k * p) / k * np.exp(-t * (4 + 2.2 * k)) for k in range(1, 9)); e = np.minimum(1, t / .002)
    else: x = sum(np.sin(k * p) / k ** 1.6 for k in (1, 2, 3, 4)) * np.exp(-t / (d * 1.4)); e = np.minimum(1, t / .006) * np.exp(-np.maximum(0, t - d) / .03)
    return x * e * v
def pon(x, s, t):
    i = int(t * SR); n = min(len(s), len(x) - i)
    if n > 0: x[i:i + n] += s[:n]
def eco(x, d=.5, m=.16): h = rng.normal(0, 1, (int(d * SR), 2)) * np.exp(-t_(d) / (d / 5))[:, None]; h /= np.sqrt((h ** 2).sum(0)); x = np.stack([x, x], 1) if x.ndim == 1 else x; return x + m * np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)

def musica():
    """bucle alegre de 16 compases a 126, suave, para ir por debajo de las voces"""
    b = 60 / 126; C = [60, 67, 69, 65, 60, 67, 65, 67]; L = len(C) * 2 * 4 * b / 2; n = int(round(L * 2 * SR)) // 2 * 2; x = np.zeros((n + SR, 2)); may = {69: (0, 3, 7)}; M = [0, 4, 7, 9, 7, 4, 2, 4, 7, 9, 12, 9, 7, 4, 2, 0]
    for c in range(16):
        r = C[c % 8]; T = c * 4 * b * .5 * 2 * .5 * 2 / 1; T = c * 4 * b; ac = may.get(r, (0, 4, 7))
        for q in range(4): s = nota(r - 24 + (7 if q == 2 else 0), b * .55, "bajo", .8); pon(x[:, 0], s, T + q * b); pon(x[:, 1], s, T + q * b)
        for q in range(4):
            for a in ac: s = nota(r + a, .12, "punteo", .2); pon(x[:, 0], s * .8, T + (q + .5) * b); pon(x[:, 1], s, T + (q + .5) * b)
        for q in range(8):
            if (q * 5 + c * 3) % 8 < 5: m = 72 + M[(q + c * 3) % 16]; m += {5: 0}.get(0, 0); s = nota(m, .2, "campana", .17); pon(x[:, 0], s, T + q * b / 2); pon(x[:, 1], s * .6, T + q * b / 2)
        for q in range(4):
            k = golpe(52, .2) * (.55 if q % 2 == 0 else 0); pon(x[:, 0], k, T + q * b); pon(x[:, 1], k, T + q * b)
            if q % 2: z = filtro(rng.normal(0, 1, int(.11 * SR)), "band", 900, 6000) * np.exp(-t_(.11) / .03) * .3; pon(x[:, 0], z, T + q * b); pon(x[:, 1], z, T + q * b)
            for h in (0, .5): z = filtro(rng.normal(0, 1, int(.04 * SR)), "high", 7000) * np.exp(-t_(.04) / .009) * (.1 + .07 * (h > 0)); pon(x[:, 1], z, T + (q + h) * b); pon(x[:, 0], z * .5, T + (q + h) * b)
    L = int(16 * 4 * b * SR); y = x[:L].copy() if L <= len(x) else np.pad(x, ((0, L - len(x)), (0, 0))); return eco(y, .4, .1)

def fanfarria(base, arriba):
    x = np.zeros(int(2.3 * SR)); S = [(0, 0), (.11, 4), (.22, 7)] if arriba else [(0, 0), (.11, 5), (.22, 7)]
    for t, s in S:
        for a in (0, -5): pon(x, nota(base + s + a, .09, "metal", .55), t)
    for a in (-12, 0, 4, 7, 12): pon(x, nota(base + a + (5 if not arriba else 0), .85, "metal", .5), .34)
    for i in range(9): pon(x, nota(base + 24 + [0, 4, 7, 12][i % 4] + 12 * (i // 4 % 2), .2, "campana", .28), .36 + i * .055)
    pon(x, golpe(60, .3) * 1.6, .34); z = filtro(rng.normal(0, 1, int(1.1 * SR)), "high", 5000) * np.exp(-t_(1.1) / .3) * .35; pon(x, z, .34); return eco(x, .7, .2)
def soplo(d=.28, a=500, b=3200): t = t_(d); r = rng.normal(0, 1, len(t)); u = t / d; lo = filtro(r, "band", a, a * 2.2); hi = filtro(r, "band", b * .5, b); return (lo * (1 - u) + hi * u) * np.sin(np.pi * u) ** 1.4
def sube(base):
    x = np.zeros(int(1.0 * SR))
    for i, s in enumerate((0, 4, 7, 12, 16, 19)): pon(x, nota(base + s, .1, "metal", .5), i * .05); pon(x, nota(base + 12 + s, .2, "campana", .4), i * .05)
    pon(x, golpe(55, .4) * 1.8, .25); return eco(x, .5, .2)

if __name__ == "__main__":
    for i, r in enumerate((1.1, 1.15, 1.06)): guarda(f"chica{i}", voz("Girl!", r, .3, 343, 1.2), .85)      # r: cuánto sube o baja el tono
    for i, r in enumerate((.9, .95, .86)): guarda(f"chico{i}", voz("Boy!", r, .32, None, 1.15, modelo="en_US-john-medium"), .85)
    if "voces" in sys.argv: sys.exit()
    guarda("golpe", golpe(95) + .25 * np.pad(soplo(.1, 1500, 5000), (0, int(.16 * SR) - int(.1 * SR)))); guarda("soplo", soplo()); guarda("super", sube(60)); guarda("mega", sube(64)); guarda("ultra", sube(69))
    guarda("gana_chica", fanfarria(72, True)); guarda("gana_chico", fanfarria(67, False)); guarda("musica", musica(), .8, "112k")
