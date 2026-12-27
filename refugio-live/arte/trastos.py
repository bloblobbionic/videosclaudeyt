"""python trastos.py <salida> <cuáles…>: los trastos de las escenas (243 px por metro, como los personajes). Cada uno sale en <salida>/<nombre>.png
bota ovni ovniluz perro0…perro5 globos bola guante muelle nube jaula gallina0 gallina1 martillo cucharon regadera fregona tapa caja cajab paquete lata radio carro huevo"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piezas import *; import comun
SAL = sys.argv[1]; Q = sys.argv[2:]; os.makedirs(SAL, exist_ok=True); MU = int(os.environ.get("MU", 48)); PM = 243.5; ESC = float(os.environ.get("ESCALA", 1))


def luces():
    ambiente(0x46548a, .6); luz("panel", 0xffcf9c, 620, (3.6, 5.2, 5.2), (0, 1, 0), 1.6); luz("panel", 0x57b4ff, 620, (-4.2, 3.6, -4.2), (0, 1.1, 0), 1.6); luz("panel", 0xff8a4a, 170, (4.6, 1.6, -3.4), (0, .9, 0), 1.4); luz("panel", 0x8898e8, 110, (-3.5, 1.4, 5), (0, .9, 0), 3)


def cristal(c, a=.22):
    m = bpy.data.materials.new("cristal"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value = lin(c); b["Alpha"].default_value = a; b["Roughness"].default_value = .05; b["Coat Weight"].default_value = 1; return m


def ojos(g, x, y, z, r, sep, mira=0, eje="z"):      # ojos redondos de dibujo animado
    for l in (-1, 1): pon(g, bola(r), mat(0xffffff, "liso", .15, 0), x + l * sep, y, z, s=(1, 1.12, .6)); pon(g, bola(r * .52), mat(0x15101c, "liso", .1, 0), x + l * sep + mira, y - r * .1, z + r * .45, s=(1, 1.1, .5)); pon(g, bola(r * .17), mat(0xffffff, "brilla", fuerza=2.5), x + l * sep + mira + r * .2, y + r * .2, z + r * .70)


def bota(g):      # bota militar gigante con pernera: la puntera mira a la izquierda
    c = mat(0x7a4326, "goma", .45, .35); s = mat(0x1d1a20, "goma", .7); ro = mat(0xc23a2a, "tela")
    pon(g, bloque(1.42, .20, .72, .08), s, -.22, .10, 0); [pon(g, bloque(.13, .10, .76, .03), s, -.80 + i * .2, .04, 0) for i in range(7)]; pon(g, bloque(.34, .16, .74, .05), s, .30, .10, 0)
    funde(g, [(-.62, .40, 0, .30, (1.15, .85, 1.05)), (-.30, .44, 0, .31, (1.1, .95, 1.0)), (.0, .52, 0, .34, (1, 1.1, .95)), (.22, .46, 0, .32, (.9, 1.1, 1))], c, .03, 5); pon(g, bloque(.62, .95, .60, .16, "manga"), c, .16, .95, 0); anillo(g, .34, .33, 1.42, .06, mat(0x5a2f1c, "goma"), .16)
    pon(g, bloque(.60, .20, .64, .06), mat(0x5a2f1c, "goma"), -.66, .27, 0)
    for i in range(5): y = .66 + i * .15; x = -.24 + i * .035; pon(g, tubo([(x, y, .30), (x - .05, y + .03, .1), (x - .05, y + .03, -.1), (x, y, -.30)], .028), ro); pon(g, tubo([(x, y, .30), (x + .02, y + .02, .33)], .03), ro)
    for l in (-1, 1): pon(g, tubo([(-.10, 1.27, .31), (-.22, 1.34, .36), (-.34, 1.28, .38 + l * .02), (-.24, 1.18, .37), (-.10, 1.25, .32)], .024), ro, 0, l * .02, 0)
    t = mat(0x4a5a32, "tela"); pon(g, bloque(.78, 1.5, .76, .2, "pierna"), t, .18, 2.14, 0); pon(g, bloque(.86, .20, .84, .09, "saco"), mat(0x3b4a28, "tela"), .18, 1.50, 0); pon(g, bloque(.40, .42, .05, .03), mat(0x8a5a2c, "tela"), .20, 2.30, .39, 0, 0, .1); remate(g, .20, 2.30, .42, .33, .35)


def ovni(g):
    m = mat(0xdfe6f4, "liso", .18, .05); v = mat(0x7a3fd0, "liso", .25, .05)
    pon(g, torno([(0, .30), (.55, .32), (.95, .46), (1.28, .62), (1.30, .68), (.98, .80), (.55, .92), (0, .95)], 64), m); pon(g, toro(1.27, .055, 64, 12), v, 0, .65, 0, PI / 2); pon(g, toro(.60, .05, 48, 12), v, 0, .915, 0, PI / 2); pon(g, torno([(0, .20), (.34, .20), (.42, .30), (.40, .36), (0, .36)], 40), v); pon(g, cil(.32, .32, .03), mat(0xb6ff7a, "brilla", fuerza=9), 0, .195, 0)
    for i in range(16): a = 2 * PI * i / 16; pon(g, bola(.062, 16), mat([0xffd23f, 0xff5fa2, 0x7dffb0, 0x6fd0ff][i % 4], "brilla", fuerza=7), sin(a) * 1.10, .555, cos(a) * 1.10)
    p = mat(0x7ddc4a, "piel", .4); pon(g, bola(.27), p, 0, 1.17, 0, s=(1.05, .95, .9)); pon(g, capsula(.13, .16), p, 0, .95, 0)
    for l in (-1, 1): pon(g, bola(.105), mat(0x120d1c, "liso", .06, 0), l * .125, 1.18, .20, 0, 0, l * -.35, (.85, 1.25, .5)); pon(g, bola(.022), mat(0xffffff, "brilla", fuerza=3), l * .125 + .03, 1.235, .262); pon(g, tubo([(l * .10, 1.38, 0), (l * .15, 1.50, 0), (l * .20, 1.55, 0)], .018), p); pon(g, bola(.045), mat(0xff5fa2, "brilla", fuerza=4), l * .20, 1.56, 0)
    pon(g, tubo([(-.07, 1.02, .235), (0, .985, .25), (.07, 1.02, .235)], .012), mat(0x2a4a18, "liso")); pon(g, casquete(.56, .5), cristal(0xbfe8ff, .16), 0, .92, 0)


def perro(g, f):      # corre hacia la izquierda; f: 0..1 del galope
    c = mat(0xc98242, "tela", .8); b = mat(0xf6e6cc, "tela", .85); n = mat(0x1a141c, "liso", .25, 0); ro = mat(0xd22f2a, "liso", .4); a = 2 * PI * f; y = .10 * abs(sin(a)); q = grupo(g, 0, y, 0, 0, 0, .10 * sin(a + .6))
    pon(q, bloque(1.02, .46, .46, .15), c, .10, .72, 0); pon(q, bloque(.70, .20, .40, .09), b, .02, .56, 0); pon(q, bloque(.34, .30, .475, .1), mat(0x8a5426, "tela", .8), .30, .84, 0); pon(q, tubo([(.58, .86, 0), (.76, 1.0, 0), (.86, 1.20, .06 * sin(a * 2))], lambda t: .07 - .03 * t), c); pon(q, bola(.05), b, .87, 1.22, .06 * sin(a * 2))
    h = grupo(q, -.56, 1.02, 0, 0, -.42, .06 * sin(a)); pon(h, bloque(.50, .48, .54, .15), c); pon(h, bloque(.30, .24, .34, .09), b, -.32, -.08, 0); pon(h, bola(.075), n, -.47, .02, 0, s=(.8, .8, 1.1)); pon(h, bloque(.28, .07, .30, .03), mat(0x7a1c1c, "liso"), -.30, -.235, 0, 0, 0, .28); pon(h, bloque(.20, .035, .16, .015), mat(0xff7a8a, "liso", .3), -.40, -.215, 0, 0, 0, .30)
    [pon(h, cil(.001, .028, .06, 10, 0), mat(0xffffff, "liso", .2, 0), -.44, -.19, k * .10, PI) for k in (-1, 1)]
    for l in (-1, 1): pon(h, bloque(.09, .34, .20, .05), mat(0x8a5426, "tela", .8), .10, .12 + .07 * sin(a), l * .30, l * .35, 0, .25 * sin(a)); pon(h, bola(.075), mat(0xffffff, "liso", .15, 0), -.235, .10, l * .135, s=(.6, 1.1, 1)); pon(h, bola(.042), n, -.275, .095, l * .135, s=(.6, 1.1, 1)); pon(h, bloque(.05, .045, .17, .02), mat(0x5a3416, "tela"), -.25, .20, l * .135, l * .45, 0, 0)
    pon(q, toro(.235, .04, 32, 10), ro, -.36, .86, 0, 0, PI / 2 - .3, .35, (1, 1.1, 1)); pon(q, cil(.065, .065, .03, 20), mat(0xf0c030, "acero", .25), -.52, .68, .10, PI / 2, -.6, 0)
    for x, l, d in ((-.26, 1, 0), (-.26, -1, .7), (.46, 1, 2.5), (.46, -1, 3.2)):
        t = .95 * sin(a + d); k = grupo(q, x, .58, l * .15, 0, 0, t); pon(k, capsula(.085, .26), c, 0, -.14, 0); k2 = grupo(k, 0, -.28, 0, 0, 0, -.8 * max(0, cos(a + d))); pon(k2, capsula(.07, .16), c, 0, -.09, 0); pon(k2, bloque(.20, .11, .17, .05), b, -.03, -.21, 0)


def globos(g):
    for i, (x, y, z, c) in enumerate(((x, y - .85, z, c) for x, y, z, c in ((-.42, 2.10, .05, 0xe8323f), (.38, 2.20, .0, 0x2f8fe0), (-.02, 2.62, -.1, 0xffc62e), (.02, 1.92, .25, 0x3ecb7d), (-.36, 2.62, -.2, 0xc659d6), (.42, 2.70, -.2, 0xff8a2a)))):
        m = mat(c, "liso", .12, 0); pon(g, torno([(0, -.36), (.05, -.33), (.17, -.20), (.27, .0), (.28, .14), (.20, .30), (0, .36)], 40), m, x, y, z, 0, 0, -x * .25); pon(g, cil(.02, .05, .06, 14), m, x * .92, y - .38, z); pon(g, tubo([(x * .92, y - .40, z), (x * .5, .7, z * .5), (0, .0, 0)], .008), mat(0xe8e0d0, "tela")); pon(g, bola(.05), mat(0xffffff, "brilla", fuerza=1.4), x + .11, y + .17, z + .22, 0, 0, -.6, (.6, 1.3, .4))


def bola_(g):      # bola de derribo con cara de pocos amigos y pinchos
    m = mat(0x8a5a4a, "metal", .4, .35); pon(g, bola(.80, 48), m, 0, .95, 0)
    for i in range(26): k = 1 - 2 * (i + .5) / 26; a = i * 2.39996; r = math.sqrt(1 - k * k); d = Vector((r * cos(a), k, r * sin(a))); o = pon(g, cil(.012, .11, .24, 16, .004), mat(0xd8dcea, "liso", .25, .05), d.x * .88, .95 + d.y * .88, d.z * .88); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)


def guante(g):      # guante de boxeo hacia la izquierda; el muelle se estira aparte
    m = mat(0xd3202a, "liso", .3, .06); funde(g, [(-.28, .50, 0, .34, (1, 1.05, 1.1)), (-.05, .55, 0, .36, (1, 1, 1.05)), (.16, .50, 0, .28, (1, 1.05, 1.05)), (-.16, .74, .20, .17, (1.6, .8, .9))], m, .03, 5); pon(g, bloque(.30, .52, .56, .12), mat(0xf4ead2, "liso", .4), .44, .48, 0); anillo(g, .001, .001, 0, .001, m); [pon(g, bloque(.31, .05, .575, .02), m, .44, y, 0) for y in (.36, .60)]; pon(g, cil(.20, .20, .06, 32), mat(0x9a9eac, "acero", .3), .62, .48, 0, 0, 0, PI / 2)


def muelle(g): pon(g, tubo([(-1.0 + 2.0 * i / 220, .5 + .17 * sin(i / 220 * 2 * PI * 11), .17 * cos(i / 220 * 2 * PI * 11)) for i in range(221)], .032), mat(0xc4c8d4, "acero", .22))


def nube(g):
    m = mat(0x5b6480, "tela", .95); funde(g, [(-.52, .42, 0, .30), (-.18, .56, .05, .40), (.22, .60, 0, .42), (.58, .42, 0, .30), (0, .36, .1, .36, (1.7, .75, 1))], m, .03, 5)
    ojos(g, .02, .50, .46, .085, .17, -.01); [pon(g, bloque(.20, .05, .05, .02), mat(0x232840, "tela"), .02 + l * .17, .62, .52, 0, 0, l * .45) for l in (-1, 1)]; pon(g, tubo([(-.09, .30, .50), (.02, .345, .52), (.13, .30, .50)], .018), mat(0x232840, "liso"))


def jaula(g):
    m = mat(0x7a8090, "metal", .35, .45); a, b, h = .78, .62, 2.25
    for y in (.06, h): pon(g, bloque(a * 2 + .16, .13, .13, .03), m, 0, y, b); pon(g, bloque(a * 2 + .16, .13, .13, .03), m, 0, y, -b); [pon(g, bloque(.13, .13, b * 2, .03), m, l * a, y, 0) for l in (-1, 1)]
    for i in range(7): pon(g, cil(.035, .035, h, 16), m, -a + i * a / 3, h / 2, b); pon(g, cil(.035, .035, h, 16), m, -a + i * a / 3, h / 2, -b)
    pon(g, bloque(a * 2 + .1, .08, b * 2, .03), m, 0, h, 0); pon(g, toro(.13, .035, 24, 10), mat(0xc4c8d4, "acero"), 0, h + .20, 0); pon(g, bloque(.80, .36, .05, .03), mat(0xe2a818, "liso", .5, .4), 0, 1.98, b + .06)
    c = bpy.data.curves.new("n", "FONT"); c.body = "PELIGRO"; c.font = bpy.data.fonts.load(FT); c.size = .19; c.align_x = c.align_y = "CENTER"; c.extrude = .008; o = pon(g, bola(.001), m); t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t); t.parent = g; t.location = (0, 1.98, b + .09); c.materials.append(mat(0x1b1512, "liso"))


def gallina(g, k):      # 0 andando, 1 picoteando. Mira a la izquierda
    b = mat(0xf4ead8, "tela", .8); r = mat(0xd8262a, "liso", .35); n = mat(0xf0a020, "liso", .35); q = grupo(g, 0, .20, 0, 0, 0, .42 if k else 0); funde(q, [(0, .20, 0, .21, (1.2, .95, 1)), (.18, .30, 0, .13, (1, 1.2, .8)), (.26, .40, 0, .08, (.9, 1.4, .6))], b, .018, 4); [pon(q, bola(.14), mat(0xe2d2b4, "tela", .8), .04, .22, l * .16, 0, 0, .15, (1.15, .75, .45)) for l in (-1, 1)]
    h = grupo(q, -.20, .40, 0, 0, 0, .25 if k else 0); pon(h, capsula(.085, .16), b, 0, .02, 0, 0, 0, .15); pon(h, bola(.11), b, -.03, .16, 0); pon(h, cil(.001, .045, .13, 14, 0), n, -.17, .15, 0, 0, 0, PI / 2); [pon(h, bola(.038), r, -.07 + i * .05, .275 - abs(i - 1) * .012, 0, s=(1, 1.3, .6)) for i in range(3)]; pon(h, bola(.035), r, -.11, .07, 0, s=(.8, 1.4, .6))
    for l in (-1, 1): pon(h, bola(.026), mat(0x15101c, "liso", .1, 0), -.075, .185, l * .085); pon(g, cil(.014, .014, .20, 8), n, .02 + l * .05, .11, l * .07, 0, 0, l * .15); pon(g, bloque(.13, .025, .10, .01), n, -.01 + l * .06, .015, l * .07)


def tapa(g):      # chapas de la trampilla, abiertas a los lados
    m = mat(0x5d6672, "chapa", .42, .5)
    for l in (-1, 1): q = grupo(g, l * .62, 0, 0, 0, 0, -l * .62); pon(q, bloque(.62, .06, 1.10, .02), m, -l * 0 + l * .0, .31, 0, 0, 0, PI / 2); [pon(q, bloque(.03, .62, .08, .01), mat(0xe2a818, "liso", .5), -l * .035, .31, z) for z in (-.38, 0, .38)]


CUAL = dict(bota=bota, ovni=ovni, globos=globos, bola=bola_, guante=guante, muelle=muelle, nube=nube, jaula=jaula)
def martillo(g): pon(g, cil(.03, .035, .62, 16), mat(0xb8763c, "madera"), 0, .31, 0); pon(g, bloque(.34, .15, .15, .03), mat(0x8a90a0, "acero", .3), 0, .64, 0); pon(g, bloque(.05, .17, .17, .02), mat(0xd22f2a, "liso"), .13, .64, 0)
def cucharon(g): pon(g, cil(.02, .025, .78, 14), mat(0xb8763c, "madera"), 0, .39, 0); pon(g, bola(.12), mat(0xc4c8d4, "acero", .25), 0, .0, 0, s=(1, .7, 1))
def fregona(g): pon(g, cil(.024, .024, 1.05, 14), mat(0xd22f2a, "liso", .4), 0, .62, 0); pon(g, cil(.05, .09, .12, 20), mat(0x2f8fe0, "liso", .4), 0, .14, 0); [pon(g, tubo([(sin(a) * .05, .10, cos(a) * .05), (sin(a) * .13, .03, cos(a) * .13), (sin(a) * .16, -.10, cos(a) * .16)], .024), mat(0xf4ead8, "tela")) for a in (i * PI / 8 for i in range(16))]
def regadera(g):
    m = mat(0x2fa07a, "liso", .3, .15); pon(g, cil(.17, .20, .34, 32), m, 0, .19, 0); pon(g, tubo([(-.14, .12, 0), (-.34, .26, 0), (-.46, .42, 0)], .035), m); pon(g, cil(.09, .04, .09, 24), mat(0xc4c8d4, "acero"), -.49, .46, 0, 0, 0, .75); pon(g, tubo([(-.02, .36, 0), (.12, .52, 0), (.28, .40, 0), (.19, .12, 0)], .026), m)
def cajon(g, abierta=0, y=0):      # el paquete que cae del cielo
    q = grupo(g, 0, y, 0); m = mat(0xb8803f, "madera"); o = mat(0x8a5a2c, "madera"); pon(q, bloque(1.0, .78, .8, .03), m, 0, .39, 0)
    for l in (-1, 1): pon(q, bloque(.13, .84, .86, .02), o, l * .46, .41, 0); pon(q, bloque(1.06, .12, .06, .02), o, 0, .41 + l * .34, .42)
    pon(q, bloque(1.30, .10, .05, .02), o, 0, .41, .43, 0, 0, .62); pon(q, cil(.20, .20, .03, 32), mat(0xf4ead8, "liso", .4), 0, .41, .47, PI / 2); r = mat(0xd3202a, "liso", .4); pon(q, bloque(.25, .08, .03, .01), r, 0, .41, .49); pon(q, bloque(.08, .25, .03, .01), r, 0, .41, .49)
    if not abierta: pon(q, bloque(1.10, .10, .90, .03), o, 0, .83, 0); return
    pon(q, bloque(1.10, .09, .90, .03), o, .62, .60, -.10, 0, 0, -1.25); pon(q, bloque(.84, .05, .66, .01), mat(0x2a1a10), 0, .79, 0)
    for i in range(8): x = -.32 + (i % 4) * .21; z = -.14 + (i // 4) * .28; pon(q, cil(.09, .09, .24, 24, .01), mat([0xc8402c, 0xe0a030, 0x4a8a58, 0x3a6aa0][i % 4], "liso", .35, .1), x, .88 + (i * 7 % 3) * .04, z); pon(q, cil(.092, .092, .02, 24, .004), mat(0xc4c8d4, "acero"), x, 1.0 + (i * 7 % 3) * .04, z)
    pon(q, bloque(.12, .5, .12, .05), mat(0xd8a050, "tela"), .30, 1.05, .16, 0, 0, -.35); pon(q, tubo([(-.36, .95, .2), (-.42, 1.15, .2), (-.36, 1.28, .22)], .03), mat(0xd22f2a, "liso"))


def paquete(g):      # con su paracaídas
    cajon(g); k = 10; R = 1.15; L = []
    for i in range(k):
        a0, a1 = 2 * PI * i / k, 2 * PI * (i + 1) / k; c = mat([0xe8323f, 0xf6ecd8][i % 2], "tela", .7)
        def f(bm, a0=a0, a1=a1):
            V = [[bm.verts.new((R * sin(a0 + (a1 - a0) * u / 6) * sin(t * PI / 2 / 9 * 1.06) * (1 - .05 * math.sin(PI * u / 6) * (t / 9)), R * .85 * cos(t * PI / 2 / 9 * 1.06), R * cos(a0 + (a1 - a0) * u / 6) * sin(t * PI / 2 / 9 * 1.06))) for u in range(7)] for t in range(1, 10)]
            for p, q in zip(V, V[1:]):
                for u in range(6): bm.faces.new((p[u], p[u + 1], q[u + 1], q[u]))
        o = pon(g, comun._hace(("para", i), f), c, 0, 2.25, 0); d = o.modifiers.new("g", "SOLIDIFY"); d.thickness = .02; L.append((R * sin(a0) * .99, 2.15, R * cos(a0) * .99))
    for x, y, z in L: pon(g, tubo([(x, y, z), (x * .36, .86, z * .32)], .009), mat(0xe8e0d0, "tela"))


def lata(g): pon(g, cil(.17, .17, .46, 32, .012), mat(0xd3322c, "liso", .3, .05), 0, .24, 0); pon(g, cil(.173, .173, .16, 32, 0), mat(0xf6ecd8, "liso", .4), 0, .24, 0); [pon(g, cil(.178, .178, .025, 32, .006), mat(0xc4c8d4, "acero", .2), 0, y, 0) for y in (.02, .46)]


def radio(g):      # el radiocasete del zombi
    pon(g, bloque(1.0, .56, .28, .05), mat(0x2c2f3c, "liso", .3, .1), 0, .30, 0); pon(g, tubo([(-.42, .56, 0), (-.40, .74, 0), (.40, .74, 0), (.42, .56, 0)], .03), mat(0xc4c8d4, "acero", .25))
    for l in (-1, 1): pon(g, toro(.17, .025, 32, 10), mat(0xff4ac0, "brilla", fuerza=2.5), l * .30, .27, .145); pon(g, cil(.165, .165, .03, 32), mat(0x101014), l * .30, .27, .14, PI / 2); pon(g, bola(.07), mat(0xe8c84a, "acero", .25), l * .30, .27, .15, s=(1, 1, .5))
    pon(g, bloque(.20, .14, .03, .01), mat(0x5fe0ff, "brilla", fuerza=2), 0, .24, .145); [pon(g, bloque(.05, .03 + .03 * (i * 5 % 4), .02, .004), mat([0x7dffb0, 0xffd23f, 0xff5fa2][i % 3], "brilla", fuerza=4), -.14 + i * .07, .42, .145) for i in range(5)]


def carro(g):      # el puesto del vendedor
    m = mat(0x8a3fa0, "madera"); o = mat(0xe0b040, "liso", .35); pon(g, bloque(1.7, .62, .8, .04), m, 0, .72, 0); [pon(g, bloque(1.78, .07, .88, .02), o, 0, y, 0) for y in (.43, 1.04)]
    for l in (-1, 1): q = l * .52; pon(g, toro(.30, .045, 36, 10), mat(0x5a3820, "madera"), q, .33, .44); [pon(g, bloque(.56, .04, .04, .01), mat(0xb07a44, "madera"), q, .33, .44, 0, 0, i * PI / 4) for i in range(4)]; pon(g, bola(.06), o, q, .33, .48); pon(g, cil(.035, .035, 1.35, 14), mat(0x5a3820, "madera"), l * .80, 1.7, .3)
    for i in range(8): pon(g, bloque(.225, .06, .95, .015), mat([0xf6ecd8, 0x8a3fa0][i % 2], "tela"), -.80 + i * .228, 2.40, .12, .16); pon(g, bola(.112, 16), mat([0xf6ecd8, 0x8a3fa0][i % 2], "tela"), -.80 + i * .228, 2.29, .60, s=(1, .8, .2))
    pon(g, torno([(.10, 0), (.16, .10), (.15, .26), (.06, .33), (.07, .42), (0, .42)]), mat(0x5fd07a, "liso", .1, 0), -.62, 1.08, .1); pon(g, bola(.17), mat(0xf0e8d8, "liso", .3), -.18, 1.24, .05); [pon(g, bola(.045), mat(0x15101c), -.18 + l * .07, 1.27, .19) for l in (-1, 1)]; pon(g, cil(.09, .09, .26, 24), mat(0xc8402c, "liso", .3), .16, 1.20, .1); pon(g, bloque(.30, .22, .22, .04), mat(0x2f8fe0, "liso", .3), .52, 1.18, .1); pon(g, tubo([(.52, 1.28, .1), (.66, 1.55, .1)], .012), mat(0xc4c8d4, "acero"))
    pon(g, bloque(1.0, .34, .04, .02), mat(0xf6ecd8, "liso", .4), 0, .73, .43); c = bpy.data.curves.new("n", "FONT"); c.body = "OFERTÓN"; c.font = bpy.data.fonts.load(FT); c.size = .23; c.align_x = c.align_y = "CENTER"; c.extrude = .006; t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t); t.parent = g; t.location = (0, .73, .46); c.materials.append(mat(0xb3201c, "liso"))


def huevo(g): pon(g, torno([(0, 0), (.12, .04), (.17, .16), (.13, .32), (0, .42)]), mat(0xf6e2c0, "liso", .3, 0), 0, 0, 0)
CUAL.update(caja=cajon, cajab=lambda g: cajon(g, 1), paquete=paquete, lata=lata, radio=radio, carro=carro, huevo=huevo)
CUAL.update(martillo=martillo, cucharon=cucharon, fregona=fregona, regadera=regadera, tapa=tapa)
FT = os.environ.get("TITULO", "")
TAM = dict(bota=(3.0, 3.1), ovni=(3.0, 2.0), globos=(1.8, 3.3), bola=(2.3, 2.3), guante=(1.7, 1.5), muelle=(2.3, 1.1), nube=(2.2, 1.4), jaula=(2.2, 2.9), perro=(2.4, 1.7), gallina=(1.2, 1.1), martillo=(.8, 1), cucharon=(.6, 1.1), fregona=(.7, 1.5), regadera=(1.2, 1.0), tapa=(2.4, 1.2), caja=(1.7, 1.3), cajab=(2.2, 1.7), paquete=(2.7, 3.7), lata=(.7, .8), radio=(1.4, 1.1), carro=(2.4, 2.9), huevo=(.6, .7))
GIR = dict(bota=.35, globos=0, bola=0, guante=.3, muelle=.0, nube=0, ovni=0, jaula=.18, perro=.62, gallina=.3, caja=.35, cajab=.35, paquete=.35, carro=-.3, radio=.25)
if __name__ == "__main__":
    for q in Q:
        t0 = time.time(); k = q.rstrip("0123456789"); s = empieza(); s.view_settings.look = "AgX - Medium High Contrast"; luces(); g = grupo(None, 0, 0, 0, .12 if k in ("ovni", "tapa") else 0, GIR.get(k, 0), 0); n = q[len(k):]
        if k == "perro": perro(g, int(n) / 6)
        elif k == "gallina": gallina(g, int(n))
        else: CUAL[k](g)
        w, h = TAM[k]; W, H = int(w * PM * ESC), int(h * PM * ESC); c = camara((0, h / 2 - .12, 12), (0, h / 2 - .12, 0), h); saca(f"{SAL}/{q}.png", W, H, MU); print("HECHO", q, round(time.time() - t0, 1), flush=True)
