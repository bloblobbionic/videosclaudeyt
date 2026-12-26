"""Muñecos de bloques por piezas (torso, brazos, piernas y cabezas con distintas caras) para moverlos como marionetas."""
from piezas import *
from piezas import _blando

PIEL = [0xf0b48c, 0xd08a58, 0x8a5234, 0xf4c8a8, 0xba7646, 0x60371f]
GENTE = [
    dict(ropa=0xc8452e, piel=PIEL[0], pelo=0x5b3018, gorro="lana", gcol=0x1f6d78, gcol2=0xeccf90, mochila=0x55652f, iris=0x3f8f52, pant=0x33406a, capu=1, cre=1, bols=1, parche=1, pecas=1, chapa=1),
    dict(ropa=0x7e55b0, piel=PIEL[3], pelo=0xd6d2e0, gorro="moño", gafas=0x8a2f4a, bufanda=0xe0527c, bufanda2=0xf4c6d4, pant=0x4a3c62, iris=0x4f86b8, botones=0xf0e2c0, punto=0xa07cd0, bols=1, bota=0x5a3a5e, arrugas=1, zapato=1),
    dict(ropa=0x2a2832, piel=PIEL[1], pelo=0x1d1b24, gorro="cresta", gcol=0x2fdc7c, gcol2=0x9affc0, cint=1, pant=0x7a2634, iris=0x7a5a30, chupa=1, parche=1, bota=0x201c22, guantes=0x1c1a20),
    dict(ropa=0x31406a, piel=PIEL[0], pelo=0x2b1f2a, gorro="raya", camisa=1, corbata=0xc22a2a, triste=1, gafas=0x1b1a20, iris=0x4a5a7a, pant=0x2a355a, bota=0x2a1c18, zapato=1, credencial=1),
    dict(ropa=0x3f8450, cuadros=(0x2c5e3a, 0xe8dcae), piel=PIEL[4], pelo=0x6a4322, gorro="paja", barba=1, boca=(-.200, CAB[2] + .060), pant=0x33558c, iris=0x5a3a20, peto=1, parche=1, bota=0x4a3020),
    dict(ropa=0xeeeae0, piel=PIEL[2], pelo=0x1b1518, gorro="rizos", bata=1, pant=0x4a97a6, iris=0x5a3420, bota=0xe8e4da, guantes=0x6fc0d0),
    dict(ropa=0xf2a41c, piel=PIEL[3], pelo=0xd06a20, gorro="coleta", mochila=0x2d5e9c, pant=0x33385c, iris=0x3f8a5a, capu=1, trenca=1, bols=1, pecas=1, bota=0x2f7a5a),
    dict(ropa=0x5c6c3a, piel=PIEL[1], pelo=0x3a2a26, gorro="capucha", mascara=1, pant=0x3a362f, mochila=0x443e36, iris=0x7a5a30, capu=1, cre=1, bols=1, parche=1, guantes=0x2c2824, farol=1),
    dict(ropa=0xf6efe0, piel=PIEL[0], pelo=0x4a2c1a, gorro="chef", delantal=1, pant=0x43434f, cuadrosP=(0x8a8a96, 0xd8d8e0), iris=0x5a3a22, botones=0x2a2a30, bigotito=1, bota=0x2a2422, zapato=1),
    dict(ropa=0x2460c8, manga=0xf0ece2, piel=PIEL[5], pelo=0x141012, gorro="gorra", gcol=0xe0342e, gcol2=0xf6f2ea, bufanda=0xecb628, bufanda2=0xf6f2ea, iris=0x4a2c18, letra=1, pant=0x3a3a44, bota=0xe0342e, cre=1),
    dict(ropa=0xe07a28, piel=PIEL[4], pelo=0x2b1f2a, gorro="casco", gcol=0xf4bc14, cint=1, pant=0x33406a, iris=0x5a3a20, chaleco=0xf0d820, herramientas=1, guantes=0xc89a50, perilla=1, bota=0x8a5a24),
    dict(ropa=0xd8528a, piel=PIEL[2], pelo=0x4a1f66, gorro="rizos", gafas=0xf0b030, triste=1, vend=1, iris=0x6a3e24, botones=0xf4e2ea, punto=0xf07ab0, bols=1, pant=0x3f4a7a, bota=0xe8d8e0)]
ZOMBI = [
    dict(zombi=1, ropa=0x50606e, piel=0x86b858, pelo=0x33332a, pant=0x453a4a, gorro="raya", roto=1, cre=1, rayas=0x8a96a0, bota=0x3a3028, parche=1),
    dict(zombi=1, ropa=0x94503e, cuadros=(0x5a2c24, 0xc8a070), piel=0x74a86e, pelo=0x4a5a3a, camisa=1, corbata=0x2c3850, vend=1, roto=1, pant=0x3d3a4a, bota=0x2a2420, gorro="calva"),
    dict(zombi=1, ropa=0x6e5c92, piel=0x9cc05a, pelo=0x54324f, gorro="moño", pant=0x38343f, bufanda=0x7a4a5a, bufanda2=0x9a7a6a, roto=1, bota=0x40323a, botones=0xb0a080)]
SOLDADO = [
    dict(ropa=0x557234, camu=1, piel=PIEL[0], pelo=0x3a2a26, gorro="casco", gcol=0x456230, cint=1, pant=0x425030, mochila=0x36422a, escudo=1, iris=0x3f8f52, chaleco=0x47552c, guantes=0x2a2e20, bota=0x2c2620, pintura=1),
    dict(ropa=0x557234, camu=1, piel=PIEL[2], pelo=0x1f1a1e, gorro="casco", gcol=0x456230, cint=1, pant=0x425030, mochila=0x36422a, escudo=1, gafas=0x2a2e20, iris=0x5a3420, chaleco=0x47552c, guantes=0x2a2e20, bota=0x2c2620)]
CAMU = (0x5c7838, 0x3a4c26, 0x8a7a48, 0x2a3020)
# caras: ojos (n abiertos, c cerrados, f felices, s de susto, m medio), boca (n, a pequeña, A grande, o redonda, d dientes, t triste, f risa) y cejas (n, e enfado, t pena, s sorpresa)
CARAS = dict(n="nnn", c="cnn", h="nan", H="nAs", o="nos", e="mde", E="nAe", t="ntt", T="mat", s="sds", f="fff", m="mnn")
NEGRO = 0x140e16


def hombro(l): return (l * .405, 1.13, 0)
def cadera(l): return (l * .148, .60, 0)
CUELLO = (0, 1.25, .01); PH = .62; PHY = .84


# ---------- cara ----------
def ojos(h, o, que, pre, k=1.0):
    PARTE[0] = pre + "ojo:" + que; z = CAB[2] + .0; N = mat(NEGRO, "liso", .12, 0); P = mat(o["piel"], "piel"); zo = o.get("zombi"); iris = o.get("iris", 0x5a3a20)
    for l in (-1, 1):
        x, y = l * .125, -.018
        if que in "cf":
            u = 1 if que == "f" else -1; pon(h, tubo([(x + .072 * cos(PI * i / 10), y - .012 * u + u * (.048 if u > 0 else .030) * sin(PI * i / 10), z + .014) for i in range(11)], lambda t: .0125 * (.5 + 1.1 * sin(PI * t))), N)
            if que == "c": [pon(h, capsula(.0055, .03, 6), N, x + l * (.03 + i * .02), y - .04 + i * .008, z + .014, 0, 0, l * (.35 + i * .3)) for i in range(3)]
            continue
        s = 1.12 if que == "s" else 1; gr = 1.12 if zo and l < 0 else .92 if zo else 1; dx = l * -.006
        pon(h, bola(.075 * s * gr), mat(0xf0e6a8 if zo else 0xfbf8f2, "liso", .18, 0), x, y, z, s=(.92, 1.22, .30))
        if zo: pon(h, bola(.030), mat(0xb8402c, "liso", .12, 0), x + dx, y - .006 * l, z + .021, s=(1, 1.05, .28)); pon(h, bola(.017), N, x + dx, y - .006 * l, z + .027, s=(1, 1.1, .3)); [pon(h, tubo([(x + cos(a) * .058, y + sin(a) * .07, z + .012), (x + cos(a + .15) * .045, y + sin(a + .15) * .05, z + .0195)], .0022, 5), mat(0xb8503c, "liso")) for a in (.4, 2.2, 3.6, 5.2)]
        else:
            f = .78 if que == "s" else 1
            pon(h, bola(.056 * f), mat(tono(iris, .5), "liso", .12, 0), x + dx, y - .006, z + .012, s=(.95, 1.15, .28)); pon(h, bola(.046 * f), mat(iris, "liso", .12, 0), x + dx, y - .014, z + .016, s=(.95, 1.1, .28)); pon(h, bola(.036 * f), mat(tono(iris, 1.45), "liso", .12, 0), x + dx, y - .030 * f, z + .0185, s=(.95, .75, .26))
            pon(h, bola(.030 * f), N, x + dx, y - .004, z + .023, s=(.95, 1.15, .28)); m_ = que == "m"; pon(h, bola(.0155 if not m_ else .010), mat(0xffffff, "brilla", fuerza=2.2), x + .020, y + (.030 if not m_ else -.012), z + .031, s=(1, 1, .4)); pon(h, bola(.007), mat(0xffffff, "brilla", fuerza=1.5), x - .018, y - .034, z + .029, s=(1, 1, .4))
        tapa = que == "m" or zo and l > 0; py = y + (.012 if tapa else .0)
        if tapa: pon(h, casquete(.081 * gr, .5), P, x, y + .006, z, s=(.95, 1.22, .42)); pon(h, tubo([(x - .078 + .156 * i / 8, y + .004 - .006 * sin(PI * i / 8), z + .034 * sin(PI * i / 8) + .004) for i in range(9)], .008), N if not zo else mat(tono(o["piel"], .45), "piel"))
        else:
            pon(h, tubo([(x + .0735 * s * gr * cos(PI * (.06 + .88 * i / 12)), y + .092 * s * gr * sin(PI * (.06 + .88 * i / 12)), z + .008) for i in range(13)], lambda t: .0095 * (.45 + .9 * sin(PI * t))), N if not zo else mat(tono(o["piel"], .4), "piel"))
            if not zo and not any(o.get(k) for k in ("barba", "bigote", "bigotito", "perilla", "camu", "corbata")): pon(h, tubo([(x + l * .066, y + .045, z + .010), (x + l * .088, y + .058, z + .004)], lambda t: .009 * (1.1 - t)), N)      # rabillo
        if o.get("arrugas"): [pon(h, tubo([(x + l * (.082), y - .03 - i * .022, z + .004), (x + l * .125, y - .02 - i * .034, z - .012)], lambda t: .0045 * sin(PI * min(.95, max(.1, t))), 6), mat(tono(o["piel"], .72), "piel")) for i in range(2)]


def cejas(h, o, que, pre):
    PARTE[0] = pre + "ceja:" + que; an, dy = dict(n=(.10, 0), e=(-.42, -.014), t=(.42, .012), s=(.14, .040), f=(.16, .022))[que]; q = random.Random(5)
    for l in (-1, 1):
        c = grupo(h, l * .13, .106 + dy, CAB[2] + .020, 0, l * .10, -l * an, (1.12, 1.45, 1.1) if o.get("bigote") else 1); PE = mat(o["pelo"], "pelo"); pon(c, caja(.118, .030, .024, .011), PE)
        for i in range(6): pon(c, capsula(.0085, .026, 6), mat(tono(o["pelo"], 1.15 if i % 2 else .9), "pelo"), -.050 + i * .02, .004, .010, 0, 0, l * -(.7 - i * .05) if True else 0)


def boca(h, o, que, pre):
    PARTE[0] = pre + "boca:" + que; zo = o.get("zombi"); b, z = o.get("boca", (-.160, CAB[2] - .004)); O = mat(0x3a0d16, "liso", .4, 0); D = mat(0xf8f4ea if not zo else 0xd8cc8e, "liso", .22, 0); L = mat(0xd9525e, "piel"); q = random.Random(3)
    if zo:
        A = que == "A"; al = .085 if A else .036; pon(h, bola(.1), O, .01, b - (.012 if A else 0), z - .004, 0, 0, .06, s=(1.25, al / .1, .2))
        for i in range(7):
            x = -.085 + i * .030; t = q.uniform(.8, 1.3); a = al * math.sqrt(max(.1, 1 - (x / .125) ** 2)); pon(h, caja(.022, .030 * t, .016, .005), D, .01 + x, b + a * .72 - (.012 if A else 0), z + .012, 0, 0, q.uniform(-.15, .15)) if i not in (2,) else None
            pon(h, caja(.020, .026 * t, .016, .005), D, .01 + x + .012, b - a * .72 - (.012 if A else 0), z + .012, 0, 0, q.uniform(-.15, .15)) if i not in (1, 4, 6) else None
        return
    if que in "nt":
        u = -1 if que == "t" or o.get("triste") else 1; pon(h, tubo([(.066 * cos(PI * i / 12), b + .012 * u - u * .034 * sin(PI * i / 12), z + .016) for i in range(13)], lambda t: .0098 * (.6 + .6 * sin(PI * t))), mat(0x4a1620, "liso", .4, 0))
        pon(h, tubo([(-.03 + .06 * i / 6, b - .044 - .005 * sin(PI * i / 6) - (.01 if u > 0 else -.012), z + .012) for i in range(7)], lambda t: .0065 * sin(PI * min(.95, max(.05, t))) + .001), mat(tono(o["piel"], .78), "piel")); return
    if que == "d":
        pon(h, caja(.150, .066, .02, .028), O, 0, b, z + .004)
        for i in range(5):
            for f in (0, 1): pon(h, caja(.0245, .025, .014, .005), D, -.052 + i * .026, b + (.013 if f else -.014), z + .014)
        return
    if que == "o": pon(h, bola(.05), O, 0, b, z - .002, s=(.85, 1.1, .3)); pon(h, toro(.045, .009, 24, 8), mat(0xb8505a, "piel"), 0, b, z + .009, s=(.85, 1.1, 1)); return
    an, al = dict(a=(.078, .036), A=(.092, .066), f=(.105, .060))[que]
    pon(h, bola(.1), O, 0, b - (.01 if que == "A" else 0), z - .003, s=(an / .1, al / .1, .19)); y0 = b - (.01 if que == "A" else 0)
    for i in range(6): x = (i - 2.5) * an * .27; pon(h, caja(an * .255, al * .42, .014, .004), D, x, y0 + al * (.66 - .5 * (x / an) ** 2), z + .013)
    pon(h, bola(.05), L, 0, y0 - al * .52, z + .006, s=(an / .078, al * .42 / .05, .22)); pon(h, tubo([(0, y0 - al * .42, z + .0165), (0, y0 - al * .75, z + .015)], .0025, 5), mat(0xb03a48, "piel"))


# ---------- gorros y peinados ----------
def rizos(h, col, sem=1):
    q = random.Random(sem); M_ = [mat(tono(col, k), "pelo") for k in (1, 1.25, .85)]; pon(h, bloque(.80, .50, .70, .22), M_[2], 0, .19, -.075)
    for i in range(230):
        a, f = i * 2.39996, math.asin(max(-1, min(1, 1 - 2 * (i + .5) / 230))); d = esf(a, f); p = sup(d, .015, (.42, .29, .36), .2) + Vector((0, .20, -.075))
        if p.z > .17 and p.y < .17 or p.y < -.16 or abs(p.x) > .3 and p.y < .02 and p.z > .1: continue
        r = q.uniform(.036, .052); t = grupo(h, *p, q.uniform(0, 6), q.uniform(0, 6), q.uniform(0, 6)); pon(t, tubo([((r - .006 * k / 4) * cos(k * .62), k * .0045 - .02, (r - .006 * k / 4) * sin(k * .62)) for k in range(17)], .0165, 7), M_[q.choice((0, 0, 1))])


def tocado(h, o, Q):
    PE = o["pelo"]
    if Q == "lana":
        pelo(h, PE, 4, .75, 46, .036); c = grupo(h, 0, .215, -.01, -.10); G, G1, G2 = mat(o["gcol"], "tela"), mat(tono(o["gcol"], 1.18), "tela"), mat(o["gcol2"], "tela"); pon(c, bloque(.70, .30, .61, .17, "", .10, 26), G, 0, .12, 0)
        punto(c, .352, .306, .05, .254, G1, G2, 7, encoge=lambda y: 1 - .2 * (y - .05) - max(0, .17 - math.sqrt(max(0, .0289 - max(0, y - .10) ** 2))) / .33); canale(c, .366, .322, -.012, .10, .0205, G2); pompon(c, 0, .335, 0, .066, G2, G1)
    elif Q == "moño":
        q = random.Random(2); M_ = [mat(tono(PE, k), "pelo") for k in (1, 1.12, .82)]; pon(h, bloque(.672, .40, .56, .17), M_[2], 0, .095, -.03)
        for i in range(56):      # pelo recogido hacia atrás
            a = 2 * PI * i / 56; f1 = caida(a) + .10 + .14 * _blando(cos(a), .3, .9) + q.uniform(-.02, .02); A, B = sup(esf(a, f1), .008), Vector((0, .33, -.10)); mechon(h, [sup((A.lerp(B, k / 7)), .012 + .014 * sin(PI * k / 7)) if k < 7 else B for k in range(8)], .031, M_[q.choice((0, 0, 1, 2))], .8)
        for k in range(3): pon(h, tubo([((.115 - k * .034) * cos(t * .4), .365 + k * .05 + .006 * sin(t), -.10 + (.105 - k * .034) * sin(t * .4)) for t in range(17)], .044 - k * .004, 9), M_[k % 2])
        pon(h, tubo([((.115) * cos(t * .4 + .2), .355 + .035 * sin(t * .4 * 3), -.10 + .108 * sin(t * .4 + .2)) for t in range(17)], .02, 8), M_[1])
        if not o.get("zombi"): [(pon(h, capsula(.0095, .40, 8), mat(c, "madera"), 0, .43, -.10, .25 * l, 0, l * .95), pon(h, bola(.024), mat(c, "liso", .3), l * -.175, .55, -.10 - .03 * l)) for l, c in ((1, 0xe0a050), (-1, 0x50b0a8))]      # agujas de punto
        [mechon(h, [(l * .335, .06, .17), (l * .352, -.02, .175), (l * .345, -.10, .165), (l * .35, -.15, .17)], .017, M_[1]) for l in (-1, 1)]
    elif Q == "cresta":
        q = random.Random(6); pon(h, bloque(.672, .34, .572, .17), mat(0x2c2630, "pelo"), 0, .125, -.02); pon(h, bloque(.12, .05, .5, .02), mat(tono(o["gcol"], .5), "pelo"), 0, .30, -.03)
        for i in range(13):      # púas en abanico
            t = i / 12; a = -.42 + t * 2.5; d = Vector((0, cos(a - .35), -sin(a - .35))); p = sup(d, -.02); al = .19 + .13 * sin(PI * (t * .85 + .12))
            for l in (-1, 0, 1): e = q.uniform(-.012, .012); mechon(h, [p + d * al * k / 6 + Vector((l * .028 * (1 - k / 6), 0, 0)) + Vector((e * k / 6, .012 * sin(k), 0)) for k in range(7)], .042, mat(o["gcol"], "pelo"), .12)
            mechon(h, [p + d * al * (.55 + .5 * k / 4) for k in range(5)], .021, mat(o["gcol2"], "pelo"), .15)
        for l in (-1, 1): [pon(h, toro(.022, .006, 14, 6), mat(0xe0e0e8, "acero"), l * .388, -.075 + i * .035, .02 - i * .012, 0, PI / 2, 0) for i in range(3)]
        pon(h, toro(.018, .005, 14, 6), mat(0xe0e0e8, "acero"), .028, -.095, CAB[2] + .035)
    elif Q == "raya":
        pelo(h, PE, 8, 1.42, 62, .033, -.25, .35 if not o.get("zombi") else .9, .04 if not o.get("zombi") else -.12)
        if o.get("zombi"): q = random.Random(4); [mechon(h, [Vector((x, .27, z)), Vector((x * 1.1, .34, z)), Vector((x * 1.25 + .02, .39 + q.uniform(-.03, .03), z + .02))], .022, mat(PE, "pelo")) for x, z in ((-.18, 0), (-.05, .1), (.08, -.05), (.2, .05), (0, -.15))]
    elif Q == "calva": q = random.Random(4); [mechon(h, [sup(esf(q.uniform(1.2, 5), f), .004) for f in (.9, .6, .3)], .015, mat(PE, "pelo")) for _ in range(0)]; [mechon(h, [sup(esf(a, .30 - k * .12), .012 + .01 * k) for k in range(5)], .028, mat(tono(PE, q.uniform(.8, 1.2)), "pelo")) for a in [1.35 + i * .155 for i in range(24)]]
    elif Q == "paja":
        pelo(h, PE, 4, .72, 46, .036); c = grupo(h, 0, .185, -.02, -.12); q = random.Random(1); T_ = [mat(k, "madera", .85, .2, escala=3) for k in (0xe0b458, 0xc89a40, 0xeccb78)]
        for j in range(11): k = j / 10; pon(c, tubo([(p[0], p[1] + .028 * sin(i * .55 + j) * k * k - .03 * k + .05 * k * k * (abs(p[0]) / .6), p[2]) for i, p in enumerate(cuadro(.36 + k * .245, .31 + k * .225, 0, 44, 3.4 - k))], .0175, 7, True), T_[j % 3])
        for j in range(13): y = .02 + j * .022; e = 1 - .12 * y / .3 - max(0, y - .20) * 2.6; anillo(c, .352 * e, .302 * e, y, .0175, T_[(j * 2) % 3])
        pon(c, bloque(.44, .05, .37, .024), T_[1], 0, .275, 0); anillo(c, .366, .316, .045, .021, mat(0xb8382c, "tela")); anillo(c, .362, .312, .080, .021, mat(0xb8382c, "tela"))
        for i in range(14): a = q.uniform(0, 6.28); pon(c, capsula(.0045, .12, 5), T_[2], cos(a) * .60, .01, sin(a) * .53, q.uniform(1.1, 1.9), a, q.uniform(-.4, .4))
        t = grupo(c, .30, .09, .27, 0, .5, .2); pon(t, tubo([(0, 0, 0), (.02, .10, .02), (.05, .19, .02)], .006), mat(0x4f8a3a, "liso")); [pon(t, bola(.026), mat(0xf6f2e6, "liso"), .05 + cos(i * 1.05) * .036, .19 + sin(i * 1.05) * .036, .025, s=(1, 1, .5)) for i in range(6)]; pon(t, bola(.022), mat(0xf2c12e, "liso"), .05, .19, .035)
    elif Q == "rizos": rizos(h, PE, 3 if o.get("vend") else 1)
    elif Q == "coleta":
        pelo(h, PE, 5, 1.45, 60, .034, -.2, 0, .02); M_ = [mat(tono(PE, k), "pelo") for k in (1, 1.18, .82)]
        for l in (-1, 1):      # trenzas de tres cabos
            for k in range(3): pon(h, tubo([(l * (.385 + .02 * sin(t * .25)) + .036 * sin(t * .78 + k * 2.094), .02 - t * .0235, .02 + .034 * sin(2 * (t * .78 + k * 2.094))) for t in range(19)], lambda u: .038 * (1 - .35 * u), 8), M_[k])
            pon(h, toro(.040, .017, 18, 8), mat(0x38b0c8, "goma"), l * .395, -.425, .02, PI / 2); [mechon(h, [(l * .395 + x, -.43, .02), (l * .395 + x * 1.8, -.48, .025), (l * .395 + x * 1.4, -.53, .02)], .022, M_[i % 3]) for i, x in enumerate((-.022, 0, .022))]
            [pon(h, bola(.034), mat(0x38b0c8, "tela"), l * .40 + s_ * .034, .055, .055, 0, 0, s_ * .5, s=(1.2, .8, .5)) for s_ in (-1, 1)]
    elif Q == "capucha":
        T, TO = mat(o["ropa"], "tela", None, .5), mat(tono(o["ropa"], .7), "tela"); pon(h, bloque(.78, .70, .56, .20, "saco", 0, 30), T, 0, .055, -.10)
        for e, r, m in ((1.0, .042, T), (1.13, .022, TO)): pon(h, tubo([(p[0] * e, p[2] * e + .035, .20 + (1.13 - e) * .25) for p in cuadro(.352, .345, 0, 44, 3.6)], r, 10, True), m)
        costura(h, [(x, .035 + y, .235) for x, _, y in cuadro(.385, .378, 0, 30, 3.6)][:-8] , None, .035); [mechon(h, [sup(esf(a + .05 * k, .98 - .11 * k), .010 + .006 * k) for k in range(5)], .036, mat(tono(o['pelo'], 1 + .12 * (i % 2)), 'pelo')) for i, a in enumerate((-.62, -.44, -.26, -.08, .10, .28, .46))]
    elif Q == "chef":
        pelo(h, PE, 4, .85, 46, .034, -.2); C, C2 = mat(0xf6f1e6, "tela", None, .25), mat(0xe2dccd, "tela"); c = grupo(h, 0, .225, -.02, -.08); pon(c, bloque(.70, .17, .60, .10), C, 0, .06, 0); canale(c, .352, .302, .06, .13, .012, C2, 66); anillo(c, .356, .306, -.02, .013, C2)
        funde(c, [(math.sin(i * .698) * .235, .215 + (i % 2) * .025, math.cos(i * .698) * .20, .115) for i in range(9)] + [(0, .255, 0, .18, (1.35, .75, 1.15))], C, .02, 3); [pon(c, tubo([(sin(a) * .345, .15, cos(a) * .29), (sin(a) * .36, .20, cos(a) * .305), (sin(a) * .31, .30, cos(a) * .26)], lambda t: .010 * (1.1 - t)), C2) for a in [i * .35 for i in range(18)]]
    elif Q == "gorra":
        pelo(h, PE, 4, .70, 46, .030, -.15); G, G2 = mat(o["gcol"], "tela", None, .2), mat(o["gcol2"], "tela"); c = grupo(h, 0, .20, -.015, -.10); pon(c, bloque(.71, .29, .62, .17, "", .06, 24), G, 0, .105, 0); pon(c, bola(.026), G2, 0, .255, 0, s=(1, .6, 1))
        pon(c, bloque(.50, .036, .30, .016, "", 0, 18), G2, 0, .0, .40, .16); pon(c, bloque(.47, .012, .27, .005), mat(tono(o["gcol2"], .5), "tela"), 0, -.022, .395, .16); [costura(c, [(-.22, .020 - i * .006, .33 + i * .05), (.22, .020 - i * .006, .33 + i * .05)], mat(o["gcol"], "tela")) for i in range(4)]
        for x in (0,): costura(c, [(x, y, z) for y, z in ((.05, .318), (.13, .312), (.20, .27), (.245, .18), (.252, .05))], G2, .03)
        [pon(c, bola(.012, 10), mat(tono(o["gcol"], .5), "tela"), l * .19, .17, .285, s=(1, 1, .4)) for l in (-1, 1)]; pon(c, bloque(.17, .13, .03, .014), G2, 0, .115, .312); [pon(c, caja(a, b, .014, .004), G, x, y, .330, 0, 0, r) for a, b, x, y, r in ((.018, .085, -.022, .115, -.28), (.018, .085, .022, .115, .28), (.052, .016, 0, .105, 0))]; anillo(c, .358, .312, -.015, .010, mat(tono(o["gcol"], .7), "tela"))
    elif Q == "casco":
        pelo(h, PE, 4, .70, 46, .032, -.3); mil = o.get("escudo"); c = grupo(h, 0, .185, -.02, -.08)
        G = dibujo(CAMU, "camu", .8) if mil else mat(o["gcol"], "liso", .28, .35); pon(c, bloque(.78, .34, .69, .185, "", .05, 26), G, 0, .135, 0)
        if mil:
            GO = mat(0x2a2e20, "goma"); anillo(c, .392, .346, -.02, .020, GO); anillo(c, .396, .350, .05, .017, mat(0x39432a, "tela")); [pon(c, caja(.045, .05, .016, .006), mat(0x39432a, "tela"), x, .05, .356) for x in (-.27, .27)]
            [pon(c, bloque(.19, .115, .09, .035), GO, x, .135, .355) for x in (-.105, .105)]; [pon(c, bloque(.155, .085, .02, .009), mat(0xe8a030, "liso", .08, 0), x, .135, .402) for x in (-.105, .105)]; [pon(c, tubo([(l * .20, .135, .36), (l * .36, .12, .24), (l * .385, .10, 0)], .02), GO) for l in (-1, 1)]
            q = random.Random(7); [pon(c, tubo([(x, .305 - abs(x) * .1, z), (x + q.uniform(-.03, .03), .345, z + .02), (x + q.uniform(-.06, .06), .375, z + .03)], lambda t: .013 * (1.1 - t), 5), mat(q.choice((0x5f8a34, 0x7aa040, 0x486a28)), "tela")) for x, z in [(q.uniform(-.28, .28), q.uniform(-.2, .15)) for _ in range(26)]]
        else:
            pon(c, bloque(.79, .035, .80, .016, "", 0, 20), G, 0, -.02, .06); [pon(c, tubo([(x, .06 + .26 * sin(PI * t / 10) ** .55, .345 - .69 * t / 10) for t in range(11)], .020, 8), G) for x in (-.13, 0, .13)]; pon(c, bloque(.19, .14, .07, .03), mat(0x2a2a30, "goma"), 0, .15, .37); pon(c, cil(.052, .052, .05, 28), mat(0xc8ccd4, "acero"), 0, .15, .415, PI / 2); pon(c, bola(.045), mat(0xfff1c0, "brilla", fuerza=4), 0, .15, .435, s=(1, 1, .45)); anillo(c, .405, .357, .06, .013, mat(0x2a2a30, "goma"))
            pon(c, bloque(.10, .075, .012, .005), mat(0xe0342e, "liso"), .26, .19, .338, -.12, .25); pon(c, caja(.10, .012, .012, .003), mat(0x2a2a30, "liso"), -.25, .20, .342, -.1, -.2, .4)
        [pon(h, tubo([(l * .368, .16, .05), (l * .372, 0, .09), (l * .30, -.22, .13), (l * .10, -.305, .14)], .012), mat(0x2a2420, "goma")) for l in (-1, 1)]
    elif Q == "boina":
        C = mat(o.get("bcol", 0x3f57b0), "tela", None, .15); c = grupo(h, .02, .20, -.02, -.12, 0, -.10); pon(c, bloque(.80, .17, .70, .084, "", 0, 26), C, .035, .115, -.01); anillo(c, .355, .305, .015, .030, mat(0x1c1a22, "goma")); costura(c, [(x, .022, z) for x, _, z in cuadro(.388, .338, 0, 30)], mat(0x6a6a78, "tela"), .03); pon(c, tubo([(.03, .20, 0), (.035, .235, .0), (.055, .25, 0)], .011), C)
        pon(c, cil(.052, .052, .02, 6), mat(0xffc83a, "acero"), -.20, .125, .36, PI / 2, 0, 0); pon(c, cil(.030, .030, .03, 20), mat(0xc22a2a, "liso", .2), -.20, .125, .366, PI / 2)


def cabeza(o, caras=CARAS, prefijo="", boina=False, detras=False, y=1.54):
    h = grupo(None, 0, y, .02, 0, 0, .07 if o.get("zombi") else 0); PARTE[0] = prefijo + "cab"; P = o["piel"]; S = mat(P, "piel"); zo = o.get("zombi"); Q = "boina" if boina else o.get("gorro"); SO = mat(tono(P, .74), "piel")
    pon(h, bloque(.66, .56, .56, .17, "", 0, 34), S)
    for l in (-1, 1): pon(h, bloque(.07, .135, .11, .033), S, l * .345, -.025, -.01); pon(h, bloque(.02, .075, .055, .009), SO, l * .378, -.025, .0)
    z = CAB[2]
    if zo:      # cicatriz con grapas, manchas y nariz mellada
        pon(h, tubo([(.05, .20, z + .0), (.13, .155, z + .002), (.21, .165, z - .02)], .008), mat(0x4a2030, "liso")); [pon(h, tubo([(x - .008, yy + .028, zz + .006), (x + .006, yy - .028, zz + .006)], .0055, 6), mat(0x2c1820, "liso")) for x, yy, zz in ((.075, .19, z), (.115, .165, z), (.155, .158, z - .006), (.192, .162, z - .014))]
        q = random.Random(int(P) % 97); [pon(h, bola(q.uniform(.02, .045)), mat(tono(P, .72), "piel"), *sup(esf(q.uniform(-1, 1) + (0 if q.random() < .7 else 2), q.uniform(-.7, .6)), -.020), s=(1, .8, .6)) for _ in range(9)]; pon(h, bloque(.045, .03, .03, .012), S, 0, -.075, z + .008); [pon(h, bola(.008, 10), mat(0x2c1820, "liso"), l * .012, -.083, z + .024) for l in (-1, 1)]
    else:
        pon(h, bola(.036), S, 0, -.078, z + .012, s=(1.05, .85, .95))
        if not o.get("mascara"): [pon(h, bola(.045), mat((P & 0xff0000) | tono(P, .82) & 0xffff, "piel"), l * .222, -.098, z - .016, s=(1, .62, .18)) for l in (-1, 1)]
        if o.get("pecas"): [pon(h, bola(.0065, 8), mat(tono(P, .62), "liso"), l * x, yy, z - .002) for l in (-1, 1) for x, yy in ((.245, -.052), (.21, -.064), (.228, -.032))]
        if o.get("pintura"): [pon(h, bloque(.085, .02, .012, .005), mat(0x2c3420, "liso", .7), l * .215, -.085 - i * .03, z - .008, 0, l * .3) for l in (-1, 1) for i in range(2)]
    pre = not (detras and Q in ("capucha",)); tocado(h, o, Q) if Q else None
    if Q == "boina" : pelo(h, o["pelo"], 4, .72, 46, .032, -.3)
    if o.get("vend"):
        c = mat(0xeee4d0, "tela", None, .4); [pon(h, tubo([(p[0], .118 + i * .036 + .014 * sin(j * .143 + i), p[2]) for j, p in enumerate(cuadro(.342 - .010 * i, .292 - .010 * i, 0, 44, 3.6))], .022, 8, True), c, 0, .0, 0) for i in range(3)] if Q != "rizos" else [pon(h, tubo([(p[0], .150 + i * .034 + .012 * sin(j * .143 + i), p[2] + .005) for j, p in enumerate(cuadro(.36, .325, 0, 44, 4.5))], .020, 8, True), c) for i in range(2)]
        pon(h, bloque(.075, .07, .02, .008), mat(0xe8dcc4, "tela"), .17, .185 if Q == "rizos" else .155, z + .062 if Q == "rizos" else z + .030, 0, .15, .2); pon(h, bola(.024), mat(0xb8302c, "tela"), .17, .185 if Q == "rizos" else .155, z + .072 if Q == "rizos" else z + .042, s=(1, .8, .3))
    if not detras:
        if o.get("barba"):
            q = random.Random(9); M_ = [mat(tono(o["pelo"], k), "pelo") for k in (1, 1.18, .85)]
            for f, n in ((-.18, 26), (-.42, 24), (-.66, 20)):
                for i in range(n):
                    a = -1.55 + 3.1 * i / (n - 1) + q.uniform(-.05, .05)
                    if abs(a) < (.50 if f > -.4 else .33 if f > -.6 else 0): continue
                    A = sup(esf(a, f), .012); mechon(h, [A, A + Vector((sin(a) * .02, -.05, cos(a) * .035)), A + Vector((sin(a) * .015 + q.uniform(-.02, .02), -.115 - .05 * max(0, cos(a)), cos(a) * .035))], .040, M_[q.choice((0, 0, 1, 2))], .3)
        if o.get("barba") or o.get("bigotito") or o.get("bigote"):
            g_, y_ = (1.55, -.128) if o.get("bigote") else (1.12, -.112) if o.get("barba") else (.8, -.112); M_ = [mat(tono(o["pelo"], k), "pelo") for k in (1, 1.2, .85)]
            for l in (-1, 1):
                for i in range(5): x0 = .006 + i * .016 * g_; mechon(h, [(l * x0, y_ + .012 - i * .003, z + .030), (l * (x0 + .036 * g_), y_ - .002 - i * .004, z + .038 - i * .002), (l * (x0 + .078 * g_), y_ - .012 * g_ - i * .004, z + .026 - i * .003), (l * (x0 + .105 * g_), y_ + (.012 if o.get("bigote") else -.03), z + .012 - i * .003)], .021 * g_, M_[i % 3], .3)
        if o.get("perilla"): [mechon(h, [sup((x, -.235, .28), .006), sup((x, -.27, .26), .02), sup((x * .8, -.30, .22), .035)], .024, mat(tono(o["pelo"], 1 + .1 * (i % 2)), "pelo")) for i, x in enumerate((-.05, -.025, 0, .025, .05))]
    else: return h
    if o.get("gafas"):
        G = mat(o["gafas"], "liso", .2, 0)
        for l in (-1, 1): pon(h, tubo([(l * .128 + p[0], -.018 + p[2], z + .052) for p in cuadro(.096, .108, 0, 36, 3.2)], .0125, 9, True), G); pon(h, tubo([(l * .222, .02, z + .050), (l * .335, .025, z - .03), (l * .372, .02, 0)], .0105, 8), G)
        pon(h, tubo([(-.034, -.01, z + .052), (0, .012, z + .060), (.034, -.01, z + .052)], .011, 8), G)
        if o["gafas"] == 0xf0b030: [pon(h, bola(.014), mat(0xffffff, "liso", .1), l * .215, .075, z + .060) for l in (-1, 1)]
    if o.get("mascara"):
        G, A, N = mat(0x39443e, "goma"), mat(0x9aa49a, "metal"), mat(0x20262a, "goma"); pon(h, bloque(.34, .24, .16, .07), G, 0, -.165, z + .015); pon(h, cil(.062, .066, .07, 28), A, 0, -.165, z + .115, PI / 2); [pon(h, caja(.09, .009, .014, .003), N, 0, -.19 + i * .025, z + .152) for i in range(3)]
        for l in (-1, 1): pon(h, cil(.070, .070, .11, 28), A, l * .185, -.205, z + .055, PI / 2 - .2, 0, -l * .7); pon(h, cil(.052, .052, .012, 28), N, l * .222, -.216, z + .102, PI / 2 - .2, 0, -l * .7); [pon(h, bola(.007, 8), mat(0x50585a, "acero"), l * .222 + cos(k) * .026, -.216 + sin(k) * .026, z + .110) for k in (0, 1.57, 3.14, 4.71)]; pon(h, tubo([(l * .15, -.10, z + .05), (l * .30, -.03, z - .04), (l * .345, .02, .1)], .017), G)
    usa = set(caras.values()); k = o.get("cab", 1)
    for q in {c[0] for c in usa}: ojos(h, o, q, prefijo)
    for q in {c[2] for c in usa}: cejas(h, o, q, prefijo)
    if not o.get("mascara"):
        for q in {c[1] for c in usa}: boca(h, o, q, prefijo)
    return h


# ---------- cuerpo ----------
def calzado(g, x, o):
    col = o.get("bota", 0x6b4428); C = mat(col, "goma", .55, .5); S = mat(0x2a2422 if sum(lin(col)[:3]) > .08 else 0x4a4038, "goma", .8); L = mat(0xe9ddc0, "tela"); C2 = mat(tono(col, .7), "goma", .5)
    pon(g, bloque(.275, .15, .36, .05), C, x, .10, .035); pon(g, bloque(.30, .05, .40, .022), S, x, .027, .04); pon(g, bloque(.24, .075, .12, .035), C2, x, .085, .168)
    for i in range(7): pon(g, caja(.022, .03, .012, .004), mat(0x17130f, "goma"), x - .105 + i * .035, .022, .242)
    if o.get("zapato"): pon(g, bloque(.215, .16, .23, .04), mat(0xe9e2d0 if not o.get("arrugas") else 0xe0a0b8, "tela"), x, .20, -.01); [pon(g, bola(.006, 8), mat(tono(col, 1.7), "liso"), x + cos(a) * .07, .13 + .0 * a, .16 + sin(a) * .04) for a in (0, .8, 1.6, 2.4, 3.1)]
    else: pon(g, bloque(.262, .12, .27, .035), C, x, .20, -.01)
    pon(g, bloque(.12, .13, .03, .012), mat(tono(col, 1.25), "tela"), x, .205, .128, -.22)
    for i in range(3):
        for l in (-1, 1): pon(g, capsula(.0085, .085, 8), L, x, .155 + i * .036, .162 - i * .014, 0, 0, PI / 2 + l * .32); pon(g, toro(.011, .004, 12, 6), mat(0xd8b050, "acero"), x + l * .05, .155 + i * .036, .158 - i * .014)
    for l in (-1, 1): pon(g, toro(.026, .0075, 14, 6), L, x + l * .03, .262, .138, .2, 0, 0, s=(1.2, .75, 1)); pon(g, capsula(.007, .05, 8), L, x + l * .028, .225, .148, 0, 0, l * .5)


def mano(b, l, m, col, x=0, y=-.475, k=1.0):
    g = grupo(b, x, y, .005, 0, 0, 0, k); pon(g, bloque(.185, .10, .205, .045), m); q = mat(tono(col, .66), "piel")
    for i in range(4): pon(g, bloque(.17, .085, .047, .020), m, 0, -.072, -.075 + i * .050)      # dedos, uno a uno
    pon(g, bloque(.065, .105, .070, .028), m, -l * .055, -.015, .118, .3)


def bufanda(g, o):
    c, c2 = mat(o["bufanda"], "tela", None, .1), mat(o["bufanda2"], "tela", None, .1)
    for i, (y, a) in enumerate(((1.205, .30), (1.25, .29), (1.292, .272))): pon(g, tubo([(p[0], y + .012 * sin(j * .285 + i * 2), p[2]) for j, p in enumerate(cuadro(a, .21, 0, 44, 3.4))], .034, 10, True), c if i % 2 == 0 else c2, 0, 0, .015)
    t = grupo(g, -.13, 1.03, .235, -.10, 0, .10); pon(t, bloque(.15, .40, .045, .02), c)
    for i in range(7): pon(t, bloque(.156, .026, .052, .012), c2, 0, .15 - i * .055, 0)
    for i in range(6): pon(t, capsula(.0095, .055, 6), c2 if i % 2 else c, -.062 + i * .025, -.225, 0)
    pon(g, bloque(.13, .11, .08, .032), c, -.12, 1.215, .235, 0, 0, .1)


def mochila(g, o):
    M_, MO, H, A = mat(o["mochila"], "tela", None, .4), mat(tono(o["mochila"], .6), "tela"), None, mat(0xd9d5cc, "acero")
    for l in (-1, 1):
        x = l * .245; pon(g, bloque(.075, .44, .022, .010), M_, x, 1.02, .188, -.02); [costura(g, [(x + e, .82, .200), (x + e, 1.2, .194)], H, .03) for e in (-.027, .027)]; pon(g, bloque(.075, .022, .32, .010), M_, x, 1.24, .02); pon(g, caja(.095, .05, .022, .008), A, x, .97, .203); pon(g, caja(.06, .02, .026, .004), MO, x, .97, .204)
    pon(g, bloque(.54, .52, .22, .07, "saco", .05), M_, 0, .97, -.29); pon(g, bloque(.42, .2, .1, .04), MO, 0, .86, -.42); costura(g, [(-.19, .925, -.472), (.19, .925, -.472)], H); pon(g, cil(.085, .085, .62, 28), mat(0xc0693a, "tela"), 0, 1.29, -.27, 0, 0, PI / 2)
    for x in (-.17, .17): pon(g, toro(.092, .012, 24, 8), MO, x, 1.29, -.27, 0, PI / 2, 0); pon(g, bloque(.05, .42, .02, .008), MO, x, 1.02, -.405); pon(g, caja(.065, .05, .02, .006), A, x, .985, -.418)
    [pon(g, toro(r, .012, 24, 8), mat(0x8a6a3a, "tela"), -.29, .90, -.30, 0, PI / 2, 0) for r in (.07, .085, .10)]


def cuerpo(o):
    """torso, brazos y piernas colgando rectos; quien los gira es la pantalla"""
    g = grupo(); P = o["piel"]; piel = mat(P, "piel"); R = o["ropa"]; pl = "roto" if o.get("roto") else "torso"; A, OR, H = mat(0xd9d5cc, "acero"), mat(0xe8c060, "acero"), mat(0xf0dcae, "tela")
    T = dibujo(CAMU, "camu") if o.get("camu") else dibujo((R, *o["cuadros"]), "cuadros") if o.get("cuadros") else mat(R, "goma", .38, .2) if o.get("chupa") or o.get("trenca") else mat(R, "tela", None, .3 if not o.get("roto") else .9); TO = mat(tono(R, .62), "tela", None, .3); TC = mat(tono(R, 1.25), "tela")
    PA = dibujo((o["pant"], *o["cuadrosP"]), "cuadros", 1.6) if o.get("cuadrosP") else dibujo(CAMU, "camu") if o.get("camu") else mat(o["pant"], "tela", None, .5); PO = mat(tono(o["pant"], .66), "tela"); PC = mat(tono(o["pant"], 1.35), "tela"); q = random.Random(R % 101)
    TM = mat(o["manga"], "tela", None, .25) if o.get("manga") else T; F = .182
    for l in (-1, 1):
        PARTE[0] = "pierna" + ("F" if l < 0 else "B"); x = l * .148; calzado(g, x, o)
        pon(g, bloque(.272, .42, .29, .045, "pierna"), PA, x, .42, 0); pon(g, bloque(.292, .075, .31, .03), PC, x, .262, 0) if not o.get("roto") else [pon(g, caja(.05, q.uniform(.05, .10), .02, .004), PA, x - .10 + i * .05, .215, s_ * .14, 0, 0, q.uniform(-.2, .2)) for i in range(5) for s_ in (1, -1)]
        costura(g, [(x + l * .139, .62, .02), (x + l * .139, .30, .02)]); costura(g, [(x - .12, .292, .158), (x + .12, .292, .158)], None, .03) if not o.get("roto") else None
        if o.get("camu") or o.get("herramientas"): pon(g, bloque(.05, .16, .19, .02), PA if o.get("camu") else PO, x + l * .148, .45, 0); pon(g, bloque(.056, .05, .20, .018), PO, x + l * .149, .525, 0); pon(g, bloque(.20, .13, .035, .016), mat(0x24262a, "goma"), x, .40, .150); pon(g, bloque(.13, .07, .03, .012), mat(0x3a3e40, "goma"), x, .40, .165)
        if o.get("parche") and l < 0: pon(g, bloque(.16, .13, .02, .009), mat(0xb5532f if not o.get("chupa") else 0xd8c840, "tela"), x, .44, .152, 0, 0, .08); remate(g, x, .44, .165, .13, .10, None, .028)
        if o.get("roto"): pon(g, bloque(.12, .10, .012, .005), piel, x + .02, .42 + l * .05, .152, 0, 0, l * .3); [pon(g, capsula(.0045, .12, 5), PC, x + .02, .39 + l * .05 + i * .025, .162, 0, 0, PI / 2 + q.uniform(-.2, .2)) for i in range(4)]
    PARTE[0] = "torso"; pon(g, bloque(.60, .10, .32, .04), PA, 0, .635, 0); pon(g, bloque(.612, .055, .335, .02), mat(0x4a2e1c if not o.get("camu") else 0x39432a, "goma", .5), 0, .675, 0)
    pon(g, bloque(.62, .56, .35, .07, pl, .05, 34), T, 0, .955, 0)
    larga = o.get("bata") or o.get("trenca"); 
    if larga: pon(g, bloque(.655, .24, .385, .05, "torso"), T, 0, .665, 0); costura(g, [(-.30, .565, .196), (.30, .565, .196)])
    elif o.get("camisa") or o.get("peto") or o.get("chaleco") or o.get("roto"): [pon(g, caja(.055, q.uniform(.06, .13), .02, .005), T, -.27 + i * .06, .675, s_ * .175, 0, 0, q.uniform(-.15, .15)) for i in range(10) for s_ in (1, -1)] if o.get("roto") else None
    else:
        pon(g, bloque(.635, .085, .365, .035), TO if not o.get("chupa") else T, 0, .715, 0); canale(g, .318, .184, .715, .055, .007, TC, 90) if not o.get("chupa") and not o.get("delantal") else None
    if o.get("cre") and not o.get("chaleco"):
        pon(g, caja(.034, .46, .012, .004), TO, 0, .965, .181); [pon(g, caja(.013, .009, .010, .002), A, .0065 * (1 if i % 2 else -1), .755 + i * .0195, .190) for i in range(23)]; pon(g, caja(.022, .034, .016, .005), A, 0, 1.165, .195); pon(g, caja(.012, .05, .007, .003), A, 0, 1.125, .200); [costura(g, [(l * .034, .76, .186), (l * .034, 1.17, .181)], None, .03) for l in (-1, 1)]
    if o.get("punto"):      # ochos de punto
        C = mat(o["punto"], "tela"); [pon(g, tubo([(x + .026 * sin(k * .55 + f), .775 + k * .0155, F + .008 + .006 * cos(k * .55 + f)) for k in range(27)], .0105, 7), C) for x in (-.235, -.115, .115, .235) for f in (0, PI)]
    if o.get("botones"): pon(g, caja(.05, .46, .012, .005), TO, 0, .965, F); [(pon(g, cil(.021, .021, .012, 20), mat(o["botones"], "liso", .3), xx, .79 + i * .10, F + .013, PI / 2), pon(g, caja(.018, .004, .006, 0), mat(tono(o["botones"], .4), "liso"), xx, .79 + i * .10, F + .021, 0, 0, .7)) for i in range(4) for xx in ((-.075, .075) if o.get("delantal") else (0,))]
    if o.get("bols"):
        for l in (-1, 1): x = l * .175; pon(g, bloque(.17, .16, .035, .015), T, x, .835, .183); pon(g, bloque(.185, .06, .03, .013), TO, x, .912, .199); pon(g, cil(.015, .015, .012, 16), OR, x, .902, .218, PI / 2); costura(g, [(x - .068, .885, .204), (x - .068, .772, .204), (x + .068, .772, .204), (x + .068, .885, .204)], None, .027)
    if o.get("chapa"): pon(g, cil(.036, .036, .012, 24), mat(0xf2c12e, "liso", .25), .17, 1.055, .188, PI / 2); [pon(g, bola(.006, 8), mat(0x222222, "liso"), .17 + e, 1.063, .196) for e in (-.012, .012)]; pon(g, toro(.015, .003, 12, 6, PI), mat(0x222222, "liso"), .17, 1.052, .195, 0, 0, PI)
    if o.get("capu"):
        pon(g, bloque(.50, .15, .26, .07), TO, 0, 1.225, -.09, .1) if o.get("gorro") != "capucha" else None; anillo(g, .20, .165, 1.235, .042, T, 0, .02, -.10); [(pon(g, capsula(.0095, .16, 8), H, l * .075, 1.10, .193, .02, 0, l * .06), pon(g, cil(.012, .012, .03, 12), A, l * .080, 1.012, .196)) for l in (-1, 1)] if not o.get("trenca") else None
    if o.get("trenca"): pon(g, caja(.07, .60, .014, .006), TO, 0, .88, .188); [(pon(g, tubo([(-.10, y, .195), (0, y + .012, .205), (.10, y, .195)], .008), mat(0x4a2e1c, "goma")), pon(g, capsula(.016, .06, 10), mat(0xe8cf9a, "madera"), .0, y + .008, .213, 0, 0, PI / 2)) for y in (.70, .83, .96, 1.09)]; pon(g, bloque(.63, .02, .36, .008), mat(0xe8e8ee, "acero", .25), 0, .985, 0)
    if o.get("chupa"):
        for l in (-1, 1): pon(g, bloque(.13, .26, .03, .012), T, l * .105, 1.08, .182, -.05, 0, l * .42); pon(g, bloque(.12, .10, .035, .014), T, l * .115, 1.205, .175, -.2, 0, l * -.25); [pon(g, cil(.004, .012, .022, 10), A, l * (.09 + (i % 3) * .035), 1.15 + (i // 3) * .035 + (i % 3) * .008, .205, PI / 2) for i in range(6)]
        [pon(g, caja(.013, .009, .010, .002), A, .05 - i * .0035 + .0065 * (1 if i % 2 else -1), .75 + i * .0195, .187) for i in range(20)]; pon(g, bloque(.16, .012, .012, .004), A, -.18, .88, .185, 0, 0, .35); pon(g, bloque(.16, .012, .012, .004), A, .20, .84, .185, 0, 0, -.35); pon(g, cil(.034, .034, .012, 24), mat(0xe0342e, "liso", .3), .205, 1.0, .186, PI / 2); pon(g, cil(.026, .026, .012, 24), mat(0xf4f0e4, "liso", .3), .235, .935, .186, PI / 2); pon(g, caja(.20, .10, .012, .004), mat(0xf0ece0, "tela"), 0, 1.12, .172)
        pon(g, tubo([(-.10, .685, .18), (-.2, .60, .20), (-.29, .67, .15)], .009), A); [pon(g, cil(.004, .012, .022, 10), A, -.26 + i * .047, .675, .175, PI / 2) for i in range(12)]
    if o.get("camisa"):
        W = mat(0xf2ede2 if not o.get("zombi") else 0xb8ae98, "tela"); C = mat(o["corbata"], "tela"); pon(g, bloque(.20, .40, .02, .008), W, 0, 1.03, .172); [pon(g, bloque(.12, .40, .028, .012), T, l * .135, 1.03, .184, 0, 0, l * .16) for l in (-1, 1)]; [pon(g, bloque(.085, .07, .03, .012), T, l * .175, 1.13, .19, 0, 0, l * -.5) for l in (-1, 1)]
        [pon(g, bloque(.12, .055, .05, .018), W, l * .075, 1.225, .17, -.2, 0, l * -.35) for l in (-1, 1)]; pon(g, bloque(.062, .06, .045, .018), C, 0, 1.195, .195); pon(g, bloque(.078, .30, .022, .010, "", -.25), C, 0 if not o.get("roto") else .02, 1.02, .196, 0, 0, 0 if not o.get("roto") else .15); [pon(g, caja(.08, .014, .012, .003), mat(tono(o["corbata"], 1.7), "tela"), 0, .92 + i * .055, .205, 0, 0, .5) for i in range(5)] if not o.get("roto") else None
        [pon(g, cil(.017, .017, .012, 18), mat(0x1a1a22, "liso", .3), 0, y, .192, PI / 2) for y in (.75, .82)]; [costura(g, [(l * .10, .72, .185), (l * .06, .86, .188)], mat(tono(R, 1.6), "tela")) for l in (1,)]; [pon(g, bloque(.16, .035, .025, .01), TO, l * .19, .80, .184) for l in (-1, 1)]; pon(g, bloque(.085, .05, .015, .006), mat(0xf0f0f0, "tela"), .20, 1.045, .196, 0, 0, .08) if not o.get("roto") else None
    if o.get("credencial"): [pon(g, tubo([(l * .12, 1.2, .185), (l * .10, 1.05, .212), (.0, .90, .218)], .007, 6), mat(0x2a9a8a, "tela")) for l in (-1, 1)]; pon(g, bloque(.10, .13, .012, .005), mat(0xf6f6f2, "liso", .2), 0, .85, .220); pon(g, caja(.10, .03, .014, .003), mat(0x2a9a8a, "liso"), 0, .90, .221); pon(g, caja(.04, .045, .014, .003), mat(0xc09070, "liso"), -.018, .853, .221); [pon(g, caja(.05, .007, .014, 0), mat(0x707078, "liso"), .012, .815 - i * .012, .221) for i in range(2)]
    if o.get("cuadros") and o.get("peto"):
        D, D2 = mat(o["pant"], "tela", None, .4), mat(tono(o["pant"], .66), "tela"); pon(g, bloque(.64, .20, .372, .05, "torso"), D, 0, .745, 0); pon(g, bloque(.40, .27, .035, .016), D, 0, .945, .185); remate(g, 0, .945, .205, .36, .235); pon(g, bloque(.22, .13, .025, .011), D, 0, .925, .205); remate(g, 0, .925, .220, .19, .10, None, .026); pon(g, bloque(.02, .11, .02, .008), mat(0xe8a030, "madera"), .05, 1.0, .214); pon(g, capsula(.009, .10, 8), mat(0xe0e0e0, "acero"), .01, 1.0, .214)
        for l in (-1, 1): pon(g, tubo([(l * .165, 1.05, .205), (l * .185, 1.18, .19), (l * .19, 1.255, .08), (l * .18, 1.24, -.10), (l * .12, 1.0, -.195)], .026, 8), D); pon(g, bloque(.075, .06, .02, .008), OR, l * .165, 1.045, .218); pon(g, bloque(.13, .12, .03, .012), D2, l * .24, .76, .19)
        anillo(g, .19, .15, 1.225, .034, mat(0xb8382c, "tela"), 0, .02, .10); pon(g, bloque(.17, .13, .03, .012), mat(0xb8382c, "tela"), 0, 1.165, .195, 0, 0, PI / 4)
    if o.get("bata"):
        pon(g, bloque(.19, .44, .02, .008), mat(0x3f8f9c, "tela"), 0, 1.01, .175); [pon(g, bloque(.115, .42, .03, .012), T, l * .13, 1.02, .186, 0, 0, l * .17) for l in (-1, 1)]; [pon(g, bloque(.10, .07, .032, .012), T, l * .165, 1.12, .194, 0, 0, l * -.5) for l in (-1, 1)]; [pon(g, bloque(.18, .17, .03, .012), T, l * .19, .70, .20) for l in (-1, 1)]; [remate(g, l * .19, .70, .218, .15, .14, mat(0xc8c0b0, "tela"), .028) for l in (-1, 1)]
        N = mat(0x24303c, "goma"); [pon(g, tubo([(l * .06, 1.27, .12), (l * .125, 1.16, .205), (l * .10, 1.0, .218), (0, .90, .222)], .0115, 8), N) for l in (-1, 1)]; pon(g, tubo([(0, .90, .222), (.02, .84, .222), (.06, .80, .222)], .0115, 8), N); pon(g, cil(.040, .040, .022, 24), A, .065, .785, .225, PI / 2); pon(g, cil(.028, .028, .026, 24), mat(0xc8ccd4, "liso", .2), .065, .785, .226, PI / 2)
        pon(g, bloque(.13, .12, .022, .009), T, .195, .97, .196); [pon(g, capsula(.0085, .075, 8), mat(c, "liso", .3), .165 + i * .028, 1.04, .205) for i, c in enumerate((0xd42a28, 0x2460c8, 0x2a2a30))]; pon(g, caja(.065, .022, .012, .003), mat(0xd42a28, "liso"), -.20, 1.0, .205); pon(g, caja(.022, .065, .012, .003), mat(0xd42a28, "liso"), -.20, 1.0, .205); [pon(g, cil(.015, .015, .01, 16), mat(0xb0a898, "liso"), .0, .66 + i * .08, .20, PI / 2) for i in range(2)]
    if o.get("delantal"):
        c, c2 = mat(0xc83a2e, "tela", None, .5), mat(0x9c2a22, "tela"); pon(g, bloque(.56, .30, .03, .013), c, 0, .70, .196); pon(g, bloque(.36, .20, .03, .013), c, 0, .92, .204); pon(g, bloque(.66, .05, .39, .018), c2, 0, .83, 0); remate(g, 0, .70, .214, .53, .27); pon(g, bloque(.30, .13, .03, .012), c2, 0, .66, .212); costura(g, [(0, .60, .23), (0, .72, .23)]); pon(g, capsula(.012, .20, 8), mat(0xb8864a, "madera"), -.09, .76, .218, 0, 0, .12); pon(g, bloque(.075, .10, .02, .009), mat(0xb8864a, "madera"), -.105, .88, .225, 0, 0, .12)
        [pon(g, bola(r), mat(0x6a1c14, "tela"), x, y, .210, s=(1, .8, .15)) for x, y, r in ((.17, .90, .022), (.20, .62, .03), (-.22, .75, .02))]; anillo(g, .18, .15, 1.24, .034, mat(0x2a9a6a, "tela"), 0, .02, .10); [pon(g, bloque(.10, .055, .035, .015), mat(0x2a9a6a, "tela"), l * .05, 1.165, .195, 0, 0, l * -.6) for l in (-1, 1)]; [pon(g, bloque(.10, .05, .04, .016), T, l * .16, 1.235, .13, 0, 0, l * -.3) for l in (-1, 1)]
    if o.get("letra"): [pon(g, bloque(a, b, .025, .008), mat(0xf6f2ea, "tela"), .185 + x, 1.0 + y, .190) for a, b, x, y in ((.034, .15, -.04, 0), (.10, .034, 0, .058), (.10, .034, 0, -.058), (.08, .032, 0, 0))]; [pon(g, bloque(.19, .16, .02, .008), TO, l * .18, .80, .180, 0, 0, l * .15) for l in (-1, 1)]; [pon(g, cil(.013, .013, .01, 14), H, l * .1, .84, .196, PI / 2) for l in (-1, 1)]
    if o.get("rayas"): [pon(g, bloque(.632, .045, .366, .018), mat(o["rayas"], "tela", None, .8), 0, y, 0) for y in (.86, 1.06)]
    if o.get("chaleco"):
        c = dibujo(CAMU[1:] + CAMU[:1], "camu") if o.get("camu") else mat(o["chaleco"], "tela", None, .25); c2 = mat(0x39432a if o.get("camu") else 0xe8e8ee, "tela" if o.get("camu") else "acero", .8 if o.get("camu") else .25); [pon(g, bloque(.27, .46, .39, .06, "torso"), c, l * .19, .955, 0) for l in (-1, 1)]; pon(g, bloque(.62, .44, .10, .05), c, 0, .955, -.155)
        if o.get("camu"):
            pon(g, bloque(.44, .26, .04, .018), c, 0, 1.04, .195); [pon(g, caja(.46, .016, .012, .004), c2, 0, .95 + i * .045, .217) for i in range(5)]; [(pon(g, bloque(.125, .15, .07, .022), mat(0x4a5a30, "tela"), x, .81, .215), pon(g, bloque(.13, .055, .078, .018), mat(0x39432a, "tela"), x, .87, .216), pon(g, cil(.011, .011, .01, 12), A, x, .853, .259, PI / 2)) for x in (-.21, -.07, .07, .21)]
            pon(g, bloque(.075, .14, .05, .015), mat(0x24262a, "goma"), .20, 1.05, .225); pon(g, capsula(.007, .16, 6), mat(0x24262a, "goma"), .22, 1.18, .22); pon(g, bloque(.12, .045, .014, .005), mat(0xd8b050, "tela"), -.14, 1.115, .22)
        else:
            [pon(g, bloque(.275, .042, .400, .016), c2, l * .19, y, 0) for y in (.80, .93) for l in (-1, 1)]; [pon(g, bloque(.045, .24, .02, .008), c2, l * .20, 1.07, .196) for l in (-1, 1)]; [costura(g, [(l * .068, .74, .200), (l * .068, 1.16, .198)], mat(0xe07a28, "tela")) for l in (-1, 1)]; pon(g, bloque(.085, .11, .035, .012), mat(0x24262a, "goma"), .19, 1.06, .21); pon(g, bola(.013), mat(0x5aff6a, "brilla", fuerza=3), .205, 1.09, .23)
    if o.get("herramientas"): c = mat(0x7a4c26, "goma"); pon(g, bloque(.66, .065, .385, .022), c, 0, .70, 0); pon(g, bloque(.10, .08, .03, .01), OR, 0, .70, .20); [pon(g, bloque(.13, .15, .07, .022), c, l * .20, .655, .205) for l in (-1, 1)]; pon(g, capsula(.014, .17, 8), mat(0xd8a050, "madera"), -.21, .76, .215, 0, 0, .1); pon(g, bloque(.11, .045, .045, .012), A, -.22, .855, .215, 0, 0, .1); pon(g, capsula(.012, .09, 8), mat(0xd42a28, "liso", .3), .18, .76, .215); pon(g, capsula(.010, .10, 8), mat(0xe8c020, "liso", .3), .22, .755, .215)
    elif o.get("cint"): pon(g, bloque(.105, .085, .03, .012), OR, 0, .675, .19) if o.get("camu") or o.get("chupa") else None
    if o.get("farol"): f = grupo(g, .22, .60, .235); [pon(f, cil(.045, .045, .02, 20), mat(0x8a3a24, "metal"), 0, y, 0) for y in (-.06, .06)]; pon(f, cil(.034, .034, .10, 20), mat(0xffb850, "brilla", fuerza=4), 0, 0, 0); [pon(f, capsula(.004, .11, 6), A, cos(a) * .04, 0, sin(a) * .04) for a in (.4, 1.9, 3.5, 5)]; pon(f, toro(.034, .005, 16, 6, PI), A, 0, .07, 0); pon(g, tubo([(-.30, 1.2, .16), (0, 1.0, .213), (.29, .74, .19)], .017), mat(0x9a7a4a, "tela"))
    if o.get("roto"): [(pon(g, bloque(.13, .08, .012, .005), piel, x, y, .183, 0, 0, r), [pon(g, capsula(.0045, .11, 5), TC, x, y - .025 + i * .022, .192, 0, 0, PI / 2 + q.uniform(-.3, .3)) for i in range(3)]) for x, y, r in ((.19, .84, .4), (-.20, .90, -.3))]; [pon(g, bola(.035), mat(0x3a2c22, "tela"), x, y, .182, s=(1, .7, .12)) for x, y in ((-.1, .78), (.22, 1.08), (.05, 1.02))]
    if o.get("bufanda"): bufanda(g, o)
    if o.get("mochila"): mochila(g, o)
    elif not o.get("capu") and not o.get("bufanda") and not o.get("camisa") and not o.get("delantal") and not o.get("peto"): anillo(g, .19, .155, 1.235, .034, T if not o.get("chaleco") else TO, 0, .02, -.05)
    pon(g, cil(.12, .13, .12, 28), piel, 0, 1.27, 0)
    for l in (-1, 1):
        PARTE[0] = "brazo" + ("F" if l < 0 else "B"); b = grupo(g, l * .425, 1.17, 0, 0, 0, l * .06); corta = o.get("roto") and l > 0
        if corta: pon(b, bloque(.215, .24, .25, .055, "roto"), TM, 0, -.08, 0); [pon(b, caja(.045, q.uniform(.06, .11), .016, .004), TM, -.08 + i * .04, -.215, s_ * .118, 0, 0, q.uniform(-.2, .2)) for i in range(5) for s_ in (1, -1)]; pon(b, bloque(.175, .30, .20, .05), piel, 0, -.28, 0); pon(b, tubo([(-.06, -.30, .104), (.05, -.33, .104)], .006), mat(0x4a2030, "liso")); [pon(b, capsula(.004, .03, 6), mat(0x2c1820, "liso"), -.04 + i * .03, -.31 - i * .008, .108) for i in range(3)]
        else:
            pon(b, bloque(.215, .46, .25, .055, "manga", .02, 30), TM, 0, -.19, 0); PU = mat(o["gcol"], "tela") if o.get("letra") else TO
            pon(b, bloque(.232, .085, .265, .035), PU if not o.get("camu") else T, 0, -.415, 0); [pon(b, p_, TC, *c_) for p_, c_ in [(capsula(.0065, .055, 8), (x, -.415, z)) for x, _, z in cuadro(.115, .132, 0, 36, 6)]] if not (o.get("camu") or o.get("chupa") or o.get("camisa") or o.get("bata") or o.get("trenca")) else None
            costura(b, [(l * .1, 0, .08), (l * .108, -.36, .08)])
            if o.get("letra"): [pon(b, bloque(.226, .028, .260, .012), mat(o["gcol"], "tela"), 0, y, 0) for y in (-.05, -.11)]
            if o.get("rayas"): pon(b, bloque(.232, .045, .266, .018), mat(o["rayas"], "tela", None, .8), 0, -.11, 0)
            if o.get("chaleco") and not o.get("camu"): pon(b, bloque(.232, .045, .266, .018), mat(0xe8e8ee, "acero", .25), 0, -.20, 0)
            if o.get("camisa"): pon(b, bloque(.215, .035, .248, .014), mat(0xf2ede2, "tela"), 0, -.462, 0); [pon(b, bola(.010, 10), OR, l * .118, -.415, -.05 + i * .035) for i in range(3)]
            if o.get("punto"): [pon(b, tubo([(.026 * sin(k * .55 + f), -.36 + k * .0155, .134 + .006 * cos(k * .55 + f)) for k in range(22)], .0095, 7), mat(o["punto"], "tela")) for f in (0, PI)]
            if o.get("chupa"): pon(b, bloque(.24, .05, .28, .02), T, 0, -.32, 0); pon(b, caja(.05, .04, .02, .005), A, 0, -.32, .145); [pon(b, cil(.004, .013, .026, 10), A, -.06 + i * .06, .055, z, 0, 0, 0) for i in range(3) for z in (-.05, .05)]
            if l < 0 and (o.get("chapa") or o.get("trenca") or o.get("camu")): pon(b, bloque(.02, .12, .13, .008), mat(0x2a6f80 if not o.get("camu") else 0x39432a, "tela"), l * .112, -.11, .0); pon(b, toro(.032, .007, 18, 6), mat(0xf2c12e, "tela"), l * .124, -.11, 0, 0, PI / 2, 0)
            if o.get("bata") and l < 0: pon(b, bloque(.236, .075, .27, .02), mat(0xf4f0e6, "tela"), 0, -.12, 0); pon(b, caja(.05, .016, .01, .002), mat(0xd42a28, "liso"), 0, -.12, .138); pon(b, caja(.016, .05, .01, .002), mat(0xd42a28, "liso"), 0, -.12, .138)
        gu = o.get("guantes"); mano(b, l, mat(gu, "goma", .55) if gu else piel, gu or P)
        if gu and not o.get("bata"): pon(b, bloque(.215, .05, .245, .02), mat(tono(gu, .7), "goma"), 0, -.452, 0)
        if o.get("camisa") and l > 0 and not o.get("roto"): pon(b, bloque(.20, .03, .225, .012), mat(0x2a2a30, "goma"), 0, -.482, 0)
        if o.get("escudo") and l > 0:
            PARTE[0] = "escudo"; e = grupo(g, .40, .70, .34); m = mat(0x2f4c80, "metal", .35); pon(e, bloque(.60, .92, .07, .034, "", 0, 24), m); pon(e, bloque(.63, .95, .04, .019), mat(0x1c2230, "goma"), 0, 0, -.02); pon(e, bloque(.42, .15, .05, .02), mat(0x9fc8e8, "liso", .06, 0), 0, .26, .02); [pon(e, capsula(.008, .40, 6), mat(0x4a5a70, "acero"), 0, .215 + i * .09, .05, 0, 0, PI / 2) for i in range(2)]
            pon(e, cil(.13, .13, .03, 6), mat(0xffc83a, "acero"), 0, -.08, .045, PI / 2); pon(e, bloque(.10, .10, .05, .02), mat(0x2f4c80, "metal"), 0, -.08, .05, 0, 0, PI / 4); [pon(e, bola(.014, 10), A, x, y_, .036) for x in (-.26, .26) for y_ in (-.41, -.2, .02, .24, .41)]; [pon(e, tubo([(-.2 + i * .13, -.30 + i * .03, .037), (-.12 + i * .13, -.36 + i * .05, .037)], .004, 5), mat(0xb8c4d8, "acero")) for i in range(4)]
    return g


def portero():
    """el de siempre: bigotón, boina granate y chaleco. Solo de cintura para arriba (lo demás lo tapa el mostrador)"""
    o = dict(ropa=0x4b6336, piel=0xdc9668, pelo=0x43260f, gorro="boina", bcol=0x9c1f2c, iris=0x6a4424, bigote=1, boca=(-.205, CAB[2] - .008)); g = grupo(); B = mat(o["ropa"], "tela", None, .3); BO = mat(tono(o["ropa"], .62), "tela"); BC = mat(tono(o["ropa"], 1.25), "tela"); C, C2 = mat(0x2e3a22, "tela", None, .4), mat(0x3f4e2e, "tela"); S = mat(o["piel"], "piel"); A, OR = mat(0xd9d5cc, "acero"), mat(0xe8c060, "acero"); N = mat(0x1c1c20, "goma")
    PARTE[0] = "torso"; pon(g, bloque(.94, 1.25, .54, .11, "torso", .06, 40), B, 0, .345, 0); [pon(g, bloque(.42, .95, .60, .09, "torso", .04, 34), C, l * .275, .375, 0) for l in (-1, 1)]; pon(g, bloque(.9, .9, .16, .06), C, 0, .37, -.22)
    pon(g, caja(.06, .92, .02, .006), BO, 0, .40, .276); [pon(g, caja(.022, .013, .014, .003), A, .010 * (1 if i % 2 else -1), .0 + i * .028, .290) for i in range(29)]; [costura(g, [(l * .085, .0, .306), (l * .085, .80, .300)], None, .04, .006) for l in (-1, 1)]
    for l in (-1, 1):
        x = l * .27; pon(g, bloque(.28, .24, .09, .03), C2, x, .30, .325); pon(g, bloque(.30, .09, .09, .028), BO, x, .425, .335); pon(g, cil(.022, .022, .016, 18), OR, x, .405, .385, PI / 2); remate(g, x, .285, .374, .24, .17, None, .04); pon(g, bloque(.12, .34, .03, .012), C2, l * .34, .73, .30, -.08); [costura(g, [(l * .34 + e, .58, .325), (l * .34 + e, .88, .30)], None, .035) for e in (-.04, .04)]
    pon(g, bloque(.23, .085, .02, .008), mat(0xf0bc2c, "tela"), .24, .57, .318); [pon(g, caja(.020, .040, .010, .002), N, .16 + i * .032, .57, .331) for i in range(6)]; pon(g, bloque(.10, .20, .07, .02), N, -.24, .62, .34); [pon(g, caja(.07, .008, .01, 0), mat(0x55555c, "goma"), -.24, .59 + i * .02, .378) for i in range(4)]; pon(g, bola(.011), mat(0xff4030, "brilla", fuerza=4), -.215, .695, .372); pon(g, capsula(.010, .24, 8), N, -.275, .82, .34); pon(g, tubo([(-.24, .52, .35), (-.18, .44, .37), (-.10, .50, .34), (-.05, .62, .30)], .009), N)
    [pon(g, bloque(.036, .07, .016, .006), mat(c, "tela"), .20 + i * .04, .67, .312) for i, c in enumerate((0xc22a2a, 0x2460c8, 0xf0bc2c))]; [pon(g, cil(.020, .020, .012, 6), OR, .20 + i * .04, .625, .318, PI / 2) for i in range(3)]
    [pon(g, tubo([(p[0], .985 + i * .042, p[2]) for p in cuadro(.25 - i * .008, .215, 0, 44, 3.2)], .038, 10, True), B if i % 2 else BO, 0, 0, .02) for i in range(3)]; canale(g, .285, .25, 1.03, .10, .009, BC, 60); pon(g, cil(.17, .18, .16, 28), S, 0, 1.08, 0)
    def brazo(l, m, parte):
        PARTE[0] = parte; a = grupo(g, l * PH, PHY + .04, .02); pon(a, bloque(.30, .58, .34, .08, "manga", .02, 32), B, 0, -.21, 0); pon(a, bloque(.325, .10, .365, .045), BO, 0, -.49, 0); [pon(a, capsula(.0085, .07, 8), BC, x, -.49, z) for x, _, z in cuadro(.162, .184, 0, 40, 6)]; costura(a, [(l * .14, .02, .10), (l * .15, -.42, .10)], None, .04, .006)
        pon(a, bloque(.325, .13, .365, .04), mat(0xc22a2a, "tela"), 0, -.10, 0); pon(a, bloque(.15, .075, .02, .008), mat(0xf4f0e4, "tela"), 0, -.10, .185); [pon(a, caja(.012, .045, .012, .002), N, -.045 + i * .022, -.10, .196) for i in range(5)]
        pon(a, bloque(.255, .14, .28, .06), S, 0, -.585, 0); D = lambda x, y, z, al=.13, rx=0, rz=0, gr=.062: pon(a, bloque(gr, al, gr, .026), S, x, y, z, rx, 0, rz)
        if m == "p": D(0, -.725, .05, .19); [D(x, -.645, .10, .10, .5) for x in (.068, -.066)]; D(-.135, -.60, .06, .12, 0, .7)
        elif m == "m": [D(-.10 + i * .068, -.715 + abs(i - 1.5) * .014, .02, .17, 0, (i - 1.5) * .13) for i in range(4)]; D(-.17, -.60, .03, .15, 0, 1.0)
        elif m == "t": [D(0, -.545 - i * .062, .135, .15, 0, PI / 2) for i in range(3)]; D(-.19, -.565, .05, .19, 0, PI / 2 + .1, .07)
        else: [D(0, -.675, -.105 + i * .068, .11) if False else pon(a, bloque(.23, .11, .063, .026), S, 0, -.675, -.10 + i * .067) for i in range(4)]; D(-l * .08, -.605, .165, .14, .3, 0, .075)
    brazo(1, "n", "brazoB")
    for m in "npmt": brazo(-1, m, "brazoF:" + m)
    h = cabeza(o, CP); h.location = (0, 1.44, .05); h.scale = (1.24, 1.24, 1.24); PARTE[0] = "cab"; pon(h, bloque(.075, .022, .014, .006), mat(0xf0dcc0, "tela"), .24, -.035, CAB[2] - .012, 0, .3, .35)
    return g


CP = {k: CARAS[k] for k in "nchHoeEtfm"}
def maquina(t, f):
    V = dibujo(CAMU, "camu", .45); V2 = mat(0x3f5524, "metal", .55, .6); N = mat(0x1e1e24, "goma"); A = mat(0x59626e, "acero", .45); g = grupo(); PARTE[0] = "todo"
    est = lambda x, y, z, e: pon(g, torno([(0, 0), (.5, 0), (.5, .06), (0, .06)], 5), mat(0xf4d060, "tela"), x, y, z, PI / 2, 0, 0, s=e)
    if t == "tanque":
        for l in (-1, 1):
            o = pon(g, capsula(.42, 2.5), N, 0, .44, l * .78, 0, 0, PI / 2, s=(1, 1, .8))
            for i in range(30): u = i / 30 * (5 + 2 * PI * .42) + f * .09; L_ = 2.5; per = 2 * L_ + 2 * PI * .43; u = (i + f * .5) / 30 * per; x, y, an = (-1.25 + u, .44 + .43, 0) if u < L_ else ((1.25 + .43 * math.sin((u - L_) / .43), .44 + .43 * math.cos((u - L_) / .43), -(u - L_) / .43) if u < L_ + PI * .43 else ((1.25 - (u - L_ - PI * .43), .01, PI) if u < 2 * L_ + PI * .43 else (-1.25 - .43 * math.sin((u - 2 * L_ - PI * .43) / .43), .44 - .43 * math.cos((u - 2 * L_ - PI * .43) / .43), PI - (u - 2 * L_ - PI * .43) / .43))); pon(g, caja(.13, .05, .52, .012), mat(0x34343c, "metal", .6), x, y, l * .82, 0, 0, an)
            for i in range(5): pon(g, cil(.27, .27, .14, 28), A, -1.2 + i * .6, .42, l * 1.05, PI / 2, 0, 0); pon(g, cil(.09, .09, .2, 6), V2, -1.2 + i * .6, .42, l * 1.08, PI / 2 + f, 0, 0)
            pon(g, caja(3.25, .07, .62, .03), V, 0, .95, l * .86); [pon(g, caja(.42, .24, .28, .03), V2, x, 1.09, l * .92) for x in (-1.1, -.5)]
        pon(g, caja(3.05, .62, 1.3, .1), V, 0, 1.0, 0); pon(g, caja(.95, .5, 1.36, .06), V2, 1.35, .92, 0, 0, 0, -.5); pon(g, torno([(0, 0), (.95, 0), (1.02, .16), (.92, .42), (.6, .62), (0, .66)], 40), V, -.15, 1.28, 0, s=(1.1, 1, .82)); pon(g, caja(.5, .4, .62, .09), V2, .82, 1.6, 0)
        k = f * .5; pon(g, cil(.12, .15, 1.8), V2, 1.75 - k, 1.68, 0, 0, 0, -PI / 2 + .08); pon(g, cil(.2, .2, .34), N, 2.7 - k, 1.76, 0, 0, 0, -PI / 2 + .08); pon(g, cil(.32, .34, .16), V2, -.35, 1.99, 0); pon(g, toro(.24, .03), A, -.35, 2.08, 0, PI / 2); est(-.05, 1.56, .82, .62); pon(g, cil(.016, .02, 1.5), N, -.95, 2.4, -.3); pon(g, plano(.62, .36), mat(0xd2342c, "tela"), -1.27, 2.95, -.3); pon(g, bola(.13), mat(0xfff0c0, "brilla", fuerza=6), 1.52, 1.2, .62, s=(.5, 1, 1)); pon(g, bola(.13), mat(0xfff0c0, "brilla", fuerza=6), 1.52, 1.2, -.5, s=(.5, 1, 1))
        [pon(g, bola(.022, 10), A, -1.4 + i * .2, 1.24, .655) for i in range(14)]; [pon(g, bola(.022, 10), A, -1.4 + i * .2, .80, .655) for i in range(14)]; [pon(g, bola(.024, 10), A, -.15 + 1.06 * cos(a), 1.40, .80 * sin(a) + .02) for a in [i * PI / 12 for i in range(13)]]
        pon(g, caja(.26, .36, .14, .03), mat(0x8a3424, "metal"), -1.32, 1.52, .52); pon(g, caja(.10, .03, .05, .01), mat(0x8a3424, "metal"), -1.32, 1.72, .52); pon(g, cil(.13, .13, .9, 28), mat(0x8a7a50, "tela"), -1.1, 1.42, .15, PI / 2); [pon(g, toro(.135, .016, 24, 8), N, -1.1, 1.42, z) for z in (-.15, .42)]
        [pon(g, tubo([(x, 1.10, .66), (x + .02, 1.30, .74), (x + .16, 1.30, .74), (x + .18, 1.10, .66)], .016), A) for x in (1.42,)]; pon(g, tubo([(.2 + .09 * i, .98 - .10 * sin(PI * i / 10), .70) for i in range(11)], .022), mat(0x9a7a4a, "tela")); [pon(g, caja(.16, .26, .10, .02), V2, x, 1.62, .72) for x in (-.62, -.42)]
    else:
        pon(g, bola(.95, 48), V, 0, 1.3, 0, s=(1.3, .9, .85)); pon(g, bola(.86, 48), mat(0x8fd0ea, "liso", .06, 0), .50, 1.40, .04, s=(1.02, .74, .86)); [pon(g, toro(.74, .03, 40, 8), V2, x, 1.4, .04, 0, PI / 2, 0, s=(1, .85, 1)) for x in (.52,)]; pon(g, torno([(0, 0), (.30, 0), (.22, 1.0), (.14, 2.2), (0, 2.3)]), V, -.95, 1.42, 0, 0, 0, PI / 2 - .1); pon(g, caja(.52, .8, .08, .03), V2, -3.0, 1.92, 0, 0, 0, .35); pon(g, caja(.3, .06, 1.0, .02), V2, -2.7, 1.66, 0)
        for l in (-1, 1): pon(g, capsula(.055, 2.1), N, .1, .22, l * .55, 0, 0, PI / 2); [pon(g, cil(.036, .036, .5), N, x, .47, l * .5, l * .2) for x in (-.5, .6)]
        pon(g, cil(.09, .12, .5), N, 0, 2.3, 0); pon(g, cil(.16, .16, .12), A, 0, 2.52, 0); est(-.42, 1.3, .80, .56); pon(g, bola(.09), mat(0xff3020, "brilla", fuerza=8), -.2, .45, .3); pon(g, bola(.12), mat(0xfff0c0, "brilla", fuerza=8), 1.0, .72, .3); [pon(g, bola(.018, 10), A, -.95 - i * .2, 1.42 + i * .02 + .02, .27 - i * .017) for i in range(10)]; pon(g, caja(.62, .52, .04, .02), V2, -.35, 1.15, .80); pon(g, caja(.10, .03, .05, .01), A, -.12, 1.15, .84); pon(g, cil(.10, .10, .55, 24), mat(0x3a3e44, 'metal'), .25, .62, .70, 0, 0, PI / 2 - .05)
    return g
