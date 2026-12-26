# Música de fondo propia (sin derechos): funk de feria con aire de zombis, 126 pulsos por minuto, bucle de 61 s en estéreo
# python musica.py salida.wav && ffmpeg -i salida.wav -c:a libvorbis -q:a 3 ../web/arte/musica.ogg
import numpy as np, wave, sys
R = 32000; b = 60 / 126; BARRAS = 32; N = int(R * b * 4 * BARRAS); X = np.zeros((2, N)); rg = np.random.default_rng(24)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); tt = lambda d: np.arange(int(R * d)) / R
def pon(pulso, s, v=1., pan=0.):      # pan: -1 izquierda, 1 derecha. Lo que se sale por el final vuelve al principio: el bucle no se nota
    i = (int(pulso * b * R) + np.arange(len(s))) % N; np.add.at(X[0], i, s * v * np.sqrt((1 - pan) / 2)); np.add.at(X[1], i, s * v * np.sqrt((1 + pan) / 2))
def filtro(s, lo, hi): F = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1 / R); return np.fft.irfft(F / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4), len(s))
def sierra(f, t, n=14): return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, n) if f * k < R * .45)
def suave(s, a=.004, z=.02): n, m = int(a * R), int(z * R); s = s.copy(); s[:n] *= np.linspace(0, 1, n); s[-m:] *= np.linspace(1, 0, m); return s
# batería
t = tt(.26); BOMBO = np.exp(-13 * t) * np.sin(2 * np.pi * (50 * t + 4.2 * (1 - np.exp(-34 * t)))) + .25 * np.exp(-300 * t) * rg.standard_normal(len(t))
t = tt(.2); CAJA = filtro(rg.standard_normal(len(t)), 900, 7000) * np.exp(-22 * t) * .55 + np.exp(-28 * t) * np.sin(2 * np.pi * 190 * t) * .6
t = tt(.22); PALMA = filtro(rg.standard_normal(len(t)), 800, 3500) * (np.exp(-26 * t) + .8 * np.exp(-160 * np.abs(t - .012)) + .8 * np.exp(-160 * np.abs(t - .024))) * .7
t = tt(.05); PLATO = filtro(rg.standard_normal(len(t)), 6500, 15000) * np.exp(-85 * t)
t = tt(.2); ABIERTO = suave(filtro(rg.standard_normal(len(t)), 5500, 15000) * np.exp(-17 * t))
t = tt(1.6); CRASH = suave(filtro(rg.standard_normal(len(t)), 3000, 14000) * np.exp(-3 * t))
def hueso(m, d=.3):      # xilófono de huesos
    t = tt(d); f = hz(m); return np.exp(-11 * t) * np.sin(2 * np.pi * f * t) + .45 * np.exp(-26 * t) * np.sin(2 * np.pi * f * 3.93 * t) + .18 * np.exp(-60 * t) * np.sin(2 * np.pi * f * 9.2 * t)
def bajo(m, d):
    t = tt(d); f = hz(m); s = sierra(f, t, 9) * np.exp(-6 * t) * .6 + np.sin(2 * np.pi * f * t) * np.exp(-2.4 * t); return suave(np.tanh(1.5 * s), .003, .03)
def organo(ms, d=.13):
    t = tt(d); return suave(sum(sum(a * np.sin(2 * np.pi * hz(m) * k * t) for k, a in ((1, 1), (2, .6), (3, .35), (4, .25))) for m in ms) / len(ms), .003, .03)
def metal(ms, d):
    t = tt(d); return suave(sum(filtro(sierra(hz(m), t) + sierra(hz(m) * 1.006, t), 200, 2600) for m in ms) / len(ms) * np.minimum(1, t * 60) * np.exp(-3.5 * t), .006, .05)
def fantasma(notas):      # silbido tembloroso de película de miedo: [(pulso, duración, nota)] ligadas
    ini = notas[0][0]; fin = notas[-1][0] + notas[-1][1]; t = tt((fin - ini) * b); m = np.zeros(len(t))
    for p, d, n in notas: m[int((p - ini) * b * R):] = n
    k = int(.06 * R); m = np.convolve(np.pad(m, (k, 0), mode="edge"), np.ones(k) / k, "valid")[:len(t)]; f = hz(m + .28 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t * 3)); q = 2 * np.pi * np.cumsum(f) / R
    return ini, suave(np.sin(q) + .22 * np.sin(2 * q) + .08 * np.sin(3 * q), .05, .18)
AC = {"Am": (45, 60, 64, 69), "Dm": (38, 62, 65, 69), "E7": (40, 59, 62, 68), "F": (41, 60, 65, 69), "G": (43, 59, 62, 67), "C": (48, 60, 64, 67)}
A = "Am Am F E7 Am Am Dm E7".split(); B = "F G C Am F G E7 E7".split(); C = "Am Am Dm Dm F F E7 E7".split(); ORDEN = A + A + B + C
# melodía de los huesos (corcheas dentro de la vuelta de 8 compases; - = silencio)
MEL = """69 - 72 71 69 - 64 -  69 - 72 71 69 76 - -  77 - 76 74 72 - 69 -  71 - 68 71 74 - 71 68
69 - 72 71 69 - 64 -  69 72 76 - 81 - 76 -  77 76 74 - 77 - 74 -  76 74 71 68 64 - 64 -""".split()
RIF = "69 69 - 76 - 75 76 -  69 69 - 72 - 71 69 -  74 74 - 81 - 80 81 -  74 74 - 77 - 76 74 -  72 72 - 77 - 76 77 -  72 - 74 - 76 - 77 -  76 - 74 - 71 - 68 -  64 68 71 74 76 80 83 86".split()
for c, ac in enumerate(ORDEN):
    r, *no = AC[ac]; p0 = c * 4; parte = c // 8; ult = c % 8 == 7; hueco = parte == 3 and c % 8 < 2
    for q in range(4):
        if not (hueco and q % 2): pon(p0 + q, BOMBO, .62)
        if q % 2: pon(p0 + q, CAJA, .34); pon(p0 + q, PALMA, .26 if parte else .16, .1)
        pon(p0 + q + .5, ABIERTO, .15, .25)
        for e in range(4): pon(p0 + q + e * .25 + (.03 if e % 2 else 0), PLATO, (.12, .05, .08, .06)[e], -.3 if e % 2 else .3)      # las semicorcheas, un pelo tarde: balanceo
    if ult:
        for e, vv in zip((3, 3.25, 3.5, 3.75), (.2, .24, .3, .36)): pon(p0 + e, CAJA, vv, -.2 + e % 1 * .6)
    if c % 8 == 0: pon(p0, CRASH, .13)
    for p, n, d in ((0, 0, .45), (.75, 12, .2), (1.5, 0, .3), (2, 7, .4), (2.75, 12, .2), (3.25, 10 if ac in ("Am", "Dm", "E7") else 9, .22), (3.5, 7, .3)): pon(p0 + p, bajo(r - 12 + n if r > 43 else r + n, d * b * 1.5), .3)
    for q in range(4): pon(p0 + q + .5, organo(no), .19, -.35)
    if parte == 1 or parte == 3: pon(p0 + 1.25, organo(no, .09), .11, -.35); pon(p0 + 3.25, organo(no, .09), .11, -.35)
    if parte in (0, 1): L = MEL[c % 8 * 8:c % 8 * 8 + 8]
    elif parte == 3: L = RIF[c % 8 * 8:c % 8 * 8 + 8]
    else: L = [str(no[i % 3] + (12 if i % 4 == 3 else 0)) for i in (0, 1, 2, 3, 1, 2, 3, 1)]
    for k, n in enumerate(L):
        if n != "-": pon(p0 + k / 2, hueso(int(n)), .30 if parte != 2 else .14, .3); parte == 1 and pon(p0 + k / 2, hueso(int(n) + 12, .2), .10, -.1)
    if parte in (1, 2, 3) and c % 2: pon(p0 + 2.5, metal([m - 12 for m in no] + no[-1:], .16), .17, .4); pon(p0 + 3, metal([m - 12 for m in no] + no[-1:], .32), .2, .4)
for lin in ([(64, 1.5, 72), (65.5, 1.5, 76), (67, 1, 77), (68, 3, 79), (71, 1, 77), (72, 3, 76), (75, 1, 74), (76, 3, 72)], [(80, 1.5, 72), (81.5, 1.5, 76), (83, 1, 77), (84, 3, 79), (87, 1, 81), (88, 4, 83), (92, 2, 80), (94, 1.6, 76)]):
    i, s = fantasma(lin); pon(i, s, .17, -.1); pon(i + .75, s, .05, .6)
X = np.tanh(X * 1.05); X -= X.mean(1, keepdims=True); X *= .84 / np.abs(X).max(); f = wave.open(sys.argv[1], "wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((X.T * 32767).astype("<i2").tobytes()); print(f"{N / R:.1f} s")
