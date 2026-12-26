"""Personajes por piezas (torso, brazos, piernas y cabezas con distintas caras) para moverlos como marionetas."""
from comun import *

PIEL = [0xf0b48c, 0xd08a58, 0x8a5234, 0xf4c8a8, 0xba7646, 0x60371f]
GENTE = [
    dict(ropa=0xc8452e, piel=PIEL[0], pelo=0x5b3018, gorro="lana", gcol=0x1f6d78, gcol2=0xeccf90, mochila=0x55652f, iris=0x3d7a4a, cre=1),
    dict(ropa=0x7e55b0, piel=PIEL[3], pelo=0xdcd8e4, gorro="moño", gafas=1, bufanda=0xe0527c, pant=0x4a3c62, iris=0x4f86b8, botones=1),
    dict(ropa=0x24222e, piel=PIEL[1], pelo=0x1d1b24, calvo=1, gorro="cresta", gcol=0x2fdc7c, cint=1, pant=0x7a2634, iris=0x6b4a2a, chupa=1),
    dict(ropa=0x31406a, piel=PIEL[0], pelo=0x2b1f2a, camisa=1, corbata=0xc22a2a, triste=1, gafas=1, iris=0x4a5a7a, raya=1),
    dict(ropa=0x3f8450, piel=PIEL[4], pelo=0x6a4322, gorro="paja", barba=1, pant=0x33558c, iris=0x5a3a20, peto=1),
    dict(ropa=0xeeeae0, piel=PIEL[2], pelo=0x1b1518, gorro="rizos", bata=1, pant=0x4a97a6, iris=0x4a2c1a),
    dict(ropa=0xf0981c, piel=PIEL[3], pelo=0xd06a20, gorro="coleta", mochila=0x2d5e9c, pant=0x33385c, iris=0x3f8a5a, cre=1, pecas=1),
    dict(ropa=0x5c6c3a, piel=PIEL[1], pelo=0x3a2a26, gorro="capucha", calvo=1, mascara=1, pant=0x3a362f, mochila=0x443e36, iris=0x6a4a2a, cre=1),
    dict(ropa=0xf6efe0, piel=PIEL[0], pelo=0x4a2c1a, gorro="chef", delantal=1, pant=0x43434f, iris=0x5a3a22, botones=1),
    dict(ropa=0x2460c8, piel=PIEL[5], pelo=0x141012, gorro="gorra", gcol=0xe0342e, gcol2=0xf6f2ea, bufanda=0xecb628, iris=0x3a2214, cre=1),
    dict(ropa=0xe07a28, piel=PIEL[4], pelo=0x2b1f2a, gorro="casco", gcol=0xf4bc14, cint=1, pant=0x33406a, iris=0x4a3018, chaleco=1),
    dict(ropa=0xd8528a, piel=PIEL[2], pelo=0x3a1a4c, gorro="rizos", gafas=1, triste=1, vend=1, iris=0x5a3422, botones=1)]
ZOMBI = [
    dict(zombi=1, ropa=0x50606e, piel=0x86b858, pelo=0x33332a, pant=0x453a4a, raya=1),
    dict(zombi=1, ropa=0x94503e, piel=0x74a86e, calvo=1, pelo=0x4a5a3a, camisa=1, corbata=0x2c3850, vend=1, pant=0x3d3a4a),
    dict(zombi=1, ropa=0x6e5c92, piel=0x9cc05a, pelo=0x54324f, gorro="moño", pant=0x38343f, bufanda=0x7a4a5a)]
SOLDADO = [
    dict(ropa=0x557234, piel=PIEL[0], pelo=0x3a2a26, gorro="casco", gcol=0x456230, cint=1, pant=0x425030, mochila=0x36422a, escudo=1, iris=0x3d7a4a, chaleco=1),
    dict(ropa=0x557234, piel=PIEL[2], pelo=0x1f1a1e, gorro="casco", gcol=0x456230, cint=1, pant=0x425030, mochila=0x36422a, escudo=1, gafas=1, iris=0x4a2c1a, chaleco=1)]
# caras: ojos (n abiertos, c cerrados, f felices, s de susto, m medio), boca (n, a pequeña, A grande, o redonda, d dientes, t triste, f risa) y cejas (n, e enfado, t pena, s sorpresa)
CARAS = dict(n="nnn", c="cnn", h="nan", H="nAs", o="nos", e="mde", E="nAe", t="ntt", T="mat", s="sds", f="fff", m="mnn")


def hombro(l): return (l * .315, .93, .0)
def cadera(l): return (l * .165, .43, 0)
CUELLO = (0, 1.03, 0)


def ojos(h, o, r, que, prefijo):
    for l in (-1, 1):
        x, y, z = l * r * .37, .045, r * .80
        PARTE[0] = prefijo + "ojo:" + que; piel = mat(o["piel"], "piel")
        if que in "cf":
            a = pon(h, toro(r * .17, .019, 20, 10, PI), 0x22161c, x, y - (.03 if que == "f" else -.015), z + r * .15, 0, 0, 0 if que == "f" else PI); a.scale = (1.15, .8 if que == "f" else .55, 1); continue
        z_ = o.get("zombi"); g = grupo(h, x, y, z, 0, l * .16, 0)
        pon(g, bola(r * .255), mat(0xf3e9a0 if z_ else 0xf6f3ee, "liso", .16, 0), s=(1, 1.12 if que != "s" else 1.25, .5))
        k = .062 if que == "s" else .1; dx = r * .03 * (1 if l < 0 else -.2)
        if z_: pon(g, bola(r * .075), mat(0x1a1410, "liso", .2, 0), dx * l, (-.02 if l > 0 else .02), r * .122, s=(1, 1, .3))
        else:
            pon(g, bola(r * (.165 if que != "s" else .13)), mat(o.get("iris", 0x4a3018), "liso", .15, 0), dx, 0, r * .095, s=(1, 1, .35)); pon(g, bola(r * k), mat(0x0c080c, "liso", .1, 0), dx, 0, r * .128, s=(1, 1, .3))
            pon(g, bola(r * .036), mat(0xffffff, "brilla", fuerza=2.4), dx + r * .055, r * .07, r * .16, s=(1, 1, .4)); pon(g, bola(r * .018), mat(0xffffff, "brilla", fuerza=1.6), dx - r * .045, -r * .055, r * .16, s=(1, 1, .4))
        # párpado de arriba: da mirada
        cae = dict(n=-.62, m=-.02, s=-.95).get(que, -.6) + (.62 if z_ and l > 0 else .1 if z_ else 0)
        p = pon(g, casquete(r * .278, .5), piel, 0, 0, -.004, cae, 0, l * -.05); p.scale = (1.02, 1.13, .60)


def cejas(h, o, r, que, prefijo):
    PARTE[0] = prefijo + "ceja:" + que; an, dy = dict(n=(.10, .40), e=(-.42, .32), t=(.40, .44), s=(.16, .53), f=(.16, .47))[que]
    for l in (-1, 1): pon(h, capsula(r * .058, r * .27), mat(o.get("pelo", 0x3a2a26) if not o.get("cana") else 0xcfc8c0, "pelo"), l * r * .39, .045 + r * dy, r * .865, -.25, l * .2, PI / 2 - l * an)


def boca(h, o, r, que, prefijo, y=None, z=None):
    PARTE[0] = prefijo + "boca:" + que; y = -r * .40 if y is None else y; z = r * .87 if z is None else z; osc = mat(0x3c0f18, "liso", .4, 0); tr = o.get("triste")
    if o.get("zombi"):      # boca torcida con dientes sueltos
        ab = que == "A"; pon(h, bola(r * .2), osc, .015, y - (.02 if ab else 0), z - .02, 0, 0, .12, s=(1.5, 1.35 if ab else .55, .42))
        for i, (dx, up) in enumerate(((-.075, 1), (-.02, 1), (.055, 1), (-.045, 0), (.03, 0))): pon(h, caja(.032, .05, .03, .008), mat(0xd8cc8e, "liso", .4), .015 + dx, y + ((.062 if ab else .026) if up else (-.105 if ab else -.028)), z + .03 - abs(dx) * .25, 0, 0, .12)
        return
    if que in "nt": tr = tr or que == "t"; pon(h, toro(r * .16, .0165, 20, 8, PI), osc, 0, y + (-.055 if tr else .035), z + r * .045, 0, 0, 0 if tr else PI, s=(1.1, .75, 1)); return
    if que == "d":
        pon(h, bola(r * .2), osc, 0, y, z - .015, s=(1.35, .62, .34)); pon(h, caja(r * .44, r * .15, .03, .012), mat(0xf4ecda, "liso", .25, 0), 0, y, z + .022)
        for i in (-1, 0, 1): pon(h, caja(.007, r * .15, .012, 0), osc, i * r * .11, y, z + .034)
        return
    a, b = dict(a=(1.0, .62), A=(1.18, 1.12), o=(.72, .95), f=(1.5, .95))[que]; pon(h, bola(r * .2), osc, 0, y - (.01 if que == "f" else 0), z - .02, s=(a, b, .42))
    if que != "o": pon(h, caja(r * .24 * a, r * .06, .03, .01), mat(0xf6f0e2, "liso", .25, 0), 0, y + r * .115 * b, z + .02)
    pon(h, bola(r * .12), mat(0xd8505c, "piel"), 0, y - r * .1 * b, z + .012, s=(a, .5 * b + .15, .3))


def cabeza(o, ry=0, caras=CARAS, prefijo="", boina=False, detras=False):
    r = .43; h = grupo(None, 0, 1.36, .02, 0, 0, .13 if o.get("zombi") else 0); PARTE[0] = prefijo + "cab"; S = mat(o["piel"], "piel"); PE = mat(o.get("pelo", 0x3a2a26), "pelo")
    pon(h, torno([(0, -.40), (.13, -.395), (.25, -.36), (.345, -.28), (.405, -.16), (.43, -.02), (.428, .1), (.40, .2), (.335, .30), (.23, .37), (.12, .4), (0, .408)], 48), S, s=(1, 1, .97))
    for l in (-1, 1): pon(h, bola(.092), S, l * r * .985, -.03, -.01, s=(.6, 1, .8)); pon(h, bola(.05), mat(o["piel"], "piel", None, .5), l * (r * .985 + .035), -.03, .015, s=(.4, .9, .7))
    if o.get("zombi"):
        pon(h, toro(.05, .012, 14, 6), mat(0x4a2030, "liso"), .19, .22, r * .82, -.4, .5, 0, s=(1.6, .7, 1)); 
        for i in range(3): pon(h, caja(.012, .07, .012, .003), mat(0x3a1a26, "liso"), .13 + i * .045, .235, r * .85 - i * .025, -.4, .4, 0)
    else:
        pon(h, bola(.058), S, 0, -.055, r * .985, s=(1.05, .85, .9))
        for l in (-1, 1): pon(h, bola(.075), mat(int("".join("%02x" % min(255, int(v)) for v in ((o["piel"] >> 16) * 1.0, ((o["piel"] >> 8) & 255) * .87, (o["piel"] & 255) * .86)), 16), "piel"), l * .25, -.12, r * .755, 0, l * .55, 0, s=(1, .66, .2))
        if o.get("pecas"):
            for i in range(8): l = 1 if i % 2 else -1; pon(h, bola(.0085, 8), mat(0xb8683c, "liso"), l * (.13 + (i // 2) * .035), -.05 - (i % 3) * .022, r * (.955 - (i // 2) * .035))
    Q = "boina" if boina else o.get("gorro")
    if o.get("pelo") and not o.get("calvo") and Q not in ("rizos",):
        pon(h, casquete(r * 1.055, .47), PE, 0, .035, -.035, -.30, s=(1, 1, 1.0))
        if Q in ("moño", "coleta", None, "chef", "boina"): funde(h, [(-.20 + i * .10, .33 - abs(i - 1.2) * .035, .30 + (.03 if i in (1, 2) else -.02), .085, (1.1, .75, .8)) for i in range(5)] if Q not in ("chef", "boina") else [(-.30, .16, .2, .08), (.30, .16, .2, .08)], PE, .02, 5)
    if Q == "lana":
        c = mat(o["gcol"], "tela", None, .15, escala=.35); pon(h, casquete(r * 1.12, .47), c, 0, .10, -.045, -.2, s=(1, 1.02, 1))
        for i in range(30): a = 2 * PI * i / 30; pon(h, capsula(.034, .085, 12), mat(o["gcol2"], "tela"), math.sin(a) * r * 1.075, .165 + math.cos(a) * .085, -.045 + math.cos(a) * r * 1.03, 0, a, 0)
        funde(h, [(math.sin(i * 2.4) * .07, .60 + math.cos(i * 1.7) * .06, -.13 + math.cos(i * 2.4) * .07, .065) for i in range(12)], mat(o["gcol2"], "tela"), .018, 2)
    if Q == "casco":
        c = mat(o["gcol"], "metal" if not o.get("escudo") else "tela", .28 if not o.get("escudo") else .8, .5); pon(h, casquete(r * 1.17, .46), c, 0, .06, -.03, -.2); pon(h, toro(r * 1.13, .024, 40, 8), c, 0, .115, -.03, PI / 2 - .2)
        if not o.get("escudo"): pon(h, caja(.58, .03, .22, .014), c, 0, .235, .41, .12); [pon(h, capsula(.026, .62), c, x, .50, -.06, PI / 2 - .2) for x in (-.09, .09)]; pon(h, cil(.075, .085, .07), mat(0x2a2a30, "goma"), 0, .30, .455, PI / 2 - .3); pon(h, bola(.058), mat(0xfff1c0, "brilla", fuerza=5), 0, .305, .485, s=(1, 1, .4))
        else: pon(h, toro(r * 1.17, .02, 40, 8), mat(0x2f3324, "goma"), 0, .19, -.05, PI / 2 - .2); [pon(h, caja(.13, .07, .11, .02), mat(0x24262a, "goma"), x, .30, .40, -.3) for x in (-.085, .085)]
        for l in (-1, 1): pon(h, capsula(.014, .36), mat(0x2a2420, "goma"), l * .385, -.12, .08, 0, 0, l * .16)
    if Q == "paja":
        c = mat(0xd8ac54, "madera", .85, .3, escala=3); pon(h, torno([(0, .30), (.30, .30), (.36, .245), (.60, .20), (.74, .235), (.745, .215), (.60, .175), (.36, .21), (.02, .2)], 44), c, 0, 0, -.04, -.14); pon(h, torno([(.375, .2), (.36, .34), (.30, .45), (.16, .485), (0, .47)]), c, 0, 0, -.05, -.14); pon(h, cil(.372, .388, .075, 40, .01), mat(0xa83226, "tela"), 0, .262, -.075, -.14)
        for i in range(5): pon(h, capsula(.006, .16, 6), c, -.6 + i * .3, .2, .5 - abs(i - 2) * .16, 1.3, i * .9, 0)
    if Q == "chef":
        c = mat(0xf4efe4, "tela", None, .35); pon(h, cil(.345, .335, .24, 40, .03), c, 0, .42, -.05, -.1); funde(h, [(math.sin(i * 1.05) * .19, .64 + (i % 2) * .03, -.08 + math.cos(i * 1.05) * .17, .185) for i in range(6)] + [(0, .73, -.08, .2)], c, .03, 4)
    if Q == "boina":
        c = mat(o.get("bcol", 0x3f57b0), "tela"); pon(h, torno([(.40, .10), (.43, .13), (.44, .2), (.47, .27), (.44, .345), (.3, .40), (.1, .42), (0, .42)], 44), c, .035, .035, -.03, -.16, 0, -.13); pon(h, toro(r * 1.025, .042, 40, 10), mat(0x1c1a22, "goma"), 0, .155, -.025, PI / 2 - .17); pon(h, bola(.05), c, .06, .475, -.09, s=(1, .5, 1)); pon(h, cil(.078, .078, .03), mat(0xffc83a, "acero", .2), -.17, .285, .395, 1.25, 0, 0); pon(h, bola(.035), mat(0xd8302a, "liso", .2), -.17, .29, .415, s=(1, 1, .5))
    if Q == "gorra":
        c = mat(o["gcol"], "tela"); v = mat(o["gcol2"], "tela"); pon(h, casquete(r * 1.13, .44), c, 0, .06, -.03, -.2); pon(h, torno([(0, 0), (.27, .0), (.29, .015), (.27, .032), (0, .045)], 36), v, 0, .245, .42, .12, 0, 0, s=(1.05, 1, .95)); pon(h, bola(.03), v, 0, .53, -.13); pon(h, cil(.10, .10, .02), v, 0, .33, .405, 1.1)
    if Q == "moño": funde(h, [(0, .50, -.14, .15)] + [(math.sin(i * 1.26) * .085, .50 + math.cos(i * 2) * .04, -.14 + math.cos(i * 1.26) * .085, .095) for i in range(5)], PE, .02, 3); pon(h, toro(.115, .026, 24, 8), mat(0xd8436a if not o.get("zombi") else 0x5a4a58, "tela"), 0, .415, -.115, PI / 2 - .25)
    if Q == "coleta":
        for l in (-1, 1): funde(h, [(l * (.44 + i * .035), .06 - i * .10, -.10 + (i % 2) * .012, .115 - i * .012) for i in range(5)], PE, .018, 3); pon(h, toro(.075, .026, 20, 8), mat(0xf0567e, "goma"), l * .43, .12, -.10, 0, 0, l * -.3 + PI / 2, s=1)
    if Q == "cresta":
        c = mat(o["gcol"], "pelo"); pon(h, casquete(r * 1.02, .44), mat(0x24202a, "pelo"), 0, .03, -.04, -.35); funde(h, [(0, .43 + .13 * math.sin(PI * (i + 1) / 12) + j * .05, .26 - i * .062, .062 - j * .012, (.62, 1.3, 1)) for i in range(11) for j in range(3)], c, .016, 1)
        for l in (-1, 1): pon(h, toro(.03, .008, 14, 6), mat(0xd8d8e0, "acero"), l * .455, -.115, .0, 0, PI / 2, 0)
    if Q == "capucha": c = mat(o["ropa"], "tela"); pon(h, torno([(.30, -.34), (.40, -.26), (.475, -.1), (.50, .06), (.475, .22), (.39, .36), (.25, .45), (.1, .485), (0, .49)], 44), c, 0, .01, -.115, -.16, 0, 0, s=(1, 1, .92)); pon(h, toro(.375, .055, 44, 10), c, 0, .035, .185, -.08, 0, 0, s=(1.03, 1.1, 1))
    if Q == "rizos":
        L = []
        for i in range(46): a = i * 2.39996; u = math.sqrt((i + .5) / 46); y = math.sqrt(max(0, 1 - u * u * .92)); L.append((math.sin(a) * u * r * 1.03, .06 + y * .40, math.cos(a) * u * r * .86 - .10, .115 + .02 * math.sin(i * 3)))
        funde(h, [b for b in L if not (b[2] > .24 and b[1] < .22)] + [(l * .40, -.02, -.12, .12) for l in (-1, 1)] + [(x * .1, -.04, -.40, .15) for x in (-2, 0, 2)], PE, .021, 1)
    if o.get("barba"): funde(h, [(math.sin(a) * .33, -.20 - .09 * math.cos(a * 1.4), math.cos(a) * .325 + .035, .115) for a in (-1.35, -1.0, -.65, -.32, 0, .32, .65, 1.0, 1.35)] + [(x, -.375, .24, .1) for x in (-.1, 0, .1)], PE, .02, 2); [pon(h, capsula(.036, .10), PE, l * .075, -.115, r * .955, 0, 0, PI / 2 + l * .35) for l in (-1, 1)]
    if o.get("vend"): c = mat(0xe8dcc6, "tela", None, .6); pon(h, toro(r * .985, .045, 40, 8), c, 0, .205, -.005, PI / 2 - .15, .10, 0, s=(1, 1, 1.5)); pon(h, toro(r * .975, .04, 40, 8), c, 0, .235, -.005, PI / 2 - .02, -.12, 0, s=(1, 1, 1.3)); pon(h, bola(.05), mat(0xa8201e, "tela"), .19, .225, .36, s=(1, .8, .3))
    if o.get("gafas"):
        for l in (-1, 1): pon(h, toro(r * .305, .0175, 32, 8), mat(0x1b1a20, "liso", .2, 0), l * r * .38, .045, r * 1.0, 0, l * .14, 0); pon(h, capsula(.011, .36), mat(0x1b1a20, "liso", .2, 0), l * r * .87, .07, r * .52, PI / 2, l * -.28, 0)
        pon(h, toro(.045, .012, 14, 6, PI), mat(0x1b1a20, "liso", .2, 0), 0, .045, r * 1.03)
    if o.get("mascara"):
        c = mat(0x34403c, "goma"); pon(h, bola(r * .52), c, 0, -.175, r * .66, s=(1.02, .84, .95)); [(pon(h, cil(.082, .082, .10, 28, .014), mat(0x8c968c, "metal"), l * .175, -.215, r * .985, PI / 2 - .25, 0, -l * .55), pon(h, cil(.06, .06, .02), mat(0x23282a, "goma"), l * .203, -.228, r * .985 + .052, PI / 2 - .25, 0, -l * .55)) for l in (-1, 1)]; pon(h, cil(.05, .06, .05), mat(0x23282a, "goma"), 0, -.20, r * 1.16, PI / 2); [pon(h, capsula(.016, .3), mat(0x24221f, "goma"), l * .37, -.05, .16, 1.2, 0, l * -.3) for l in (-1, 1)]
    if detras:
        if not o.get("calvo") and Q not in ("capucha", "rizos"): pon(h, casquete(r * 1.035, .60), PE, 0, .02, -.03, -.72)      # nuca con pelo
        return h
    usa = set(caras.values())
    for q in {c[0] for c in usa}: ojos(h, o, r, q, prefijo)
    for q in {c[2] for c in usa}: cejas(h, o, r, q, prefijo)
    if not o.get("mascara"):
        for q in {c[1] for c in usa}: boca(h, o, r, q, prefijo, *(o.get("boca") or ((-.225, r * .93) if o.get("barba") else ())))
    return h


def cuerpo(o):
    """torso, brazos y piernas colgando rectos; quien los gira es la pantalla"""
    B = mat(o["ropa"], "tela" if not o.get("chupa") else "goma", .42 if o.get("chupa") else None); S = mat(o["piel"], "piel"); P = mat(o.get("pant", 0x33385c), "tela"); g = grupo(); osc = int("".join("%02x" % int(v * .55) for v in ((o["ropa"] >> 16), (o["ropa"] >> 8) & 255, o["ropa"] & 255)), 16); BO = mat(osc, "tela")
    PARTE[0] = "torso"; t = grupo(g, 0, 0, 0, 0, 0, 0, (1, 1, .86))
    pon(t, torno([(0, .40), (.2, .40), (.285, .43), (.30, .5), (.29, .6)]), P); pon(t, torno([(.29, .50), (.322, .52), (.345, .60), (.35, .70), (.335, .80), (.30, .90), (.235, .985), (.15, 1.03), (0, 1.04)], 44), B); pon(t, toro(.322, .03, 44, 10), BO, 0, .52, 0, PI / 2)
    if not o.get("camisa") and not o.get("bufanda"): pon(t, toro(.185, .05, 36, 10), BO if not o.get("delantal") else B, 0, 1.0, .015, PI / 2 - .1)
    if o.get("cre"): pon(t, capsula(.009, .40), mat(0xc8c4bc, "acero"), 0, .75, .345, .16); [pon(t, caja(.17, .13, .05, .03), BO, l * .185, .63, .305, 0, l * .5) for l in (-1, 1)]; [pon(t, capsula(.008, .13), mat(0xeee6d6, "tela"), l * .05, .88, .315, .3) for l in (-1, 1)]
    if o.get("botones"): [pon(t, bola(.022), mat(0xf0e2c0 if not o.get("delantal") else 0x2a2a30, "liso", .3), 0, y, z, s=(1, 1, .5)) for y, z in ((.92, .285), (.80, .333), (.68, .35), (.57, .335))]
    if o.get("chupa"): [pon(t, caja(.12, .24, .03, .012), B, l * .10, .88, .305, -.25, l * .3, l * .45) for l in (-1, 1)]; pon(t, capsula(.01, .32), mat(0xd8d8e0, "acero"), .05, .70, .352, .05, 0, -.12); [pon(t, bola(.017, 10), mat(0xd8d8e0, "acero"), l * (.12 + i * .045), .97 - i * .02, .225 - i * .04) for l in (-1, 1) for i in range(3)]
    if o.get("camisa"): pon(t, caja(.20, .38, .05, .02), mat(0xece6da, "tela"), 0, .83, .305, -.2); [pon(t, caja(.13, .33, .035, .014), B, l * .13, .82, .315, -.2, l * .3, l * .2) for l in (-1, 1)]; pon(t, caja(.075, .30, .035, .015), mat(o["corbata"], "tela"), .0, .78, .345, -.12, 0, .05); pon(t, caja(.08, .07, .05, .02), mat(o["corbata"], "tela"), 0, .955, .29, -.3); [pon(t, caja(.11, .06, .04, .015), mat(0xece6da, "tela"), l * .075, .99, .245, -.3, 0, l * -.5) for l in (-1, 1)]
    if o.get("bata"): [pon(t, caja(.12, .34, .03, .012), B, l * .10, .84, .318, -.2, l * .3, l * .28) for l in (-1, 1)]; pon(t, caja(.13, .28, .03, .01), mat(0x3f8f9c, "tela"), 0, .87, .30, -.2); pon(t, caja(.15, .15, .03, .02), B, -.185, .70, .315, 0, -.5); pon(t, caja(.04, .10, .04, .008), mat(0xd42a28, "liso"), -.19, .71, .333, 0, -.5); pon(t, caja(.10, .04, .04, .008), mat(0xd42a28, "liso"), -.19, .71, .333, 0, -.5); pon(t, toro(.16, .014, 28, 8, PI), mat(0x2a2c34, "goma"), 0, .90, .30, -.25, 0, PI); pon(t, cil(.035, .035, .02), mat(0xc8ccd4, "acero"), .10, .74, .36, PI / 2)
    if o.get("delantal"): c = mat(0xc83a2e, "tela", None, .5); pon(t, torno([(.352, .47), (.36, .60), (.36, .72), (.345, .82)], 44), c, 0, 0, .008, s=(.96, 1, 1)); pon(t, caja(.24, .12, .03, .02), mat(0xa82c22, "tela"), 0, .63, .365)
    if o.get("peto"): c = mat(0x33558c, "tela"); pon(t, torno([(.33, .47), (.356, .58), (.358, .68), (.35, .72)], 44), c); pon(t, caja(.30, .22, .035, .02), c, 0, .80, .325, -.17); [(pon(t, capsula(.026, .26), c, l * .15, .93, .235, -.75, 0, l * -.1), pon(t, bola(.026, 12), mat(0xe8c050, "acero"), l * .13, .875, .325, s=(1, 1, .5))) for l in (-1, 1)]
    if o.get("chaleco"): c = mat(0xf0d020 if not o.get("escudo") else 0x47552c, "tela"); pon(t, torno([(.335, .53), (.362, .62), (.366, .72), (.35, .82), (.31, .91), (.25, .97)], 44), c); (pon(t, toro(.362, .026, 44, 8), mat(0xe6e8ee, "acero", .25), 0, .63, 0, PI / 2), pon(t, toro(.352, .026, 44, 8), mat(0xe6e8ee, "acero", .25), 0, .80, 0, PI / 2)) if not o.get("escudo") else [pon(t, caja(.12, .13, .07, .02), mat(0x3a4626, "tela"), x, .66, .35 - abs(x) * .3, 0, x * 1.6) for x in (-.2, -.02, .16)]
    if o.get("raya"): [pon(t, toro(q, .012, 44, 6), BO, 0, y, 0, PI / 2) for y, q in ((.60, .345), (.70, .352), (.80, .338))] if o.get("zombi") else pon(t, caja(.09, .03, .02, .006), mat(0xf0f0f0, "liso"), .18, .86, .29, 0, .5)
    if o.get("cint"): pon(t, toro(.335, .034, 44, 8), mat(0x241c1c, "goma"), 0, .535, 0, PI / 2, s=(1, 1, 1.4)); pon(t, caja(.12, .09, .04, .012), mat(0xd8b860, "acero"), 0, .535, .355)
    if o.get("bufanda"): c = mat(o["bufanda"], "tela", None, .15, escala=.4); pon(t, toro(.225, .085, 36, 12), c, 0, 1.015, .02, PI / 2 - .12); pon(t, caja(.13, .36, .06, .03), c, -.13, .83, .335, -.12, 0, .12); [pon(t, capsula(.012, .05), c, -.19 + i * .035, .63, .36) for i in range(4)]
    if o.get("mochila"): c = mat(o["mochila"], "tela"); m2 = mat(0x9a7a4a, "tela"); pon(g, caja(.52, .56, .26, .09), c, 0, .84, -.40); pon(g, caja(.36, .24, .1, .04), c, 0, .72, -.56); pon(g, capsula(.115, .46), m2, 0, 1.20, -.40, 0, 0, PI / 2); [pon(g, toro(.12, .016, 24, 8), mat(0x2f2a24, "goma"), x, 1.20, -.40, 0, PI / 2) for x in (-.15, .15)]; [pon(g, toro(.22, .032, 28, 8, PI), c, l * .215, .84, .02, 0, PI / 2 + PI, PI / 2, s=(1, 1.35, 1.2)) for l in (-1, 1)]
    if o.get("zombi"): [pon(t, caja(.09, .05, .03, .01), mat(0x5a1c22, "tela"), x, y, z, 0, ry) for x, y, z, ry in ((.15, .66, .325, .5), (-.12, .80, .315, -.3))]
    for l in (-1, 1):
        PARTE[0] = "brazo" + ("F" if l < 0 else "B"); a = grupo(g, *hombro(l)); pon(a, torno([(0, -.33), (.092, -.33), (.108, -.29), (.112, -.18), (.118, -.06), (.112, .03), (.075, .09), (0, .11)], 28), B); pon(a, toro(.095, .024, 28, 8), BO, 0, -.325, 0, PI / 2)
        if o.get("chaleco") and not o.get("escudo"): pon(a, toro(.108, .016, 28, 8), mat(0xe6e8ee, "acero"), 0, -.2, 0, PI / 2)
        pon(a, bola(.1), S, 0, -.415, .0, s=(.9, 1.05, .8)); pon(a, capsula(.034, .07), S, .0, -.385, .085, -.5); [pon(a, capsula(.03, .05), S, x, -.49, .015, .2) for x in (-.045, .0, .045)]
        if o.get("escudo") and l > 0:
            PARTE[0] = "escudo"; e = grupo(g, .34, .62, .42); m = mat(0x2f4c80, "metal", .35); pon(e, torno([(0, -.46), (.16, -.44), (.28, -.34), (.33, -.1), (.33, .3), (.28, .40), (0, .42)], 6), m, s=(1, 1, .16)); pon(e, caja(.42, .1, .05, .02), mat(0x9fc8e8, "liso", .1), 0, .24, .055); pon(e, cil(.12, .12, .04, 6), mat(0xffc83a, "acero"), 0, -.05, .06, PI / 2)
        PARTE[0] = "pierna" + ("F" if l < 0 else "B"); q = grupo(g, *cadera(l)); pon(q, torno([(.0, -.30), (.118, -.30), (.128, -.24), (.135, -.05), (.12, .05), (0, .09)], 28), P); pon(q, toro(.115, .022, 28, 8), P, 0, -.29, 0, PI / 2)
        z = mat(o.get("bota", 0x2c241f), "goma"); pon(q, bola(.145), z, 0, -.33, .055, s=(.95, .62, 1.4)); pon(q, torno([(0, -.0), (.15, 0), (.155, .02), (.145, .045), (0, .05)], 32), mat(0x14110f if not o.get("bata") else 0xe8e4da, "goma"), 0, -.43, .055, s=(.95, 1, 1.38)); pon(q, bola(.05), mat(0xd8d2c4, "goma"), 0, -.36, .20, s=(1.6, .5, .8)) if o.get("cre") else None
    return g


def portero():
    """el de siempre: bigotón, boina granate y chaleco. Solo de cintura para arriba (lo demás lo tapa el mostrador)"""
    o = dict(ropa=0x4b6336, piel=0xdc9668, pelo=0x43260f, calvo=1, bcol=0x9c1f2c, iris=0x4a3018, boca=(-.262, .43 * .885)); B = mat(o["ropa"], "tela"); S = mat(o["piel"], "piel"); PE = mat(o["pelo"], "pelo"); g = grupo(); C = mat(0x2e3a22, "tela"); hx = .56
    PARTE[0] = "torso"; t = grupo(g, 0, 0, 0, 0, 0, 0, (1, 1, .8)); pon(t, torno([(0, -.3), (.46, -.3), (.53, .0), (.55, .3), (.53, .55), (.45, .78), (.32, .92), (.2, .98), (0, 1.0)], 48), B); pon(t, torno([(.56, -.2), (.585, .1), (.58, .4), (.52, .62), (.45, .74)], 48), C); pon(t, toro(.25, .075, 36, 10), B, 0, .95, .02, PI / 2 - .12)
    for x in (-.24, .24): pon(t, caja(.27, .24, .12, .035), mat(0x3f4e2e, "tela"), x, .30, .53, -.06, x * .9); pon(t, caja(.29, .09, .14, .03), mat(0x3f4e2e, "tela"), x, .43, .52, -.06, x * .9); pon(t, bola(.022), mat(0xd8b860, "acero"), x * 1.05, .41, .605)
    pon(t, caja(.24, .09, .03, .012), mat(0xf0bc2c, "tela"), .23, .60, .49, -.25, .4); pon(t, caja(.09, .20, .07, .02), mat(0x1c1c20, "goma"), -.27, .66, .43, -.25, -.4); pon(t, capsula(.012, .24), mat(0x1c1c20, "goma"), -.31, .85, .38); pon(t, capsula(.012, .6), mat(0xe0e0e8, "acero"), 0, .74, .46, 0, 0, PI / 2 - .5) if False else None
    PARTE[0] = "brazoB"; 
    def brazo(l, mano, parte):
        PARTE[0] = parte; a = grupo(g, l * hx, .80, .02); pon(a, torno([(0, -.40), (.145, -.40), (.165, -.34), (.17, -.18), (.178, -.05), (.17, .06), (.11, .14), (0, .16)], 32), B); pon(a, toro(.148, .036, 32, 8), mat(0x37481f, "tela"), 0, -.395, 0, PI / 2); pon(a, bola(.15), S, 0, -.53, 0, s=(.95, 1, .8))
        if mano == "p": pon(a, capsula(.05, .17), S, 0, -.70, .02); [pon(a, capsula(.046, .05), S, x, -.62, .07, .9) for x in (.06, .11, -.06)]; pon(a, capsula(.046, .08), S, -.12, -.55, .05, 0, 0, .8)
        elif mano == "m": [pon(a, capsula(.043, .13), S, -.115 + i * .077, -.69 + abs(i - 1.5) * .014, .02, 0, 0, (i - 1.5) * .13) for i in range(4)]; pon(a, capsula(.045, .11), S, -.175, -.55, .03, 0, 0, 1.0)
        elif mano == "t": [pon(a, capsula(.048, .09), S, .0, -.50 - i * .062, .115, 0, 0, PI / 2) for i in range(3)]; pon(a, capsula(.052, .15), S, -.17, -.53, .05, 0, 0, PI / 2 + .1)
        else: [pon(a, capsula(.046, .07), S, x, -.64, .035, .35) for x in (-.075, 0, .075)]; pon(a, capsula(.046, .09), S, 0, -.53, .13, -.4)
    brazo(1, "n", "brazoB")
    for m in "npmt": brazo(-1, m, "brazoF:" + m)
    # cabeza algo mayor que la de la gente
    G = grupo(None, 0, 0, 0); h = cabeza(o, prefijo="", boina=True); h.location = (0, 1.42, .05); h.scale = (1.165, 1.13, 1.165); r = .43; PARTE[0] = "cab"
    funde(h, [(l * (.03 + i * .042), -.145 - i * i * .0045, r * (1.0 - i * .032), .056 - i * .0045, (1, .95, .8)) for l in (-1, 1) for i in range(6)], PE, .014, 2); [pon(h, bola(.075), S, 0, -.055, r * .99, s=(1.15, .9, 1))]
    funde(h, [(l * .40, .02 - i * .05, .07, .05, (.5, 1, 1.2)) for l in (-1, 1) for i in range(3)], PE, .016, 2); [pon(h, caja(.05, .012, .012, .004), mat(0xb8604a, "piel"), .27, -.02, r * .80, 0, .7, .7)]
    return g


def maquina(t, f):
    V = mat(0x55702f, "metal", .55, .6); V2 = mat(0x3f5524, "metal", .55, .6); N = mat(0x1e1e24, "goma"); A = mat(0x59626e, "acero", .45); g = grupo(); PARTE[0] = "todo"
    est = lambda x, y, z, e: pon(g, torno([(0, 0), (.5, 0), (.5, .06), (0, .06)], 5), mat(0xf4d060, "tela"), x, y, z, PI / 2, 0, 0, s=e)
    if t == "tanque":
        for l in (-1, 1):
            o = pon(g, capsula(.42, 2.5), N, 0, .44, l * .78, 0, 0, PI / 2, s=(1, 1, .8))
            for i in range(30): u = i / 30 * (5 + 2 * PI * .42) + f * .09; L_ = 2.5; per = 2 * L_ + 2 * PI * .43; u = (i + f * .5) / 30 * per; x, y, an = (-1.25 + u, .44 + .43, 0) if u < L_ else ((1.25 + .43 * math.sin((u - L_) / .43), .44 + .43 * math.cos((u - L_) / .43), -(u - L_) / .43) if u < L_ + PI * .43 else ((1.25 - (u - L_ - PI * .43), .01, PI) if u < 2 * L_ + PI * .43 else (-1.25 - .43 * math.sin((u - 2 * L_ - PI * .43) / .43), .44 - .43 * math.cos((u - 2 * L_ - PI * .43) / .43), PI - (u - 2 * L_ - PI * .43) / .43))); pon(g, caja(.13, .05, .52, .012), mat(0x34343c, "metal", .6), x, y, l * .82, 0, 0, an)
            for i in range(5): pon(g, cil(.27, .27, .14, 28), A, -1.2 + i * .6, .42, l * 1.05, PI / 2, 0, 0); pon(g, cil(.09, .09, .2, 6), V2, -1.2 + i * .6, .42, l * 1.08, PI / 2 + f, 0, 0)
            pon(g, caja(3.25, .07, .62, .03), V, 0, .95, l * .86); [pon(g, caja(.42, .24, .28, .03), V2, x, 1.09, l * .92) for x in (-1.1, -.5)]
        pon(g, caja(3.05, .62, 1.3, .1), V, 0, 1.0, 0); pon(g, caja(.95, .5, 1.36, .06), V2, 1.35, .92, 0, 0, 0, -.5); pon(g, torno([(0, 0), (.95, 0), (1.02, .16), (.92, .42), (.6, .62), (0, .66)], 40), V, -.15, 1.28, 0, s=(1.1, 1, .82)); pon(g, caja(.5, .4, .62, .09), V2, .82, 1.6, 0)
        k = f * .5; pon(g, cil(.12, .15, 1.8), V2, 1.75 - k, 1.68, 0, 0, 0, -PI / 2 + .08); pon(g, cil(.2, .2, .34), N, 2.7 - k, 1.76, 0, 0, 0, -PI / 2 + .08); pon(g, cil(.32, .34, .16), V2, -.35, 1.99, 0); pon(g, toro(.24, .03), A, -.35, 2.08, 0, PI / 2); est(-.05, 1.56, .82, .62); pon(g, cil(.016, .02, 1.5), N, -.95, 2.4, -.3); pon(g, plano(.62, .36), mat(0xd2342c, "tela"), -1.27, 2.95, -.3); pon(g, bola(.13), mat(0xfff0c0, "brilla", fuerza=6), 1.52, 1.2, .62, s=(.5, 1, 1)); pon(g, bola(.13), mat(0xfff0c0, "brilla", fuerza=6), 1.52, 1.2, -.5, s=(.5, 1, 1))
    else:
        pon(g, bola(.95, 48), V, 0, 1.3, 0, s=(1.3, .9, .85)); pon(g, bola(.86, 48), mat(0x8fd0ea, "liso", .06, 0), .50, 1.40, .04, s=(1.02, .74, .86)); [pon(g, toro(.74, .03, 40, 8), V2, x, 1.4, .04, 0, PI / 2, 0, s=(1, .85, 1)) for x in (.52,)]; pon(g, torno([(0, 0), (.30, 0), (.22, 1.0), (.14, 2.2), (0, 2.3)]), V, -.95, 1.42, 0, 0, 0, PI / 2 - .1); pon(g, caja(.52, .8, .08, .03), V2, -3.0, 1.92, 0, 0, 0, .35); pon(g, caja(.3, .06, 1.0, .02), V2, -2.7, 1.66, 0)
        for l in (-1, 1): pon(g, capsula(.055, 2.1), N, .1, .22, l * .55, 0, 0, PI / 2); [pon(g, cil(.036, .036, .5), N, x, .47, l * .5, l * .2) for x in (-.5, .6)]
        pon(g, cil(.09, .12, .5), N, 0, 2.3, 0); pon(g, cil(.16, .16, .12), A, 0, 2.52, 0); est(-.42, 1.3, .80, .56); pon(g, bola(.09), mat(0xff3020, "brilla", fuerza=8), -.2, .45, .3); pon(g, bola(.12), mat(0xfff0c0, "brilla", fuerza=8), 1.0, .72, .3)
    return g
