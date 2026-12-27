"""python barco.py <salida> <pinturas> <capa:luz>…   (ESCALA=.4 para pruebas, MU=muestras)
Decorado del juego pirata. Capas: cubierta (suelo, borda, mástil, escotilla), mesa (el puesto del capitán) y bodega (bajo cubierta).
Luces: base (el cielo), sol, farol. Cada una sale en su propia imagen y la página las suma: así se hace de día, atardece y se encienden los faroles"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
import comun
SAL, PIN = sys.argv[1:3]; QUE = sys.argv[3:]; ESC = float(os.environ.get("ESCALA", 1.15)); MU = int(os.environ.get("MU", 48)); os.makedirs(SAL, exist_ok=True)
s = empieza(); s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"; s.cycles.sample_clamp_indirect = 3
P = lambda n: imagen(f"{PIN}/{n}.png"); capa = lambda n: PARTE.__setitem__(0, n); u = lambda a, b: a + (b - a) * rnd.random(); PI2 = PI / 2; EMI = {}


def brilla(c, k, luz_="base"): m = mat(c, "brilla", fuerza=k, escala=hash(luz_) % 97 + 1.0); EMI[m.name] = (luz_, k); return m


def pinta(img, rug=.6, alfa=False):
    k = ("pin", img, rug, alfa)
    if k in comun._mat: return comun._mat[k]
    m = comun._mat[k] = bpy.data.materials.new("pin_" + img); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = t.nodes.new("ShaderNodeTexImage"); i.image = P(img); t.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rug
    if alfa: t.links.new(i.outputs[1], b.inputs["Alpha"])
    return m


def lamina(padre, img, a, b, x, y, z, rx=0, ry=0, rz=0, **k): me = plano(a, b).copy(); me.materials.clear(); return pon(padre, me, pinta(img, **k), x, y, z, rx, ry, rz)


def tubo(pts, r, m, padre=None):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; q = c.splines.new("NURBS"); q.points.add(len(pts) - 1); q.use_endpoint_u = True; q.order_u = 3
    for p, v in zip(q.points, pts): p.co = (*v, 1)
    c.materials.append(mat(m) if isinstance(m, int) else m); o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.parent = padre or comun.RAIZ; PARTES.setdefault(PARTE[0], []).append(o); return o


MAD = lambda c, **k: mat(c, "madera", **k); ORO = lambda: mat(0xe8ae3a, "acero", .3); HIE = lambda: mat(0x34383c, "metal", .5, .4); CUE = lambda: mat(0xb8925a, "tela", escala=.6); PAPEL = lambda: mat(0xe8d6a8, "liso", .85)
M1, M2, M3 = (0xa9682f, 0x9b5c28, 0xb6753a), (0x7a4826, 0x6e4022, 0x86522c), (0x8e2f22, 0x842a1f, 0x983628)
def tabla(padre, l, h, g, c, x, y, z, rx=0, ry=0, rz=0, r=.012): return pon(padre, caja(l, h, g, r), MAD(c), x, y, z, rx, ry, rz)
def clavo(padre, x, y, z, r=.012, m=None): pon(padre, bola(r, 10), m or HIE(), x, y, z, s=(1, 1, .5))
def cartel(padre, img, a, b, x, y, z, rz=0, ry=0): g = grupo(padre, x, y, z, 0, ry, rz); pon(g, caja(a + .03, b + .03, .03, .008), MAD(0x5a3a20), 0, 0, 0); lamina(g, img, a, b, 0, 0, .0185); [clavo(g, sx * (a / 2 - .02), sy * (b / 2 - .02), .02, .010) for sx in (-1, 1) for sy in (-1, 1)]; return g


def barril(x, z, y=0, k=1.0, ry=0, tapa=True, aros=0x34383c, c=0xa86c38, tumbado=None):
    g = grupo(None, x, y, z, 0, ry, 0, k) if tumbado is None else grupo(None, x, y, z, PI2, tumbado, 0, k); n = 16; R = lambda h: .235 + .055 * math.sin(PI * h / .74)
    def duela(bm):
        a = PI / n * .97; F_ = []
        for i in range(13): h = .74 * i / 12; r = R(h); F_.append([bm.verts.new((q * math.sin(b), h, q * math.cos(b))) for q, b in ((r, -a), (r * 1.012, 0), (r, a), (r - .03, a), (r - .03, -a))])
        for p, q in zip(F_, F_[1:]): [bm.faces.new((p[j], p[(j + 1) % 5], q[(j + 1) % 5], q[j])) for j in range(5)]
        bm.faces.new(F_[0]); bm.faces.new(F_[-1])
    me = comun._hace(("duela",), duela, True, .6)
    for i in range(n): pon(g, me, mat(rnd.choice((c, c - 0x0a0804, c + 0x0a0804)), "liso", .62, .5), 0, 0, 0, 0, i * 2 * PI / n)
    for h in (.07, .22, .52, .67): pon(g, cil(R(h + .02) + .008, R(h - .02) + .008, .045, 48, .004), mat(aros, "metal", .45, .4), 0, h, 0)
    if tapa: pon(g, cil(.225, .225, .02, 40, .004), MAD(c), 0, .725, 0)
    pon(g, cil(.215, .215, .02, 40, .004), MAD(c), 0, .015, 0); return g


def farol(x, y, z, k=1.0, padre=None, w=22):
    g = grupo(padre, x, y, z, 0, .3, 0, k); m = mat(0xc8902c, "acero", .35); pon(g, cil(.075, .085, .03, 24, .006), m, 0, 0, 0); pon(g, cil(.06, .066, .15, 24, .002), brilla(0xffb850, 9, "farol"), 0, .09, 0); pon(g, cil(.0595, .0655, .15, 24, .002), mat(0xf0c890, "liso", .2), 0, .09, 0)
    [pon(g, capsula(.007, .15), m, .073 * math.sin(a), .09, .073 * math.cos(a)) for a in [i * PI / 3 for i in range(6)]]; pon(g, torno([(.09, 0), (.075, .035), (.03, .075), (.022, .095), (0, .10)], 28), m, 0, .165, 0); pon(g, toro(.026, .006, 20, 8), m, 0, .285, 0)
    if not padre: luz("punto", 0xffa040, w, (x, y + .09 * k, z + .13), tam=.07, grupo_="farol")
    return g


def cuerda(x, y, z, R=.14, r=.017, n=5, padre=None, rx=PI2):      # rollo de cabo
    g = grupo(padre, x, y, z); [pon(g, toro(R * u(.94, 1.03), r, 40, 10), CUE(), u(-.006, .006), i * r * 1.7, u(-.006, .006), rx + u(-.05, .05), u(-.05, .05)) for i in range(n)]; return g


# ================= CUBIERTA =================
capa("cubierta")
ZB = -1.52; HUECO = (.0, .64)      # la borda y el portalón por donde sale el tablón
for i in range(-13, 14):
    x = i * .222 + .03; q = -.35 + (i % 3) * .45 + u(-.1, .1)
    for z0, z1 in ((-1.62, q), (q, 1.24)): L_ = z1 - z0 - .006; o = tabla(None, L_, .07, .214, rnd.choice(M1), x, -.035 + u(-.003, .003), (z0 + z1) / 2, 0, PI2, u(-.004, .004) , .008); [clavo(None, x + sx * .06, .001, z, .010) for z in (z0 + .05, z1 - .05) for sx in (-1, 1)]
pon(None, plano(8, 4), mat(0x1a100a), 0, -.075, -.2, -PI2)
tabla(None, 7, .26, .14, 0x7a4826, 0, -.14, 1.30, r=.03); tabla(None, 7, .06, .18, 0xd89a3a, 0, -.03, 1.31, r=.02); [clavo(None, -1.5 + i * .3, -.15, 1.375, .022, ORO()) for i in range(11)]
def poste(x, h=1.02, g=.14, c=0x6e4022): tabla(None, h, g, g, c, x, h / 2, ZB, 0, 0, PI2, .018); pon(None, caja(g + .05, .05, g + .05, .015), ORO(), x, h + .02, ZB); pon(None, bola(.075, 28), ORO(), x, h + .10, ZB)
def borda(x0, x1):
    w = x1 - x0; c = (x0 + x1) / 2
    for i in range(4): tabla(None, w, .172, .06, M3[i % 3], c, .10 + i * .178, ZB - .03 + u(-.003, .003), r=.012)
    for y in (.012, .735): tabla(None, w, .045, .10, 0xd89a3a, c, y + .01, ZB - .01, r=.014)
    tabla(None, w + .02, .085, .26, 0x6a3c20, c, .81, ZB, r=.026); n = max(1, round(w / .55))
    for i in range(1, n): x = x0 + w * i / n; tabla(None, .72, .085, .075, 0x6e4022, x, .38, ZB + .035, 0, 0, PI2, .012); [clavo(None, x, y, ZB + .078, .014, ORO()) for y in (.12, .38, .64)]
borda(-3.2, HUECO[0] - .06); borda(HUECO[1] + .06, 3.2); poste(HUECO[0] - .06); poste(HUECO[1] + .06)
tabla(None, HUECO[1] - HUECO[0] + .02, .10, .18, 0xd89a3a, sum(HUECO) / 2, -.03, ZB - .02, r=.02)      # el borde dorado del portalón
# mástil con zunchos, cabos y carteles
MX, MZ = -1.27, -1.12
palo = cil(.150, .175, 8, 48, .01).copy(); palo.transform(Matrix.Rotation(PI2, 4, "Z")); pon(None, palo, MAD(0x9a6434, escala=.8), MX, 4, MZ, 0, 0, -PI2);      # la veta, a lo largo
[pon(None, cil(.158 + .02 * (1 - y / 8), .160 + .02 * (1 - y / 8), .07, 48, .008), HIE(), MX, y, MZ) for y in (.25, 1.35, 2.75, 3.9)]
[pon(None, toro(.172, .017, 44, 10), CUE(), MX, 1.52 + i * .032, MZ, PI2 + u(-.04, .04), u(-.04, .04)) for i in range(7)]; tabla(None, .62, .09, .16, 0x6a3c20, MX, .98, MZ + .16, r=.02); [pon(None, torno([(.012, -.10), (.014, .0), (.024, .03), (.020, .10), (0, .115)], 14), MAD(0xb37a42), MX + q, 1.0, MZ + .19) for q in (-.22, -.08, .08, .22)]; [tubo([(MX + q, 1.02, MZ + .19), (MX + q * .9, 1.9, MZ + .17), (MX + q * .8, 4.6, MZ + .16)], .011, CUE()) for q in (-.22, .22)]
cartel(None, "motin", .30, .33, MX + .05, 2.36, MZ + .19, .05); cartel(None, "calcetin", .25, .32, MX + .02, 3.22, MZ + .18, -.06)
# rueda del timón
g = grupo(None, -.42, 0, -1.22); pon(g, cil(.055, .11, .74, 24, .015), MAD(0x7a4826), 0, .37, -.05); tabla(g, .24, .16, .18, 0x7a4826, 0, .80, -.05, r=.03); q = grupo(g, 0, .92, .07, 0, 0, .22)
pon(q, toro(.285, .030, 56, 14), MAD(0x9a5a2c), 0, 0, 0); pon(q, toro(.215, .012, 48, 10), ORO(), 0, 0, .006); pon(q, cil(.065, .065, .08, 28, .012), ORO(), 0, 0, 0, PI2)
for i in range(8): h = grupo(q, 0, 0, 0, 0, 0, i * PI / 4); pon(h, torno([(.016, .05), (.026, .13), (.014, .20), (.018, .27), (.020, .33), (.026, .37), (.020, .42), (0, .44)], 14), MAD(0xb37a42), 0, 0, 0)
# obenques a la derecha: escalera de cabo hacia el cielo, con sus vigotas y letreros colgados
TOP = (2.05, 8.6, -1.35); PIE = [(.98 + i * .27, .86, ZB - .06) for i in range(5)]
for x, y, z in PIE: tubo([(x, y, z), ((x + TOP[0]) / 2, (y + TOP[1]) / 2, (z + TOP[2]) / 2), TOP], .013, mat(0x3c2c20, "tela")); pon(None, cil(.045, .045, .035, 24, .008), MAD(0x3a2416), x, .95, z + .01, PI2); pon(None, cil(.045, .045, .035, 24, .008), MAD(0x3a2416), x + .02, 1.10, z + .01, PI2); [tubo([(x + d, .95, z + .03), (x + d + .02, 1.10, z + .03)], .005, CUE()) for d in (-.018, .018)]
for i in range(15):
    k = .055 + i * .038; L_ = [tuple(a + (b - a) * k for a, b in zip(p, TOP)) for p in PIE]; tubo([(x, y - (.012 if j % 2 else 0), z + .012) for j, (x, y, z) in enumerate(L_)], .0095, CUE())
g = cartel(None, "vomitar", .44, .34, 1.335, 1.86, ZB + .06, -.05); [tubo([(q, .16, .01), (q * .8, .30, -.01)], .006, CUE(), g) for q in (-.18, .18)]
# escotilla: brocal, escalera y luz de abajo; la reja, apoyada en la borda
EX, EZ, EA, EF, EH = 1.05, -.62, .86, .74, .20
pon(None, caja(EA - .1, .02, EF - .1, .004), brilla(0xffa040, .55, "farol"), EX, .004, EZ); pon(None, caja(EA - .1, .018, EF - .1, .004), mat(0x120a06), EX, .004, EZ)
for z in (EZ - EF / 2, EZ + EF / 2): tabla(None, EA + .10, EH, .10, 0x7a4826, EX, EH / 2, z, r=.02); tabla(None, EA + .13, .035, .13, 0xd89a3a, EX, EH + .012, z, r=.012)
for x in (EX - EA / 2, EX + EA / 2): tabla(None, EF, EH, .10, 0x7a4826, x, EH / 2, EZ, 0, PI2, r=.02); tabla(None, EF - .02, .035, .13, 0xd89a3a, x, EH + .012, EZ, 0, PI2, r=.012)
[clavo(None, EX - EA / 2 + q, y, EZ + EF / 2 + .052, .013, ORO()) for q in (.0, EA) for y in (.05, .15)]
[tubo([(EX + q, .0, EZ - .20), (EX + q, .30, EZ - .27), (EX + q, .46, EZ - .29)], .020, MAD(0xb37a42)) for q in (-.17, .17)]; tubo([(EX - .17, .30, EZ - .27), (EX + .17, .30, EZ - .27)], .016, MAD(0xb37a42))
g = grupo(None, 1.13, .36, ZB + .20, -.24, 0, .03); [tabla(g, .74, .05, .05, 0x7a4826, 0, -.30 + i * .10, 0, r=.01) for i in range(7)]; [tabla(g, .66, .045, .04, 0x86522c, -.32 + i * .107, 0, .012, 0, 0, PI2, .01) for i in range(7)]
farol(HUECO[1] + .06, 1.21, ZB, 1.15); luz("punto", 0xff9838, 16, (EX, .16, EZ), tam=.2, grupo_="farol")
# trastos: barriles, cubo con fregona, cabos, balas y saco
barril(1.56, -1.12, ry=.4); barril(1.50, .10, k=.92, ry=1.0); lamina(None, "polvora", .26, .17, 1.45, .36, .10 + .272, 0, -.12, .03)
g = grupo(None, 1.40, 0, .62); pon(g, cil(.15, .115, .22, 32, .01), MAD(0x9a6434), 0, .11, 0); [pon(g, cil(.153 - .01 * q, .150 - .01 * q, .025, 32, .003), HIE(), 0, .18 - .12 * q, 0) for q in (0, 1)]; pon(g, cil(.135, .135, .01, 32, .001), mat(0x7ab8c8, "liso", .06, 0), 0, .20, 0); [pon(g, bola(r, 16), mat(0xf2f6f4, "liso", .15, 0), x, .215, z) for x, z, r in ((-.05, .05, .04), (.03, .07, .032), (.0, .02, .03), (.07, .02, .026))]
cuerda(-.20, .02, -.62, .13); cuerda(.80, .018, .72, .15, .018, 4); [pon(None, bola(.062, 24), mat(0x2a2c30, "acero", .4), .86 + x, y, -1.22 + z) for x, y, z in ((0, .062, 0), (.125, .062, 0), (.0625, .062, .108), (.0625, .163, .036))]
for i in range(3): tubo([(-.7 + i * 1.3, .012, .35 + .2 * i), (-.4 + i * 1.3, .012, .42 + .2 * i), (-.25 + i * 1.3, .012, .30 + .2 * i)], .009, CUE())

# ================= MESA: el puesto del capitán =================
capa("mesa")
X0, X1, MZ_, MY = -2.3, -.14, .52, 1.06; W_ = X1 - X0
for i in range(5): tabla(None, W_ - .34, .198, .06, M2[i % 3], (X0 + X1) / 2 - .17, .10 + i * .207, MZ_ - .02 + u(-.005, .005), 0, 0, u(-.006, .006)); [clavo(None, x, .10 + i * .207 + u(-.04, .04), MZ_ + .013, .012) for x in (-.62, X0 + 1.0)]
barril(-.37, .30, 0, 1.42, .2, c=0xa86c38); tabla(None, W_ + .14, .08, .98, 0x9a6030, (X0 + X1) / 2 + .02, MY + .03, MZ_ - .40, r=.02); [tabla(None, W_ + .13, .012, .004, 0x3a2010, (X0 + X1) / 2 + .02, MY + .072, MZ_ - q, r=0) for q in (.16, .42, .68)]
tubo([(X0, MY + .02, MZ_ + .10), (-1.2, MY + .02, MZ_ + .105), (X1 + .06, MY + .02, MZ_ + .10)], .028, CUE()); [tubo([(X0 + .1 + i * .052, MY - .004, MZ_ + .118), (X0 + .13 + i * .052, MY + .046, MZ_ + .118)], .006, mat(0x8a6a3c, "tela")) for i in range(43)]
cartel(None, "placa", .72, .30, -.78, .80, MZ_ + .04, .02); YM = MY + .074
lamina(None, "mapa", .66, .48, -.76, YM + .004, .24, -PI2, 0, 0); [pon(None, capsula(.022, .48), PAPEL(), -.76 + q, YM + .02, .24, PI2) for q in (-.335, .335)]
g = grupo(None, -.42, YM, .40, -.22, 0, 0); pon(g, cil(.085, .095, .04, 40, .008), ORO(), 0, .03, 0); lamina(g, "brujula", .145, .145, 0, .0515, 0, -PI2, 0, .5); pon(g, toro(.082, .010, 40, 10), ORO(), 0, .052, 0, PI2)      # brújula
g = grupo(None, -1.02, YM, .02); pon(g, cil(.11, .12, .025, 36, .008), MAD(0x5a3a20), 0, .0125, 0); funde(g, [(-.035 + i * .014, .062, 0, .030) for i in range(6)], mat(0xc07a30, "hormigon", escala=9), .006, 2); pon(g, torno([(.098, 0), (.10, .06), (.085, .125), (.045, .165), (0, .175)], 40), (lambda m: (m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].__setattr__("default_value", .16), m)[1])(mat(0xdff4f8, "liso", .03, 0)), 0, .025, 0); pon(g, bola(.017, 16), ORO(), 0, .212, 0)      # la croqueta, bajo su campana
g = farol(-1.24, YM + .015, .33, 1.0, comun.RAIZ, 0); luz("punto", 0xffa040, 9, (-1.20, YM + .12, .46), tam=.06, grupo_="farol")
for i in range(26): a = i * 2.4; r = .085 * math.sqrt(i / 26); pon(None, cil(.026, .026, .007, 20, .002), ORO(), -1.12 + r * math.cos(a), YM + .006 + .035 * (1 - r / .085) * (i % 3) * .6, .44 + r * .7 * math.sin(a), u(-.3, .3), 0, u(-.3, .3))
g = grupo(None, -.62, YM, -.10); pon(g, torno([(.036, 0), (.040, .02), (.034, .045), (.018, .055), (.020, .066), (0, .066)], 24), mat(0x23262c, "liso", .15), 0, 0, 0); tubo([(0, .05, 0), (.05, .18, .01), (.13, .30, .02)], .004, mat(0xf4ecd8), g)
pon(g, caja(.028, .20, .004, .001), mat(0xd8402c, "tela"), .088, .235, .014, 0, 0, -.62)
g = grupo(None, -.27, YM, .20); pon(g, cil(.075, .085, .03, 28, .008), MAD(0x5a3a20), 0, .015, 0); pon(g, cil(.012, .015, .11, 16, .002), MAD(0x9a6434), 0, .08, 0); pon(g, capsula(.014, .20), MAD(0x9a6434), 0, .135, 0, 0, 0, PI2)      # la percha del loro
g = grupo(None, -.60, YM, .43, 0, .12, 0); pon(g, caja(.15, .026, .10, .006), HIE(), 0, .013, 0); pon(g, caja(.125, .012, .078, .003), mat(0x8a1a14, "tela"), 0, .026, 0)      # tampón
def saco(x, y, z, r=0, c=0x9c7f4c):
    g = grupo(None, x, y, z, 0, r, 0); pon(g, torno([(.0, 0), (.15, .01), (.19, .10), (.17, .24), (.09, .34), (.05, .37), (.085, .43), (.05, .42), (0, .40)], 36), mat(c, "tela", escala=.5), 0, 0, 0, s=(1, 1, .85)); pon(g, toro(.056, .013, 24, 8), CUE(), 0, .368, 0, PI2); return g
saco(-1.22, 0, .86, .3); saco(-.88, 0, .92, -.2, 0x8c7040); barril(-1.62, .85, 0, .85); cuerda(-.55, .02, .95, .12)

# ================= BODEGA: lo que hay bajo la escotilla =================
capa("bodega")
pon(None, plano(8, 9), mat(0x20120a), 0, 1.7, -1.80); pon(None, plano(8, 5), mat(0x160c06), 0, -.08, -.3, -PI2); [pon(None, plano(5, 9), mat(0x20120a), sx * 1.72, 1.7, -.3, 0, -sx * PI2) for sx in (-1, 1)]
for i in range(-9, 10): x = i * .222; tabla(None, 3.5, .07, .214, rnd.choice(M2), x, -.035 + u(-.003, .003), -.3, 0, PI2, r=.008)
for i in range(24): y = .08 + i * .165; tabla(None, 3.9, .158, .06, rnd.choice((0x8a5630, 0x7c4a28, 0x94603a)), 0, y, -1.74 + .012 * (i % 2), r=.012)
for sx in (-1, 1):      # los costados del casco, con sus cuadernas
    for i in range(24): y = .08 + i * .165; b = .28 * (1 - min(1, y / 2.2)) ** 2; tabla(None, 3.4, .158, .06, rnd.choice((0x8a5630, 0x7c4a28)), sx * (1.66 - b), y, -.2, 0, PI2, r=.012)
    for z in (-1.5, -.7, .1, .9): tubo([(sx * 1.30, 0, z), (sx * 1.44, .5, z), (sx * 1.56, 1.4, z), (sx * 1.56, 3.7, z)], .065, MAD(0x5e3a20))
for i in range(5): tabla(None, 4, .17, .17, 0x5e3a20, 0, 3.52, -1.55 + i * .68, r=.025)
for i in range(-9, 10): x = i * .222; [tabla(None, L_, .07, .214, rnd.choice(M2), x, 3.66, z, 0, PI2, r=.008) for L_, z in (((3.2, -.3),) if not .55 < x < 1.35 else ((1.0, -1.45), (1.05, .78)))]
tabla(None, 4, .30, .14, 0x7a4826, 0, 3.68, 1.30, r=.03); tabla(None, 4, .22, .14, 0x7a4826, 0, -.12, 1.32, r=.03)
g = grupo(None, .95, 0, -.72, -.16, 0, 0); [tabla(g, 3.9, .07, .06, 0xb37a42, q, 1.9, 0, 0, 0, PI2) for q in (-.23, .23)]; [tabla(g, .5, .045, .10, 0xbf8850, 0, .22 + i * .30, .03) for i in range(12)]      # escalera
def hamaca(x0, x1, y, z, c, c2, hondo=.42):
    def f(bm):
        N_, M_ = 24, 10; V = [[bm.verts.new((x0 + (x1 - x0) * i / N_, y - hondo * math.sin(PI * i / N_) ** .8 + .16 * (abs(j / M_ * 2 - 1) ** 2) * math.sin(PI * i / N_), z + (j / M_ - .5) * .62 * math.sin(PI * i / N_) ** .5)) for j in range(M_ + 1)] for i in range(N_ + 1)]
        [bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1])) for i in range(N_) for j in range(M_)]
    o = pon(None, comun._hace(("ham", x0, x1, y, z), f), mat(c, "tela")); q = o.modifiers.new("g", "SOLIDIFY"); q.thickness = .02
    [tubo([(x, y, z), (x + sg * .10, y + .16, z), (x + sg * .16, y + .34, z)], .012, CUE()) for x, sg in ((x0, -1), (x1, 1))]; pon(None, blando_(.30, .09, .20), mat(c2, "tela"), x0 + (x1 - x0) * .28, y - hondo * .70 + .07, z, 0, 0, .28)
def blando_(a, b, c): return caja(a, b, c, .04)
hamaca(-1.42, .12, 1.78, -1.30, 0x3f7f8a, 0xf0e4c8); hamaca(-1.42, .12, 2.66, -1.36, 0xc8803a, 0xe8c8b0, .36)
for x, y in ((-.62, 1.02), (.42, 2.35)):      # ojos de buey: agua verde al otro lado
    pon(None, toro(.17, .035, 40, 12), ORO(), x, y, -1.68); pon(None, cil(.16, .16, .02, 40, .002), brilla(0x3fb0b8, .9), x, y, -1.69, PI2); [clavo(None, x + .17 * math.sin(a), y + .17 * math.cos(a), -1.65, .013) for a in [i * PI / 4 for i in range(8)]]
for y, x, r in ((.30, -.62, .10), (.36, -.50, .05)): pass
barril(-1.12, -1.28, ry=.3); barril(-.62, -1.40, ry=1.2); barril(-.88, -1.36, .72, ry=.7, k=.95); [pon(None, cil(.17 - q * .02, .17 - q * .02, .11, 40, .02), mat(0xe8b23a, "liso", .5), -.10 + q * .02, .30 + q * .11 - .06, -1.42) for q in (0, 1)]; pon(None, caja(.5, .24, .42, .02), MAD(0x9a6434), -.10, .12, -1.42)
g = grupo(None, .46, 0, -1.40, 0, -.1, 0); pon(g, caja(.52, .40, .44, .02), MAD(0x9a6434), 0, .20, 0); [tabla(g, .53, .05, .02, 0x6e4022, 0, .20, .225, 0, 0, q) for q in (.62, -.62)]; [pon(g, bola(.055, 20), mat(c, "liso", .35), x, .44, z) for x, z, c in ((-.14, .06, 0xe88a2a), (-.02, .10, 0xe88a2a), (.10, .05, 0xf0a83a), (.02, -.04, 0xe88a2a), (.17, -.05, 0xd8c02a))]
cartel(None, "grumetes", .72, .25, -.60, 3.12, -1.60, .03); cartel(None, "menu", .34, .43, .50, 1.62, -1.62, -.04)
def jamon(x, y, z): g = grupo(None, x, y, z, 0, u(0, 3), u(-.08, .08)); tubo([(0, .40, 0), (0, .9, 0)], .007, CUE(), g); pon(g, torno([(0, -.16), (.07, -.15), (.115, -.05), (.10, .08), (.045, .20), (.026, .32), (.036, .37), (0, .40)], 28), mat(0xb0563c, "liso", .4), 0, 0, 0, s=(1, 1, .72)); pon(g, torno([(0, -.165), (.072, -.155), (.108, -.075), (.0, -.07)], 28), mat(0xf0d8b8, "liso", .5), .012, 0, .012, s=(1, 1, .72)); pon(g, cil(.02, .02, .07, 16, .006), mat(0xf4ecd8), 0, .40, 0)
jamon(.30, 2.78, -.95); jamon(.10, 2.84, -.85); [pon(None, bola(.042, 18), mat(0xf0e4c8, "liso", .5), -.16 + .012 * math.sin(i * 2), 3.30 - i * .075, -.9) for i in range(6)]      # jamones y ajos
farol(-.28, 2.62, -.35, 1.2, None, 30); tubo([(-.28, 2.95, -.35), (-.28, 3.5, -.35)], .008, CUE()); saco(-1.28, 0, .10, .5); saco(-1.22, 0, -.55, 0, 0x8c7040); g = grupo(None, 1.30, 0, .35); pon(g, cil(.17, .13, .24, 32, .01), MAD(0x9a6434), 0, .12, 0); cuerda(-.95, .02, .55, .15); barril(1.32, -.35, .235, .95, tumbado=.2)
for i in range(9): pon(None, cil(.03, .03, .008, 18, .002), ORO(), .2 + u(-.5, .5), .006, .5 + u(-.4, .3), 0, 0, 0)

# ================= LUCES =================
G = {}
for o in bpy.data.objects:
    if o.type == "LIGHT": G.setdefault("bodega" if o.location.y > .3 and o.location.z > 2.5 and abs(o.location.x + .28) < .01 else o["grupo"], []).append(o)
def L(gr, *a, **k): G.setdefault(gr, []).append(luz(*a, **k))
L("base", "panel", 0xffffff, 70, (0, 7, 3), (0, 0, -.5), 6); L("base", "panel", 0xd8e8ff, 60, (-5, 3.5, 4), (0, 1, 0), 3); L("base", "panel", 0xffe8c8, 40, (3.5, 2.5, 5), (0, 1, 0), 3)
L("sol", "sol", 0xffffff, 3.1, (3.4, 5.4, 4.6), (0, 0, -.6), .05); L("sol", "sol", 0xffffff, .9, (-2.2, 3.6, -5), (0, .6, 0), .1)
L("bodega", "foco", 0xfff0c8, 150, (.95, 5.2, -.25), (.85, 0, -.2), .12, .55); L("bodega", "panel", 0xffd0a0, 260, (.6, 3.2, 4.2), (0, 1, -1), 2.2); L("bodega", "punto", 0xffa050, 18, (-1.0, 2.2, .5), tam=.15); L("bodega", "punto", 0x60d0d8, 5, (-.62, 1.02, -1.45), tam=.15); L("bodega", "punto", 0x60d0d8, 5, (.42, 2.35, -1.45), tam=.15)
AMB = dict(base=(0xc8d8e8, .42), sol=(0, 0), farol=(0, 0))

fv = 2 * math.atan(math.tan(math.radians(16)) * 2040 / 1920); cam = camara((0, 2.35, 8.58), (0, 1.79, 0), fov=fv); bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as wv
def px(x, y, z): v = wv(s, cam, Vector((x, -z, y))); return [round(v.x * 1200 - 60, 1), round((1 - v.y) * 2040 - 60, 1)]
s.render.resolution_x, s.render.resolution_y = 1200, 2040
for q in QUE:
    if q == "medidas": print({"bajo_cubierta": px(0, -.27, 1.37), "techo_bodega": px(0, 3.83, 1.37), "suelo_bodega": px(0, -.23, 1.39), "escotilla": px(EX, EH, EZ), "hueco": [px(HUECO[0], 0, ZB), px(HUECO[1], 0, ZB)], "percha": px(-.27, YM + .15, .20), "placa": px(-.78, .80, .60)}); continue
    t0 = time.time(); c, l = q.split(":"); W, H = int(1200 * ESC), int(2040 * ESC)
    if l == "prof":      # a qué distancia está cada punto de la mesa: rojo = parte gruesa, verde = parte fina (6,5 a 10,5 m)
        m = bpy.data.materials.new("prof"); m.use_nodes = True; tr = m.node_tree; tr.nodes.clear(); N = tr.nodes.new; ca = N("ShaderNodeCameraData"); K = tr.links.new
        def mt(op, x, y=None):
            n = N("ShaderNodeMath"); n.operation = op; K(x, n.inputs[0])
            if y is not None: n.inputs[1].default_value = y
            return n.outputs[0]
        d = mt("MULTIPLY", mt("SUBTRACT", ca.outputs["View Z Depth"], 6.5), 255 / 4); co = N("ShaderNodeCombineColor"); K(mt("DIVIDE", mt("FLOOR", d), 255), co.inputs[0]); K(mt("FRACT", d), co.inputs[1]); e = N("ShaderNodeEmission"); K(co.outputs[0], e.inputs[0]); o_ = N("ShaderNodeOutputMaterial"); K(e.outputs[0], o_.inputs[0])
        for p, O in PARTES.items():
            for o in O: o.hide_render = p != c; o.visible_camera = True
        bpy.context.view_layer.material_override = m; s.view_settings.view_transform = "Raw"; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = "BOX"; s.cycles.filter_width = .01; s.render.dither_intensity = 0; s.cycles.max_bounces = 0
        saca(f"{SAL}/{c}_prof.png", W, H, 1); print("HECHO", q, flush=True); break
    bod = c == "bodega"
    for p, O in PARTES.items():
        for o in O:
            n = o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else ""; ajeno = n in EMI and EMI[n][0] != l and EMI[n][0] != "base" and not bod
            o.visible_camera = p == c; o.hide_render = ajeno or (p == "bodega") != bod
    for g_, O in G.items():
        for o in O: o.hide_render = g_ != ("bodega" if bod else l)
    for n, (g_, k) in EMI.items(): e = next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == "EMISSION"); e.inputs[1].default_value = k if g_ == l or bod else 0
    ambiente(*((0x9a8a80, .34) if bod else AMB[l])); saca(f"{SAL}/{c}_{l}.png", W, H, MU); print("HECHO", q, round(time.time() - t0), "s", flush=True)
