# Música de fondo propia (sin derechos): bajo punteado, almohadilla y viento, en bucle de 32 s
import numpy as np, wave, sys
R = 32000; BPM = 90; b = 60 / BPM; N = int(R * b * 48); x = np.zeros(N); rg = np.random.default_rng(3)
def pon(t, s): i = (int(t * R) + np.arange(len(s))) % N; np.add.at(x, i, s)
def nota(f, d, v, dec=5., arm=(1, .5, .25, .12)):
    t = np.arange(int(R * d)) / R; return v * np.exp(-dec * t) * np.minimum(1, t * 200) * sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(arm))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
AC = [(45, 0, 3, 7), (41, 0, 4, 7), (38, 0, 3, 7), (40, 0, 4, 7)]
for c in range(12):
    r, *iv = AC[c % 4]; t0 = c * 4 * b
    for k, (p, n) in enumerate([(0, 0), (1.5, 0), (2, 7), (3, 12 if c % 2 else 10)]): pon(t0 + p * b, nota(hz(r + n), .7, .30))
    for k in range(8):
        if (k + c) % 3 != 1: pon(t0 + (k * .5 + .02) * b, nota(hz(r + 24 + iv[k % 3]), .35, .07, 11))
    for n in iv:
        t = np.arange(int(R * 4.6 * b)) / R; e = np.sin(np.pi * t / t[-1]) ** .8; f = hz(r + 12 + n); pon(t0, .035 * e * (np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t)))
    for k in range(4):
        t = np.arange(int(R * .05)) / R; pon(t0 + (k + .5) * b, .05 * rg.standard_normal(len(t)) * np.exp(-90 * t))
        if k % 2 == 0: t = np.arange(int(R * .2)) / R; pon(t0 + k * b, .3 * np.exp(-16 * t) * np.sin(2 * np.pi * (52 * t + 3 * (1 - np.exp(-30 * t)))))
F = np.fft.rfft(rg.standard_normal(N)); fr = np.fft.rfftfreq(N, 1 / R); w = np.fft.irfft(F * np.exp(-((fr - 380) / 260) ** 2), N); x += .035 * w / w.std() * (.6 + .4 * np.sin(2 * np.pi * 3 * np.arange(N) / N))
x = np.tanh(x * 1.1); x *= .8 / abs(x).max(); f = wave.open(sys.argv[1], "wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((x * 32767).astype("<i2").tobytes())
