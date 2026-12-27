"""python bunker.py <salida> <pinturas> <plantilla.ttf> <capa:luz>…   (ESCALA=.4 para pruebas, MU=muestras)
Decorado del juego nuclear. Capas: fuera, tunel, hoja (la puerta redonda), muro (pared y suelo), mesa. Luces: base, verde, roja, calida.
Cada luz sale en su propia imagen (sin comprimir la luz): la página las suma y así parpadean o se encienden de verdad"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
import comun
SAL, PIN, FT = sys.argv[1:4]; QUE = sys.argv[4:]; ESC = float(os.environ.get("ESCALA", 1.25)); MU = int(os.environ.get("MU", 110)); os.makedirs(SAL, exist_ok=True)
s = empieza(); s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"; s.cycles.sample_clamp_indirect = 3
P = lambda n: imagen(f"{PIN}/{n}.png"); capa = lambda n: PARTE.__setitem__(0, n); u = lambda a, b: a + (b - a) * rnd.random(); PI2 = PI / 2
DX, DY, DR = .42, 1.45, 1.17      # centro y radio de la puerta redonda
ZM = -1.4                         # cara delantera de la pared
EMI = {}                          # material -> (luz a la que pertenece, fuerza)


def brilla(c, k, luz_="base", img=None):
    m = mat(c, "brilla", fuerza=k, img=img, escala=hash(luz_) % 97 + 1.0); EMI[m.name] = (luz_, k); return m


def pinta(img, tipo="", rug=.55, metal=0.0, rep=None):
    k = ("pin", img, rug, metal, rep)
    if k in comun._mat: return comun._mat[k]
    m = comun._mat[k] = bpy.data.materials.new("pin_" + img); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = t.nodes.new("ShaderNodeTexImage"); i.image = P(img)
    if rep: uv = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (*rep, 1); t.links.new(uv.outputs["UV"], mp.inputs[0]); t.links.new(mp.outputs[0], i.inputs[0])
    t.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal
    n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 30; n.inputs["Detail"].default_value = 6; bu = t.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .12; bu.inputs["Distance"].default_value = .02; t.links.new(n.outputs[0], bu.inputs["Height"]); t.links.new(bu.outputs[0], b.inputs["Normal"]); return m


def lamina(padre, img, a, b, x, y, z, rx=0, ry=0, rz=0, **k):
    me = plano(a, b).copy(); me.materials.clear(); return pon(padre, me, pinta(img, **k), x, y, z, rx, ry, rz)


def letrero(padre, img, a, b, x, y, z, rz=0, gr=.03, tornillos=True, marco=0x2a2c30):
    g = grupo(padre, x, y, z, 0, 0, rz); pon(g, caja(a + .02, b + .02, gr, .008), mat(marco, "metal", .5), 0, 0, 0); lamina(g, img, a, b, 0, 0, gr / 2 + .003)
    if tornillos: [pon(g, bola(.014, 12), mat(0x8a8c90, "acero", .35), sx * (a / 2 - .03), sy * (b / 2 - .03), gr / 2 + .004, s=(1, 1, .5)) for sx in (-1, 1) for sy in (-1, 1)]
    return g


def tubo(pts, r, m, padre=None):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; q = c.splines.new("NURBS"); q.points.add(len(pts) - 1); q.use_endpoint_u = True; q.order_u = 3
    for p, v in zip(q.points, pts): p.co = (*v, 1)
    c.materials.append(mat(m) if isinstance(m, int) else m); o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.parent = padre or comun.RAIZ; PARTES.setdefault(PARTE[0], []).append(o); return o


def aro(R0, R1, z0, z1, m, x, y, n=96, img=None):
    """anillo plano con grosor; con img, la textura da la vuelta por la cara de delante"""
    def f(bm):
        uv = bm.loops.layers.uv.new("UVMap"); A = []
        for i in range(n): a = 2 * PI * i / n; c_, s_ = math.cos(a), math.sin(a); A.append([bm.verts.new((r * c_, r * s_, z)) for r, z in ((R0, z0), (R1, z0), (R1, z1), (R0, z1))])
        for i in range(n):
            p, q = A[i], A[(i + 1) % n]
            for j in range(4):
                fa = bm.faces.new((p[j], q[j], q[(j + 1) % 4], p[(j + 1) % 4]))
                for l, (U, V) in zip(fa.loops, ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))): l[uv].uv = (U / n, V)
    me = comun._hace(("aro", R0, R1, z0, z1, n, img), f, True, .5); return pon(None, me, m, x, y, 0)


def disco(r, z, m, x, y, n=96):
    def f(bm):
        uv = bm.loops.layers.uv.new("UVMap"); V = [bm.verts.new((r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), z)) for i in range(n)]; fa = bm.faces.new(V)
        for l in fa.loops: l[uv].uv = (l.vert.co.x / r / 2 + .5, l.vert.co.y / r / 2 + .5)
    return pon(None, comun._hace(("disco", r, z, n), f, False), m, x, y, 0)


HOR = lambda k=1.0: mat(0x8a8f8c if k == 1 else 0x6f7674, "hormigon"); GRIS = lambda: mat(0x5b666c, "metal", .45, .5); OSC = lambda: mat(0x2b3034, "metal", .5, .4); AMA = lambda: mat(0xe2a51a, "metal", .45, .5); ACE = lambda: mat(0x9aa0a4, "acero", .34)
def tornillo(x, y, z, r=.03, m=None, g=None): pon(g, cil(r, r, .03, 6, .004), m or ACE(), x, y, z, PI2, 0, u(0, 1)); pon(g, bola(r * .55, 12), m or ACE(), x, y, z + .016, s=(1, 1, .5))


# ================= FUERA: la central, la ciudad y la seta =================
capa("fuera")
cie = bpy.data.materials.new("cielo"); cie.use_nodes = True; t = cie.node_tree; t.nodes.remove(t.nodes["Principled BSDF"]); e = t.nodes.new("ShaderNodeEmission"); i = t.nodes.new("ShaderNodeTexImage"); i.image = P("cielo"); t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes["Material Output"].inputs[0]); e.inputs[1].default_value = .9; EMI["cielo"] = ("base", .9)
o = pon(None, plano(90, 60), cie, -14, 16, -60); o.visible_shadow = False
HAZ = lambda k: mat(sum(int(a + (b - a) * k) << q for a, b, q in ((58, 176, 16), (52, 112, 8), (56, 72, 0))), "hormigon", escala=.15)
def torre(x, z, h, k): m = HAZ(k); pon(None, torno([(h * .36, 0), (h * .30, h * .25), (h * .235, h * .62), (h * .245, h * .85), (h * .262, h)], 48), m, x, 0, z); [pon(None, toro(h * (.262 if q > .9 else .345 - q * .165), h * .008, 48, 8), mat(0xb8402c, "metal"), x, h * q, z, PI2) for q in (.94,)]; pon(None, bola(.12), brilla(0xff3018, 12), x + h * .2, h * 1.03, z + h * .2)
torre(-6.2, -17, 5.4, .25); torre(-8.7, -21, 6, .45); torre(-3.4, -24, 5.6, .55)
for x, z, r in ((-6.2, -17, .7), (-6.0, -17, .95), (-5.6, -17.2, 1.15), (-5.0, -17.4, 1.3), (-8.7, -21, .8), (-8.3, -21, 1.1)): funde(None, [(u(-.4, .4), u(-.3, .3), 0, r * u(.6, .9)) for _ in range(5)], mat(0xa8a070, "liso", 1, 0), .09, 5, x, 5.8 + r * 1.2, z)
for i in range(26): x = -13 + i * .52 + u(-.2, .2); z = -26 - u(0, 14); h = u(1.4, 4.4); pon(None, caja(u(.8, 1.6), h, 1.2, .03), HAZ(.35 + (-z - 26) / 14 * .5), x, h / 2, z, 0, u(-.3, .3), u(-.07, .07)); [pon(None, caja(.12, .16, .04, 0), brilla(0x9dff5a if u(0, 1) < .3 else 0xffb050, u(1, 3)), x + u(-.4, .4), u(.4, h - .3), z + .64) for _ in range(3) if u(0, 1) < .6]
# la seta, lejos
SET = mat(0xe89a5a, "liso", 1, 0); m2 = mat(0xc8663a, "liso", 1, 0); funde(None, [(math.cos(a) * 1.75, .25 * math.sin(a * 3), math.sin(a) * 1.2, .95) for a in [q * PI / 5 for q in range(10)]] + [(0, .65, 0, 1.7, (1, .6, 1)), (.6, .9, .3, .9), (-.8, .8, .3, .9)], SET, .1, 4, -10.8, 8.6, -44).scale = (1.5, 1.5, 1.5); funde(None, [(u(-.15, .15), y * .55, 0, .62 - .02 * y) for y in range(12)] + [(math.cos(q) * .9, 5.1, math.sin(q) * .7, .42) for q in range(6)], m2, .1, 4, -10.8, 0, -44).scale = (1.4, 1.4, 1.4)
pon(None, plano(120, 90), mat(0x5a5238, "hormigon", escala=.3), 0, 0, -46, -PI2)
for i in range(16): pon(None, piedra(u(.12, .4), i), mat(0x4a4636, "hormigon"), u(-6, -1), 0, u(-9, -2.6), u(0, 3), u(0, 3), 0)
for x, z, k in ((-3.1, -6.2, 1), (-4.6, -9, 1.3), (-2.0, -8.5, .8)):      # árboles secos
    m = mat(0x2a2420, "madera"); tubo([(x, 0, z), (x + .05, .9 * k, z), (x - .05, 1.7 * k, z), (x + .12, 2.5 * k, z)], .06 * k, m); [tubo([(x, h * k, z), (x + d * .4 * k, (h + .35) * k, z), (x + d * .7 * k, (h + .9) * k, z)], .028 * k, m) for h, d in ((1.0, 1), (1.4, -1), (1.8, .8), (1.7, -.6))]
def bidon(x, z, y=0, rz=0, c=0xe2a51a, ry=0, tapa=True):
    g = grupo(None, x, y, z, 0, ry, rz); m = mat(c, "metal", .42, .5); pon(g, cil(.27, .27, .80, 48, .02), m, 0, .40, 0); [pon(g, toro(.275, .016, 48, 10), m, 0, h, 0, PI2) for h in (.03, .28, .53, .785)]
    a = .5; q = grupo(g, 0, .405, 0); me = comun._hace(("etiq",), lambda bm: _curva(bm, .2745, .34, .24)); pon(q, me, pinta("peligro", rug=.5))
    if tapa: pon(g, cil(.25, .25, .02, 40, .004), OSC(), 0, .80, 0)
    return g
def _curva(bm, r, an, al):      # etiqueta pegada a un cilindro, mirando a la cámara
    uv = bm.loops.layers.uv.new("UVMap"); n = 14; F_ = [[bm.verts.new((r * math.sin(a), y, r * math.cos(a))) for y in (-al, al * .62)] for a in [(-1 + 2 * i / n) * an * 1.7 for i in range(n + 1)]]
    for i in range(n):
        fa = bm.faces.new((F_[i][0], F_[i + 1][0], F_[i + 1][1], F_[i][1]))
        for l, q in zip(fa.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))): l[uv].uv = q
bidon(-2.6, -4.4, .2, 1.45, 0x9a7a2a)

# ================= TÚNEL: lo que se ve al abrirse la puerta =================
capa("tunel")
TU = lambda k: mat([0x8a6a48, 0x7a5c40, 0x94704a][k % 3], "metal", .55, .5)
for i in range(5):
    z = -1.75 - i * .95; aro(1.62, 1.95, z - .10, z + .10, AMA() if i == 0 else OSC(), DX, DY); a0 = PI * .02
    for j in range(16): a = 2 * PI * j / 16; pon(None, caja(.60, .05, .93, .015), TU(i + j), DX + math.cos(a) * 1.68, DY + math.sin(a) * 1.68, z - .48, 0, 0, a + PI2)
for i in range(22): pon(None, caja(1.7, .05, .20, .012), mat(0x9a6a3c, "madera"), DX, .30 + u(-.004, .004), -1.62 - i * .215, 0, u(-.01, .01), 0)
pon(None, plano(3.4, 3.4), mat(0x7a4a30, "madera"), DX, DY, -6.35)      # el fondo: cortina a rayas y una puerta con luz
for i in range(12): pon(None, caja(.30, 3.2, .06, .012), mat((0x8a5c36, 0x7a5030, 0x976a40)[i % 3], "madera"), DX - 1.7 + i * .31, 1.5, -6.2, 0, 0, u(-.008, .008))
pon(None, caja(1.02, .74, .05, .01), brilla(0xffc070, 2.4), DX - .05, 1.62, -6.15); [pon(None, caja(1.16, .07, .16, .015), mat(0x5a3a22, "madera"), DX - .05, y, -6.1) for y in (1.24, 2.0)]; [pon(None, caja(.07, .8, .12, .015), mat(0x5a3a22, "madera"), DX + x, 1.62, -6.1) for x in (-.58, .48)]; [pon(None, cil(r, r * .9, h, 24, .01), mat(c, "liso", .35), DX + x, 1.27 + h / 2, -6.05) for x, r, h, c in ((-.38, .09, .15, 0xb8402c), (-.12, .06, .22, 0x3f7a6a), (.12, .10, .12, 0x5a646a), (.32, .055, .17, 0xe0b040))]; [pon(None, cil(.012, .012, .2, 8), OSC(), DX - .35 + i * .2, 1.92, -6.05) for i in range(4)]
g = grupo(None, DX + .02, .32, -5.2); pon(g, cil(.42, .42, .05, 36, .012), mat(0x8a5c36, "madera"), 0, .56, 0); pon(g, cil(.06, .08, .56, 16), OSC(), 0, .28, 0); [pon(g, cil(.055, .055, .10, 20, .004), mat(c, "liso", .3), x, .64, z) for x, z, c in ((-.2, .1, 0xd3322c), (.12, .16, 0xe8dcc0), (.05, -.12, 0x3f7fb8))]; [pon(g, cil(.17, .15, .07, 24, .02), mat(0xb8402c, "tela"), x, .42, z) for x, z in ((-.62, .1), (.60, .15))]
def bombilla(x, y, z, w=16): pon(None, bola(.045, 16), brilla(0xffd08a, 26), x, y, z); pon(None, cil(.022, .026, .05, 12), OSC(), x, y + .06, z); luz("punto", 0xffb060, w, (x, y - .06, z), tam=.06)
C = [(DX + math.cos(a) * 1.42, DY + math.sin(a) * 1.42 + (.06 if k % 2 else -.02), -1.9 - k * .52) for k, a in enumerate((1.2, 1.9, 1.15, 2.0, 1.2, 1.9, 1.3, 1.75))]
tubo(C, .010, mat(0x17151a)); [bombilla(x, y - .10, z) for x, y, z in C]
def balda(x, y, z, ry, n):
    g = grupo(None, x, y, z, 0, ry, 0); pon(g, caja(.95, .04, .26, .008), mat(0x7a4e2c, "madera"), 0, 0, 0); [pon(g, caja(.03, .16, .2, .006), OSC(), q, -.09, 0) for q in (-.4, .4)]; x0 = -.42
    for i in range(n):
        q = rnd.random(); w = u(.09, .14)
        if q < .55: pon(g, cil(w / 2, w / 2, .15, 24, .006), mat(rnd.choice((0xd3322c, 0xe8b21a, 0x3f7fb8, 0x4f9a4c, 0xe8dcc0)), "liso", .3), x0 + w / 2, .10, u(-.03, .03)); pon(g, cil(w / 2 + .002, w / 2 + .002, .07, 24, 0), mat(0xf4ecd8), x0 + w / 2, .10, 0)
        elif q < .8: pon(g, torno([(w * .42, 0), (w * .45, .10), (w * .2, .15), (w * .2, .19), (0, .195)], 20), mat(rnd.choice((0x3f8a5a, 0x8a4a2a, 0x7ac0c8)), "liso", .15), x0 + w / 2, .02, 0)
        else: pon(g, caja(w, u(.12, .2), .16, .01), mat(rnd.choice((0xc9a060, 0xb87a4a, 0x7a94a8)), "liso", .7), x0 + w / 2, .10, 0)
        x0 += w + .015
        if x0 > .4: break
for y in (1.05, 1.5, 1.95): balda(DX - 1.28, y, -3.0, 1.15, 8); balda(DX + 1.28, y, -3.1, -1.15, 8)
g = grupo(None, DX + .95, .32, -4.4, 0, -.35, 0); [pon(g, caja(.6, .08, 1.2, .03), mat(c, "tela"), 0, y, 0) for y, c in ((.35, 0x3f6a8a), (1.05, 0x8a4a5a))]; [pon(g, cil(.025, .025, 1.5, 12), OSC(), x, .75, z) for x in (-.3, .3) for z in (-.6, .6)]; [pon(g, caja(.4, .12, .25, .05), mat(0xf0e8d8, "tela"), 0, y + .09, .4) for y in (.35, 1.05)]
g = grupo(None, DX - .72, .32, -4.6); pon(g, cil(.24, .28, .5, 28, .03), mat(0x2f3438, "metal"), 0, .28, 0); pon(g, cil(.05, .05, 2.2, 16), mat(0x3a4044, "metal"), 0, 1.6, 0); pon(g, caja(.2, .13, .03, .01), brilla(0xff7a22, 9), 0, .26, .26); pon(g, cil(.15, .13, .16, 28, .01), mat(0xb8402c, "liso", .3), 0, .62, 0); luz("punto", 0xff7a30, 9, (DX - .72, .62, -4.15), tam=.1)      # estufa con olla
letrero(None, "bienvenido", 1.06, .36, DX, 2.42, -3.35, .02); [tubo([(DX + q, 2.6, -3.35), (DX + q, 3.0, -3.35)], .006, ACE()) for q in (-.45, .45)]
luz("panel", 0xffb870, 95, (DX, 2.75, -3.4), (DX, .3, -3.6), 1.5); luz("panel", 0xffa050, 40, (DX, 1.5, -1.3), (DX, 1.2, -5), 1.2)

# ================= HOJA: la puerta redonda =================
capa("hoja")
ZH = -1.60; pon(None, cil(DR + .04, DR + .04, .22, 128, .03), OSC(), DX, DY, ZH - .13, PI2)
aro(DR - .20, DR + .03, ZH - .06, ZH + .02, pinta("aro", rug=.5, metal=.2), DX, DY, img="aro"); disco(DR - .19, ZH - .01, pinta("puerta", rug=.45, metal=.25), DX, DY); aro(DR - .235, DR - .19, ZH - .03, ZH + .05, GRIS(), DX, DY)
for i in range(24): a = 2 * PI * (i + .5) / 24; tornillo(DX + math.cos(a) * (DR - .275), DY + math.sin(a) * (DR - .275), ZH + .015, .026)
for i in range(3):      # refuerzos entre las aspas
    a = PI2 + i * 2 * PI / 3; g = grupo(None, DX, DY, ZH, 0, 0, a); pon(g, caja(.52, .13, .06, .02), GRIS(), .60, 0, .025); [tornillo(x, y, .06, .02, None, g) for x in (.40, .80) for y in (-.035, .035)]
aro(.17, .205, ZH + .10, ZH + .15, mat(0xb8261c, "metal", .35, .3), DX, DY); [pon(grupo(None, DX, DY, ZH + .125, 0, 0, i * PI / 3 + .3), capsula(.014, .34), mat(0xb8261c, "metal", .35, .3)) for i in range(3)]; pon(None, cil(.06, .075, .16, 28, .01), ACE(), DX, DY, ZH + .07, PI2)      # volante

# ================= MURO: pared, marco, letreros, suelo y bidones =================
capa("muro")
def pared():
    """una sola losa con el hueco redondo de la puerta y el de la ventana"""
    b = pon(None, caja(9, 7.2, .5, .01), HOR(), 0, 3.3, ZM - .25); co = [pon(None, cil(DR + .13, DR + .13, 1.2, 128, 0), HOR(), DX, DY, ZM - .25, PI2), pon(None, caja(.98, 1.9, 1.2, 0), HOR(), -1.42, 1.72, ZM - .25)]
    for c in co: q = b.modifiers.new("b", "BOOLEAN"); q.object = c; q.operation = "DIFFERENCE"; q.solver = "EXACT"; c.hide_render = True; PARTES["muro"].remove(c)
pared()
# placas de refuerzo, juntas y remaches
for y in (2.92, 4.35): pon(None, caja(9, .10, .07, .015), GRIS(), 0, y, ZM + .02); [tornillo(-2.2 + i * .36, y, ZM + .06, .018) for i in range(14)]
for x in (-.86, 1.86): pon(None, caja(.12, 7, .08, .02), GRIS(), x, 3.3, ZM + .025); [tornillo(x, .3 + i * .34, ZM + .07, .02) for i in range(14)]
# marco de la puerta
aro(DR + .02, DR + .30, ZM - .18, ZM + .10, GRIS(), DX, DY); aro(DR + .07, DR + .22, ZM + .10, ZM + .125, pinta("aro", rug=.55, metal=.15), DX, DY, img="aro")
for i in range(18): a = 2 * PI * (i + .5) / 18; tornillo(DX + math.cos(a) * (DR + .26), DY + math.sin(a) * (DR + .26), ZM + .11, .022)
g = grupo(None, DX, 0, ZM + .22); pon(g, caja(1.75, .20, .42, .03), GRIS(), 0, .10, 0); lamina(g, "rayas", 1.7, .13, 0, .11, .2145); pon(g, caja(1.5, .10, .30, .02), OSC(), 0, .05, .36)      # escalón
# letrero grande y su lámpara
LX = .14; letrero(None, "bunker", 1.98, .51, LX, 3.42, ZM + .09, .012, .06); [tubo([(LX + q, 3.95, ZM), (LX + q, 4.02, ZM + .32), (LX + q, 3.86, ZM + .42)], .016, OSC()) for q in (-.58, .58)]
for q in (-.58, .58): pon(None, cil(.03, .13, .13, 32, .006), mat(0x2f5a48, "metal", .4), LX + q, 3.83, ZM + .42); pon(None, bola(.05, 20), brilla(0xffd9a0, 30), LX + q, 3.775, ZM + .42); luz("foco", 0xffcf94, 40, (LX + q, 3.77, ZM + .43), (LX + q * .8, 2.6, ZM + .06), .07, 2.3)
# ventana con reja
for x in (-1.93, -.92): pon(None, caja(.09, 2.0, .16, .02), GRIS(), x, 1.72, ZM + .02)
for y in (.76, 2.70): pon(None, caja(1.1, .09, .16, .02), GRIS(), -1.42, y, ZM + .02)
ALA = mat(0xa8b0b0, "acero", .4)
def reja(x0, x1, y0, y1, z, p=.115):      # malla en rombos
    w, h = x1 - x0, y1 - y0
    for sg in (1, -1):
        c = -h
        while c < w:
            a0 = max(0, c); a1 = min(w, c + h)
            if a1 > a0: ya, yb = a0 - c, a1 - c; ya, yb = (ya, yb) if sg > 0 else (h - ya, h - yb); tubo([(x0 + a0, y0 + ya, z + .004 * sg), (x0 + (a0 + a1) / 2, y0 + (ya + yb) / 2, z + .012 * sg), (x0 + a1, y0 + yb, z + .004 * sg)], .0058, ALA)
            c += p
reja(-1.90, -.95, .78, 2.68, ZM - .02); pon(None, caja(1.0, .035, .035, .006), GRIS(), -1.42, 1.78, ZM - .02)
letrero(None, "peligro", .30, .375, -1.19, 2.33, ZM + .03, -.07, .012)
# altavoz, alarma, contador grande, avisos
g = grupo(None, -1.16, 3.30, ZM + .16, .12, .35, 0); pon(g, torno([(.03, 0), (.045, .10), (.075, .18), (.17, .28), (.185, .285)], 40), mat(0xd8d0b8, "metal", .4), 0, 0, 0, PI2); pon(g, cil(.05, .05, .12, 24), OSC(), 0, 0, -.05, PI2); pon(g, bola(.045), OSC(), 0, 0, .1)
g = grupo(None, 1.34, 3.36, ZM + .10); pon(g, cil(.11, .13, .08, 32, .01), OSC(), 0, 0, 0); pon(g, torno([(.095, 0), (.098, .09), (.075, .17), (0, .195)], 32), brilla(0xff2a14, 22, "roja"), 0, .04, 0); pon(g, torno([(.0945, 0), (.0975, .09), (.0745, .17), (0, .1945)], 32), mat(0x8a1a10, "liso", .15, 0), 0, .038, 0); [pon(g, toro(.107, .008, 32, 8, PI), ACE(), 0, .07, 0, 0, a) for a in (0, PI2)]
def esfera(x, y, z, r, padre=None): g = grupo(padre, x, y, z); pon(g, cil(r, r, .06, 48, .01), OSC(), 0, 0, 0, PI2); lamina(g, "esfera", r * 1.72, r * 1.72, 0, 0, .034); pon(g, toro(r * .95, r * .08, 48, 12), mat(0xc79a3c, "acero", .3), 0, 0, .03); return g
esfera(1.47, 2.52, ZM + .16, .135); tubo([(1.47, 2.40, ZM + .06), (1.52, 1.6, ZM + .05), (1.56, .9, ZM + .05)], .022, mat(0xb87a3c, "acero", .35))
letrero(None, "brillas", .40, .30, 1.36, 3.02, ZM + .08, -.05, .012, False); letrero(None, "dias", .36, .29, -1.16, 2.985, ZM + .08, .03, .014, False)
# tuberías y cables
for y, r, c in ((4.12, .075, 0x7a8a88), (4.27, .05, 0xb87a3c), (4.55, .11, 0x6a7a70)): pon(None, capsula(r, 9), mat(c, "metal", .4), 0, y + .02, ZM + .16, 0, 0, PI2); [pon(None, toro(r * 1.12, r * .22, 32, 10), OSC(), x, y + .02, ZM + .16, 0, PI2) for x in (-1.5, -.3, .9, 2.1)]
tubo([(1.74, 4.5, ZM + .1), (1.70, 3.6, ZM + .1), (1.72, 2.6, ZM + .1), (1.70, .4, ZM + .1)], .055, mat(0x7a8a88, "metal", .4)); tubo([(1.34, 3.3, ZM + .06), (1.52, 3.2, ZM + .06), (1.62, 2.9, ZM + .06), (1.64, 2.0, ZM + .06)], .012, mat(0x17151a))
tubo([(-1.16, 3.25, ZM + .05), (-.98, 3.1, ZM + .06), (-.95, 3.9, ZM + .06), (-.6, 4.1, ZM + .08)], .012, mat(0x17151a))
for x0, x1, h in ((-1.2, -.3, .30), (.2, 1.4, .22)): tubo([(x0, 4.42, ZM + .3), ((x0 + x1) / 2, 4.42 - h * 1.7, ZM + .32), (x1, 4.42, ZM + .3)], .014, mat(0x1c1a20))
# plantas que se cuelan, brillantes
for i in range(9): x = 1.05 + u(0, .75); h = u(.12, .3); tubo([(x, 0, ZM + .15), (x + u(-.05, .05), h * .6, ZM + .2), (x + u(-.12, .12), h, ZM + u(.2, .32))], .009, mat(0x5a8a2c, "liso", .5)); pon(None, bola(.02, 12), brilla(0x9dff4a, 5, "verde"), x, h * .6, ZM + .24)
# suelo: losas con juntas, franja y trampilla
for i in range(-3, 4):
    for j in range(5): pon(None, caja(1.18, .12, 1.18, .018), mat(rnd.choice((0x6e6c62, 0x64635c, 0x77736a)), "hormigon"), i * 1.2 + .42, -.06 + u(-.004, .004), -.9 + j * 1.2, 0, 0, 0)
pon(None, plano(20, 12), mat(0x1c1a18), 0, -.09, 4.6, -PI2)
g = grupo(None, .47, .004, .08, -PI2); pon(g, caja(1.02, .92, .012, .005), GRIS(), 0, 0, 0); [pon(g, caja(.98, .012, .02, .004), OSC(), 0, y, .004) for y in (0,)]; [lamina(g, "rayas", 1.02, .10, 0, y, .008, rep=(1, 1)) for y in (-.41, .41)]; [pon(g, caja(.05, .16, .03, .008), ACE(), x, 0, .012) for x in (-.40, .40)]
# charco y gotas verdes, bidones
def pringue(x, z, r, n=7): funde(None, [(math.cos(k) * r * u(.2, .8), 0, math.sin(k) * r * u(.2, .6), r * u(.4, .7), (1, .10, 1)) for k in [q * 2 * PI / n for q in range(n)]], GOO, .018, 5, x, .012, z)
GOO = brilla(0x3fd810, .42, "verde"); GOO0 = mat(0x4f9a1c, "liso", .08, 0)
def doble(f):      # el pringue también tiene color cuando su luz está apagada
    global GOO; a = GOO; f(); GOO = GOO0; f(); GOO = a
def charcos(): rnd.seed(5); pringue(1.22, -.02, .30); pringue(.98, .22, .12, 5)
doble(charcos)
bidon(1.50, -.95, 0, 0, 0xc98a1a, .2); bidon(1.18, -.62, 0, 0, 0xe2a51a, -.12, False); g = PARTES["muro"]
def rebosa():
    pon(None, cil(.245, .245, .02, 40, .004), GOO, 1.18, .775, -.62); [pon(None, bola(r, 16), GOO, 1.18 + x, .785, -.62 + z, s=(1, .6, 1)) for x, z, r in ((-.08, .06, .05), (.07, -.03, .065), (.02, .12, .035), (-.12, -.08, .03))]
    for a, l in ((.1, .42), (.75, .22), (-.6, .30)): pon(None, capsula(.026, l), GOO, 1.18 + math.sin(a) * .285, .79 - l / 2, -.62 + math.cos(a) * .285); pon(None, bola(.040, 16), GOO, 1.18 + math.sin(a) * .29, .78 - l, -.62 + math.cos(a) * .29, s=(1, 1.3, 1))
doble(rebosa)
for i in range(12): pon(None, piedra(u(.02, .07), i), mat(0x5a564c, "hormigon"), u(-1.5, 1.7), .01, u(-1.1, .9), u(0, 3), u(0, 3), 0)

# ================= MESA: el puesto de control, con el sargento detrás =================
capa("mesa")
MX0, MX1, MZ, MY = -2.3, -.16, .52, 1.06; W_ = MX1 - MX0
for i in range(5): pon(None, caja(W_, .20, .07, .014), mat([0x8a5a34, 0x7c5030, 0x946238][i % 3], "madera"), (MX0 + MX1) / 2 + u(-.01, .01), .10 + i * .207, MZ + u(-.006, .006), 0, 0, u(-.006, .006)); [pon(None, bola(.013, 10), ACE(), x, .10 + i * .207 + u(-.05, .05), MZ + .038, s=(1, 1, .5)) for x in (MX1 - .06, MX0 + 1.0)]
for i in range(5): pon(None, caja(.07, .20, .80, .014), mat(0x7c5030, "madera"), MX1 - .02, .10 + i * .207, MZ - .42, 0, 0, u(-.006, .006))
pon(None, caja(.09, 1.06, .10, .015), GRIS(), MX1 - .02, .53, MZ + .02); [tornillo(MX1 - .02, y, MZ + .075, .016) for y in (.12, .5, .92)]
pon(None, caja(W_ + .14, .075, .96, .02), mat(0x9a6a3e, "madera"), (MX0 + MX1) / 2 + .02, MY + .03, MZ - .40); pon(None, caja(W_ + .15, .045, .03, .008), ACE(), (MX0 + MX1) / 2 + .02, MY + .03, MZ + .085)
g = letrero(None, "placa", .72, .30, -.68, .80, MZ + .06, .03, .02)      # aquí la página escribe quién manda
YM = MY + .07
g = grupo(None, -.36, YM, .36, 0, -.30, 0); pon(g, caja(.30, .20, .17, .025), AMA(), 0, .10, 0); q = esfera(-.045, .115, .085, .072, g); pon(g, cil(.018, .018, .03, 16), mat(0xb8261c), .10, .15, .09, PI2); pon(g, cil(.018, .018, .03, 16), OSC(), .10, .09, .09, PI2); tubo([(-.09, .20, 0), (-.09, .28, 0), (.09, .28, 0), (.09, .20, 0)], .013, OSC(), g); g = grupo(g, 0, 0, 0); tubo([(.15, .06, 0), (.25, .02, .06), (.22, .012, .16), (.34, .012, .12)], .009, mat(0x17151a), g)      # contador Geiger
g = grupo(None, -1.27, YM, .24, 0, .3, 0); pon(g, cil(.07, .09, .025, 28, .006), OSC(), 0, .012, 0); tubo([(0, .02, 0), (-.02, .22, 0), (.04, .36, .02), (.13, .37, .06)], .011, ACE(), g); pon(g, torno([(.10, 0), (.085, .05), (.035, .09), (.02, .12)], 36), mat(0x2f7a4c, "liso", .3), .15, .285, .07, 0, 0, -.25); pon(g, bola(.036, 16), brilla(0xffe0a0, 26), .145, .30, .07); luz("foco", 0xffc880, 14, (-1.10, YM + .30, .32), (-1.0, YM - .1, .36), .03, 2.2)      # flexo
for x, z, r in ((-.86, .36, .12), (-.82, .39, -.10), (-1.0, .30, .4)): pon(None, caja(.21, .004, .28, .001), mat(0xf1ead6, "liso", .8), x, YM + .004 + abs(r) * .01, z, 0, r, 0)
g = grupo(None, -.66, YM, .22); pon(g, cil(.043, .036, .09, 24, .005), mat(0xe8e0d0, "liso", .2), 0, .05, 0); pon(g, toro(.026, .007, 20, 8), mat(0xe8e0d0, "liso", .2), .05, .05, 0); pon(g, cil(.038, .038, .004, 24, 0), mat(0x3a2114, "liso", .1), 0, .088, 0)
pon(None, caja(.16, .025, .11, .008), OSC(), -.60, YM + .012, .40, 0, .15, 0); pon(None, caja(.135, .012, .085, .004), mat(0x7a1a14, "tela"), -.60, YM + .024, .40, 0, .15, 0)      # tampón
g = grupo(None, -.98, YM, .10); pon(g, cil(.055, .042, .08, 24, .006), mat(0xb8603a, "liso", .7), 0, .04, 0); pon(g, capsula(.026, .10), brilla(0x7dff3a, 1.3, "verde"), 0, .14, 0); pon(g, capsula(.0262, .10), mat(0x5aa02c, "liso", .5), 0, .14, 0); [pon(g, capsula(.014, .04), mat(0x5aa02c, "liso", .5), sx * .042, .15, 0) for sx in (-1, 1)]      # cactus que brilla
# sacos y trastos en primer plano, abajo a la izquierda
def saco(x, y, z, r=0, k=1, c=0xa08a5c):
    g = grupo(None, x, y, z, 0, r, u(-.07, .07), k); m = mat(c, "tela", escala=.5); pon(g, _hace_saco(), m); [pon(g, torno([(.02, 0), (.035, .02), (.075, .055), (.06, .075), (0, .07)], 20), m, sx * .255, .01, 0, 0, 0, -sx * PI2) for sx in (-1, 1)]; [pon(g, toro(.034, .009, 20, 8), mat(0x5a4630, "tela"), sx * .268, .01, 0, 0, PI2, 0) for sx in (-1, 1)]
    tubo([(-.24, .035, .075), (-.1, .04, .142), (.1, .035, .142), (.24, .035, .075)], .005, mat(0x6a5434, "tela"), g)
def _hace_saco():
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=28, radius=1)
        for v in bm.verts:
            x, y, z = v.co; q = lambda n, e: math.copysign(abs(n) ** e, n); v.co = (.27 * q(x, .72), .115 * q(z, .75) * (1 + .06 * math.sin(x * 9 + y * 3)), .165 * q(y, .75) * (1 + .05 * math.sin(x * 13)))
    return comun._hace(("saco",), f)
for x, y, z, r in ((-1.42, .11, .92, .1), (-.86, .11, .95, -.12), (-1.14, .31, .92, .05), (-1.68, .31, .90, 0), (-1.42, .51, .90, .1)): saco(x, y, z, r)

# ================= LUCES =================
G = {"base": [], "verde": [], "roja": [], "calida": []}; TUN = [o for o in bpy.data.objects if o.type == "LIGHT" and o.location.y > 1.55]      # (en Blender, y = -z) las del túnel
G["base"] += [o for o in bpy.data.objects if o.type == "LIGHT" and o not in TUN]
def L(gr, *a, **k): G[gr].append(luz(*a, **k))
L("base", "panel", 0xffdcb4, 330, (3.2, 5.0, 5.6), (0, 1.2, -.4), 1.8); L("base", "panel", 0x9ab8ff, 90, (-4.5, 3.4, 4), (0, 1.2, -1), 3); L("base", "foco", 0xffc88a, 170, (DX - .2, 5.2, 1.2), (DX, .4, -.4), .25, 1.0); L("base", "panel", 0xffb46a, 60, (-3.4, 3.5, -5.5), (-1.4, 1.4, -1.6), 1.4)
L("verde", "punto", 0x74ff2c, 30, (1.18, 1.02, -.52), tam=.16); L("verde", "punto", 0x74ff2c, 7, (1.2, .16, .12), tam=.18); L("verde", "foco", 0x8aff50, 60, (-2.2, 2.2, -3.2), (-1.2, 1.7, -1.2), .3, 1.4)
L("roja", "punto", 0xff2814, 55, (1.34, 3.46, ZM + .42), tam=.12); L("roja", "foco", 0xff2814, 150, (1.2, 4.2, 1.6), (0, .8, -.8), .3, 1.5); L("roja", "panel", 0xff3018, 40, (-3, 3, 3), (0, 1, -1), 2)
L("calida", "panel", 0xffb060, 210, (DX, 1.6, -2.2), (DX, .7, 1.4), 1.5); L("calida", "punto", 0xffa850, 12, (DX, 1.7, -1.3), tam=.5)
AMB = dict(base=(0x7c8498, .34), verde=(0, 0), roja=(0x3a0804, .10), calida=(0, 0))

fv = 2 * math.atan(math.tan(math.radians(16)) * 2040 / 1920); cam = camara((0, 2.35, 8.58), (0, 1.79, 0), fov=fv); bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as wv
def px(x, y, z): v = wv(s, cam, Vector((x, -z, y))); return [round(v.x * 1200 - 60, 1), round((1 - v.y) * 2040 - 60, 1)]
s.render.resolution_x, s.render.resolution_y = 1200, 2040
for q in QUE:
    if q == "medidas": print({"puerta": px(DX, DY, ZH), "radio": px(DX + DR, DY, ZH), "placa": px(-.68, .60, MZ + .08), "esfera": px(1.52, 2.32, ZM + .13), "geiger": px(-.36, YM + .115, .45), "marca": px(.47, 0, .1), "bidon": px(1.18, .8, -.6), "mesa": px(MX1, MY, MZ)}); continue
    t0 = time.time(); c, l = q.split(":")
    if l == "prof":      # a qué distancia está cada punto de la mesa: rojo = parte gruesa, verde = parte fina (6,5 a 10,5 m)
        m = bpy.data.materials.new("prof"); m.use_nodes = True; tr = m.node_tree; tr.nodes.clear(); N = tr.nodes.new; ca = N("ShaderNodeCameraData"); K = tr.links.new
        def mt(op, x, y=None):
            n = N("ShaderNodeMath"); n.operation = op; K(x, n.inputs[0])
            if y is not None: n.inputs[1].default_value = y
            return n.outputs[0]
        d = mt("MULTIPLY", mt("SUBTRACT", ca.outputs["View Z Depth"], 6.5), 255 / 4); co = N("ShaderNodeCombineColor"); K(mt("DIVIDE", mt("FLOOR", d), 255), co.inputs[0]); K(mt("FRACT", d), co.inputs[1]); e = N("ShaderNodeEmission"); K(co.outputs[0], e.inputs[0]); o_ = N("ShaderNodeOutputMaterial"); K(e.outputs[0], o_.inputs[0])
        for p, O in PARTES.items():
            for o in O: o.hide_render = p != c; o.visible_camera = True
        vl = bpy.context.view_layer; vl.material_override = m; s.view_settings.view_transform = "Raw"; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = "BOX"; s.cycles.filter_width = .01; s.render.dither_intensity = 0; s.cycles.max_bounces = 0
        saca(f"{SAL}/{c}_prof.png", int(1200 * ESC), int(2040 * ESC), 1); print("HECHO", q, flush=True); break
    ab = c == "tunel" or l == "calida"      # con la puerta abierta
    for p, O in PARTES.items():
        for o in O:
            n = o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else ""; ajeno = n in EMI and EMI[n][0] != l and EMI[n][0] != "base" or l == "verde" and n == GOO0.name
            o.visible_camera = p == c; o.hide_render = ajeno or p == "hoja" and ab or p == "tunel" and not ab or p == "fuera" and c in ("tunel", "hoja", "mesa")
    for g_, O in G.items():
        for o in O: o.hide_render = g_ != l or c == "tunel" and g_ == "base"
    for o in TUN: o.hide_render = not (c == "tunel" or l == "calida")
    for n, (g_, k) in EMI.items():
        e = next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == "EMISSION"); e.inputs[1].default_value = k if g_ == l else 0
    ambiente(*AMB[l] if c != "fuera" else (0xc89a78, .8)); W, H = int(1200 * ESC), int(2040 * ESC); saca(f"{SAL}/{c}_{l}.png", W, H, MU); print("HECHO", q, round(time.time() - t0), "s", flush=True)
