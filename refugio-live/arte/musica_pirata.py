# Música propia (sin derechos) del barco pirata: giga marinera en re menor, 132 pulsos por minuto en doce por ocho, bucle de 58 s en estéreo. Acordeón, flauta, violín, pisotones y la tripulación gritando «¡hey!»
# python musica_pirata.py salida.wav && ffmpeg -i salida.wav -c:a libvorbis -q:a 3 ../web/pirata/arte/musica.ogg
import os, sys
_t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "musica.py"), encoding="utf-8").read(); exec(compile(_t.split("def fantasma(")[0].replace("60 / 126", "60 / 132").replace("default_rng(24)", "default_rng(11)"), "musica.py", "exec"))      # mismos instrumentos
def fuelle(ms, d, v=1.):      # acordeón: dos lengüetas un poco desafinadas y el fuelle que empuja
    t = tt(d); s = sum(sierra(hz(m) * k, t) + .5 * sierra(hz(m) * k * 2, t) for m in ms for k in (.9965, 1.0035)) / len(ms) ** .75; return suave(filtro(s, 260, 6000) * (.72 + .28 * np.exp(-9 * t)) * (1 + .06 * np.sin(2 * np.pi * 5.5 * t)) * .42 * v, .012, .05)
def flauta(m, d):
    t = tt(d); f = hz(m) * (1 + .004 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t * 6)) * (1 - .035 * np.exp(-60 * t)); p = 2 * np.pi * np.cumsum(f) / R; return suave((np.sin(p) + .28 * np.sin(2 * p) + .08 * np.sin(3 * p)) * .7 + filtro(rg.normal(0, .05, len(t)), 2000, 7000), .018, .05)
def violin(m, d):
    t = tt(d); f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t * 5)); p = np.cumsum(f) / R; return suave(filtro(2 * (p % 1) - 1, 380, 6500) * (.7 + .3 * np.exp(-14 * t)) * .8, .022, .06)
def tambor(f=92, d=.28): t = tt(d); return suave(np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-28 * t)) / 28 * 6)) * np.exp(-13 * t) + filtro(rg.normal(0, .5, len(t)), 300, 2200) * np.exp(-60 * t), .001, .03)
def pisada(): t = tt(.22); return suave(np.sin(2 * np.pi * (58 * t + 3 * (1 - np.exp(-30 * t)))) * np.exp(-17 * t) + filtro(rg.normal(0, .8, len(t)), 120, 1200) * np.exp(-42 * t), .001, .03)
def hey(d=.34):      # la tripulación, a coro y cada uno a su aire
    t = tt(d); s = np.zeros(len(t))
    for m in (50, 50, 53, 57, 62): f = hz(m) * rg.uniform(.985, 1.015) * (1 + .10 * np.exp(-16 * t)); q = 2 * ((np.cumsum(f) / R) % 1) - 1; s += filtro(q, 380, 720) + .9 * filtro(q, 1700, 2500)
    return suave(s * np.exp(-5.5 * t) * .5, .012, .08)
def cuerda(m, d): t = tt(d); return suave(sum(filtro(sierra(hz(m) * k, t), 90, 1500) for k in (.996, 1, 1.005)) * .34 * (.75 + .25 * np.exp(-8 * t)), .02, .06)
AC = {"Dm": (38, 62, 65, 69), "C": (36, 60, 64, 67), "F": (41, 60, 65, 69), "Bb": (34, 58, 62, 65), "A7": (33, 61, 64, 67), "Am": (33, 60, 64, 69), "Gm": (43, 62, 67, 70)}
A = "Dm Dm C C Dm F A7 Dm".split(); B = "F C Dm Am Bb F A7 Dm".split(); C = "Dm C Bb A7 Dm C Gm A7".split(); ORDEN = A + A + B + C
# doce corcheas por compás, de tres en tres; - = sigue la nota, . = silencio
UNO = """69 - 69 74 - 76 77 - 76 74 - 69  74 - 76 77 - 79 81 - - 81 79 77  76 - 72 72 - 74 76 - 77 79 - 76  76 74 72 67 - 72 76 - - . . .
69 - 69 74 - 76 77 - 79 81 - 82  81 - 77 77 - 79 81 - 84 82 - 81  79 - 77 76 - 74 73 - 76 79 - 76  74 - 74 74 73 76 74 - - . . .""".split()
DOS = """81 - 84 84 - 81 77 - 81 84 - -  79 - 84 84 - 79 76 - 79 84 - -  81 - 82 81 - 77 74 - 77 81 - 79  76 - 77 76 - 72 69 - - 69 72 76
77 - 77 77 79 81 82 - 81 79 - 77  81 - 77 72 - 77 81 - - 81 79 77  76 - 76 76 77 79 81 - 79 77 - 76  74 - 77 81 - 77 74 - - . . .""".split()
GRAVE = """50 - 50 53 - 50 57 - 53 50 - .  48 - 48 52 - 48 55 - 52 48 - .  46 - 46 50 - 46 53 - 50 46 - .  45 - 45 49 - 45 52 - 55 57 - .
50 - 50 53 - 50 57 - 53 50 - .  48 - 48 52 - 48 55 - 52 48 - .  43 - 46 50 - 46 55 - 50 58 - .  57 - 55 52 - 49 45 - 49 52 - 55""".split()
def canta(L, p0, toca):
    for e, n in enumerate(L):
        if n in "-.": continue
        lar = 1 + next((i for i, x in enumerate(L[e + 1:]) if x != "-"), len(L) - e - 1); toca(p0 + e / 3, int(n), b * lar / 3 * .94)
for c, ac in enumerate(ORDEN):
    r, *no = AC[ac]; p0 = c * 4; parte = c // 8; k = c % 8; ult = k == 7; hondo = parte == 3
    for q in range(4):
        pon(p0 + q, pisada(), .46 if q % 2 == 0 else .24); pon(p0 + q, tambor(84 if q % 2 == 0 else 104), .34); pon(p0 + q + 2 / 3, tambor(122, .16), .20, .2)
        if q % 2 and not (parte == 0 and k < 4): pon(p0 + q, PALMA, .26, -.12); pon(p0 + q, PALMA, .16, .3)
        if not hondo: pon(p0 + q + 1 / 3, tambor(140, .1), .10, -.2); pon(p0 + q, PLATO, .24, .35); pon(p0 + q + 2 / 3, PLATO, .17, -.35)
        n = (0, 7, 0, 7)[q] if not ult else (0, 7, 4 if ac in ("C", "F", "A7", "Bb") else 3, 0)[q]; pon(p0 + q, bajo((r if r > 37 else r + 12) - 12 + n if r + n < 50 else r + n - 12, b * .8), .24)
        if not hondo: pon(p0 + q + 2 / 3, fuelle(no, b * .24), .15, -.35)      # el acordeón marca el contratiempo
    if ult: [pon(p0 + 2 + e / 3, tambor(100 + 8 * e, .16), .16 + .04 * e, -.3 + .1 * e) for e in range(6)]
    if k == 0: pon(p0, CRASH, .12)
    s = slice(k * 12, k * 12 + 12)
    if parte < 2:
        canta(UNO[s], p0, lambda p, n, d: pon(p, fuelle([n], d), .42, .18))
        if parte == 1: canta(UNO[s], p0, lambda p, n, d: pon(p, flauta(n + 12, d), .19, -.25)); canta(UNO[s], p0, lambda p, n, d: pon(p, violin(n - 12, d), .12, .4))
    elif parte == 2:
        canta(DOS[s], p0, lambda p, n, d: pon(p, violin(n, d), .38, -.18)); canta(DOS[s], p0, lambda p, n, d: pon(p, flauta(n + 12, d), .08, .3))
        for m in no: pon(p0, cuerda(m, b * 3.8), .07, .3)
    else:
        canta(GRAVE[s], p0, lambda p, n, d: (pon(p, cuerda(n, d), .30, -.2), pon(p, fuelle([n + 12], d), .20, .25)))
        if k >= 4: canta(GRAVE[s], p0, lambda p, n, d: pon(p, violin(n + 24, d), .13, .1))
        pon(p0 + 3, hey(), .30, 0); pon(p0 + 3 + 2 / 3, hey(.26), .22, .15) if k % 2 else None
    if parte == 1 and k in (3, 7): pon(p0 + 3, hey(), .26, -.1)
X = np.tanh(X * 1.1); X -= X.mean(1, keepdims=True); X *= .84 / np.abs(X).max(); f = wave.open(sys.argv[1], "wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((X.T * 32767).astype("<i2").tobytes()); print(f"{N / R:.1f} s · nivel {20 * np.log10(np.sqrt((X ** 2).mean())):.1f} dB")
