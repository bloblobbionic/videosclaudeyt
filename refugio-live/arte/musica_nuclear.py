# Música propia (sin derechos) del búnker nuclear: swing surfero de los cincuenta, 142 pulsos por minuto, bucle de 54 s en estéreo. El plato lo lleva un contador de radiación
# python musica_nuclear.py salida.wav && ffmpeg -i salida.wav -c:a libvorbis -q:a 3 ../web/nuclear/arte/musica.ogg
import os, sys
_t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "musica.py"), encoding="utf-8").read(); exec(compile(_t.split("def fantasma(")[0].replace("60 / 126", "60 / 142").replace("default_rng(24)", "default_rng(7)"), "musica.py", "exec"))      # mismos instrumentos
SW = 2 / 3                                                                     # corcheas con balanceo
def en(c, k): return c * 4 + k // 2 + (SW if k % 2 else 0)                      # compás y corchea → pulso
def guitarra(m, d, v=1.):      # guitarra eléctrica con muelle: cuerda pulsada, trémolo y eco corto
    t = tt(d + .5); f = hz(m); s = sum(np.sin(2 * np.pi * f * k * (1 + .00025 * k * k) * t + k) * np.exp(-(2.2 + 1.3 * k) * t) * abs(np.sin(np.pi * k * .13)) / k ** .55 for k in range(1, 14) if f * k < R * .45)
    s *= (1 - .32 * (np.sin(2 * np.pi * 7.2 * t) > 0) * np.minimum(1, t * 5)); s = np.tanh(1.7 * s) * np.where(t < d, 1, np.exp(-14 * (t - d))); r = s.copy()
    for a, g in ((.031, .34), (.047, .28), (.071, .22), (.103, .16), (.149, .11)): n = int(a * R); r[n:] += g * filtro(s, 300, 3800)[:-n]
    return suave(r * v, .001, .05)
def vibrafono(m, d=.9): t = tt(d); f = hz(m); return suave(np.exp(-3.4 * t) * np.sin(2 * np.pi * f * t) * (1 + .35 * np.sin(2 * np.pi * 6 * t)) + .25 * np.exp(-16 * t) * np.sin(2 * np.pi * f * 4 * t), .002, .06)
def viento(ms, d):      # trompetas y saxos: golpe corto
    t = tt(d); u = t + .02 * (1 - np.exp(-40 * t)) / 40; return suave(sum(filtro(sierra(hz(m), u) + sierra(hz(m) * 1.005, t), 250, 3400) for m in ms) / len(ms) * np.minimum(1, t * 70) * np.exp(-2.6 * t), .005, .04)
def contador(n=5): s = np.zeros(int(.09 * R)); [np.add.at(s, i + np.arange(60), rg.choice([-1, 1]) * np.exp(-np.arange(60) / 9)) for i in rg.integers(0, len(s) - 80, n)]; return filtro(s, 1500, 9000)
AC = {"Em": (40, 59, 64, 67), "C": (36, 60, 64, 67), "B7": (35, 57, 63, 66), "Am": (45, 60, 64, 69), "G": (43, 59, 62, 67), "D": (38, 57, 62, 66), "C7": (36, 58, 64, 67)}
A = "Em Em C7 B7 Em Em Am B7".split(); B = "G D C B7 G D C7 B7".split(); C = "Em Em Am Am C C B7 B7".split(); ORDEN = A + A + B + C
# melodía de la guitarra, en corcheas: ocho por compás; - = silencio
MEL = """64 - 67 - 71 70 69 67  64 - - 67 - 64 62 -  60 - 64 - 67 66 65 64  63 - 66 - 69 - 71 -
76 - 74 71 - 69 67 -  64 - 67 69 70 71 - -  72 - 71 69 - 67 69 -  66 - 63 66 71 - - -""".split()
VIB = """71 - 74 - 79 - 78 79  78 - 74 - 69 - 74 -  76 - 72 - 79 - 76 72  75 - 71 - 78 - 75 -
83 - 79 - 74 - 79 83  81 - 78 - 74 - 78 -  79 - 76 - 82 - 79 76  78 - 75 - 71 - 69 -""".split()
for c, ac in enumerate(ORDEN):
    r, *no = AC[ac]; p0 = c * 4; parte = c // 8; k = c % 8; ult = k == 7; flojo = parte == 3 and k < 4
    for q in range(4):
        if not flojo or q == 0: pon(p0 + q, BOMBO, .42 if q % 2 == 0 else .22)
        if q % 2: pon(p0 + q, CAJA, .34); pon(p0 + q, PALMA, .2, .1)
        pon(p0 + q, PLATO, .2, .3); pon(p0 + q + SW, PLATO, .14, -.3)
        if q % 2: pon(p0 + q, ABIERTO, .07, .3)
        if rg.random() < (.8 if flojo else .4): pon(p0 + q + rg.random() * .6, contador(int(rg.integers(2, 7))), .16 if flojo else .09, rg.uniform(-.7, .7))
    if ult: [pon(p0 + 2 + e / 3, CAJA, .16 + .035 * e, -.3 + .1 * e) for e in range(6)]
    if k == 0: pon(p0, CRASH, .13)
    for q, n in enumerate((0, 4 if ac not in ("Em", "Am") else 3, 7, (9, 10)[ac in ("B7", "C7", "Em")])): pon(p0 + q, bajo((r if r > 37 else r + 12) - 12 + n, b * .95), .25)      # contrabajo andando
    if parte != 3 or k >= 4: [pon(p0 + q + SW, guitarra(m, .07), .10, -.45) for q in (0, 1, 2, 3) for m in no]      # rasgueo a contratiempo
    if parte < 2: L, ins, v, pan = MEL[k * 8:k * 8 + 8], guitarra, .40, .25
    elif parte == 2: L, ins, v, pan = VIB[k * 8:k * 8 + 8], vibrafono, .36, .3
    else: L, ins, v, pan = ("40 - 43 45 - 46 47 -" if k < 2 else "45 - 48 50 - 51 52 -" if k < 4 else "48 - 52 55 - 57 58 55" if k < 6 else "47 - 51 54 - 57 59 -").split(), guitarra, .38, 0
    for e, n in enumerate(L):
        if n == "-": continue
        lar = 1 + next((i for i, x in enumerate(L[e + 1:]) if x != "-"), len(L) - e - 1); d = b * .5 * lar * .95; pon(en(c, e), ins(int(n) + (12 if parte == 3 else 0), d) if ins is guitarra else ins(int(n)), v, pan)
        if parte == 1: pon(en(c, e), vibrafono(int(n) + 12), .09, -.4)
    if parte in (1, 2) and k % 2: pon(p0 + 2 + SW, viento([m + 12 for m in no], .12), .13, -.3); pon(p0 + 3 + SW, viento([m + 12 for m in no], .3), .16, -.3)
    if parte == 3 and k >= 4: [pon(p0 + q, viento([m + (12 if k > 5 else 0) for m in no], .16), .12, -.3) for q in (0, SW + 1, 3)]
X = np.tanh(X * 1.1); X -= X.mean(1, keepdims=True); X *= .84 / np.abs(X).max(); f = wave.open(sys.argv[1], "wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((X.T * 32767).astype("<i2").tobytes()); print(f"{N / R:.1f} s · nivel {20 * np.log10(np.sqrt((X ** 2).mean())):.1f} dB")
