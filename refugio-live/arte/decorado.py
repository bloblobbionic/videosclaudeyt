"""python decorado.py <salida> <pinturas> <titulo.ttf> <capa[:luz]…>   (ESCALA=.35 para pruebas)
Capas: lejos, medio, frente, cerca, puerta. Luces: base, fuego, verde, rojo, dentro. Con «medidas» escribe medidas.json
AMB=dorado (amanecer y atardecer), dia, nieve (noche nevada) o nievedia: otras luces, y nieve sobre todo lo que mira arriba. Solo se usan medio, frente, puerta, cerca y lejos"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
from bpy_extras.object_utils import world_to_camera_view as wv
SAL, PIN, FT = sys.argv[1:4]; QUE = sys.argv[4:]; ESC = float(os.environ.get("ESCALA", 1)); MU = int(os.environ.get("MU", 96)); os.makedirs(SAL, exist_ok=True)
W, H = 1080, 1920; MX, MY, MW, MH = 160, 100, 1400, 2180      # el cuadro de 1080x1920 más un margen por cada lado
BID = (-2.75, .2); PUERTA = dict(x0=-.85, x1=.75, y1=2.75); PI2 = PI / 2
AMB = os.environ.get("AMB", ""); CLARO = AMB in ("dia", "nievedia")
s = empieza(); P = lambda n: imagen(f"{PIN}/{n}.png"); capa = lambda n: PARTE.__setitem__(0, n); EMI = {}
u = lambda a, b: a + (b - a) * rnd.random()


def brilla(c, k, luz_="base", img=None):
    m = mat(c, "brilla", fuerza=k, img=img, escala=hash(luz_) % 97 + 1.0); EMI.setdefault(luz_, {})[m.name] = k; return m


def foto_plana(padre, img, a, b, x, y, z, rx=0, ry=0, rz=0, rug=.8):
    m = bpy.data.materials.new("cartel"); m.use_nodes = True; t = m.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = P(img); t.links.new(i.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"]); t.nodes["Principled BSDF"].inputs["Roughness"].default_value = rug
    me = plano(a, b).copy(); me.materials.clear(); return pon(padre, me, m, x, y, z, rx, ry, rz)


def neon(txt, tam, x, y, z, m, grosor=.018, padre=None, rz=0, relleno=False, ex=0):
    c = bpy.data.curves.new("n", "FONT"); c.body = txt; c.font = bpy.data.fonts.load(FT, check_existing=True); c.size = tam; c.align_x = "CENTER"; c.align_y = "CENTER"; c.fill_mode = "BOTH" if relleno else "NONE"; c.bevel_depth = grosor; c.bevel_resolution = 3; c.extrude = ex
    o = bpy.data.objects.new("n", c); bpy.context.scene.collection.objects.link(o); o.parent = padre or RAIZ_(); o.location = (x, y, z); o.rotation_euler = (0, 0, rz); c.materials.append(m); PARTES.setdefault(PARTE[0], []).append(o); return o


def RAIZ_(): import comun; return comun.RAIZ
def tubo(pts, r, m, padre=None):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; q = c.splines.new("NURBS"); q.points.add(len(pts) - 1); q.use_endpoint_u = True; q.order_u = 3
    for p, v in zip(q.points, pts): p.co = (*v, 1)
    c.materials.append(mat(m) if isinstance(m, int) else m); o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.parent = padre or RAIZ_(); PARTES.setdefault(PARTE[0], []).append(o); return o


def bruma(z, color, alfa, y0, alto, ancho=80, x=0):      # velo de niebla: más denso abajo
    if CLARO: color = [int(v + (w - v) * .78) for v, w in zip(((color >> 16) & 255, (color >> 8) & 255, color & 255), (168, 192, 220))]; color = color[0] << 16 | color[1] << 8 | color[2]
    elif AMB == "dorado": color = [int(v + (w - v) * .7) for v, w in zip(((color >> 16) & 255, (color >> 8) & 255, color & 255), (244, 150, 120))]; color = color[0] << 16 | color[1] << 8 | color[2]
    m = bpy.data.materials.new("bruma"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); mx = t.nodes.new("ShaderNodeMixShader"); e = t.nodes.new("ShaderNodeEmission"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); e.inputs[0].default_value = lin(color); tc = t.nodes.new("ShaderNodeTexCoord"); se = t.nodes.new("ShaderNodeSeparateXYZ"); mr = t.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    n = t.nodes.new("ShaderNodeTexNoise"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.12, .5, 1); mp.inputs["Location"].default_value = (z, z * .7, 0); n.inputs["Detail"].default_value = 5; mu = t.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; ad = t.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = .3
    L = t.links.new; L(tc.outputs["Object"], se.inputs[0]); L(se.outputs[1], mr.inputs[0]); mr.inputs["From Min"].default_value = -alto / 2; mr.inputs["From Max"].default_value = alto / 2; mr.inputs["To Min"].default_value = alfa; mr.inputs["To Max"].default_value = 0; L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], n.inputs["Vector"]); L(n.outputs[0], ad.inputs[0]); L(ad.outputs[0], mu.inputs[0]); L(mr.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    q = pon(None, plano(ancho, alto), m, x, y0 + alto / 2, z); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; q["bruma"] = 1; return q


# ================= LEJOS: ciudad en ruinas =================
capa("lejos")
pon(None, plano(200, 160), mat(0x2a2830, "asfalto"), 0, 0, -78, -PI2)
def edificio(x, z, w, h, hz):
    c = [int(a + (b - a) * hz) for a, b in zip((20, 20, 34), (118, 62, 46))]; c = [int(v + (w - v) * .62) for v, w in zip(c, (150, 164, 186))] if CLARO else [int(v + (w - v) * .4) for v, w in zip(c, (170, 104, 112))] if AMB == "dorado" else c; m = mat(c[0] << 16 | c[1] << 8 | c[2], "hormigon", escala=.12); o = pon(None, caja(w, h, 2.5, .03), m, x, h / 2, z, 0, u(-.2, .2), u(-.03, .03))
    for i in range(rnd.randint(2, 4)): pon(None, caja(w * u(.2, .5), h * u(.08, .3), 2.2, .03), m, x + u(-.35, .35) * w, h + h * u(.0, .08), z, 0, 0, u(-.35, .35))
    nx, ny = max(2, int(w / .42)), max(2, int(h / .55))
    for i in range(nx):
        for j in range(ny):
            r = rnd.random()
            if r < .16: pon(None, caja(.2, .28, .05, 0), brilla(0xffa044 if r > .05 else 0xff6a24, u(1.2, 3.2)), x - w / 2 + (i + .5) * w / nx, .5 + j * h / ny, z + 1.29)
            elif r < .6: pon(None, caja(.2, .28, .05, 0), mat(0x07070d), x - w / 2 + (i + .5) * w / nx, .5 + j * h / ny, z + 1.27)
for i in range(34): z = -30 - rnd.random() * 34; edificio(-31 + i * 1.75 + u(-.5, .5), z, u(1.8, 3.6), u(2.4, 7.2) + (3 if rnd.random() < .16 else 0), (-z - 30) / 34 * .8)
# depósito de agua inclinado y una grúa: siluetas reconocibles
wt = grupo(None, -8.2, 0, -31, 0, 0, .09); m = mat(0x17161f, "metal"); [pon(wt, cil(.09, .11, 6), m, x, 3, z) for x in (-.9, .9) for z in (-.9, .9)]; pon(wt, cil(1.35, 1.35, 2, 32), m, 0, 6.9, 0); pon(wt, cil(.05, 1.45, .8, 32), m, 0, 8.3, 0); neon("24", 1.1, 0, 6.9, 1.4, brilla(0xff5a6a, 1.6), .02, wt, 0, True)
gr = grupo(None, 6.2, 0, -44, 0, 0, -.05); pon(gr, caja(.5, 15, .5, .02), m, 0, 7.5, 0); pon(gr, caja(13, .4, .4, .02), m, -3, 14.4, 0, 0, 0, .03); pon(gr, bola(.16), brilla(0xff2a1a, 14), 0, 15.3, 0)
for x, z, k in ((-14, -34, 260), (-5.5, -40, 420), (9, -36, 300), (-20, -46, 500)): luz("punto", 0xff7a30, k * 9, (x, 1.8, z), tam=1.2, grupo_="lejos"); pon(None, bola(.55), brilla(0xff8a30, 5), x, .35, z, s=(1.6, 1.1, .6))
for z, c, a, al in ((-30, 0x3a2430, .30, 7), (-40, 0x6a3a30, .40, 9), (-52, 0x9a5236, .55, 12), (-66, 0xc06a3c, .7, 15)): bruma(z, c, a, -.4, al, 170)

# ================= MEDIO: suelo, muro, calle y letreros =================
capa("medio")
pon(None, plano(90, 62), mat(0x77747a if CLARO else 0x4c454c if AMB == "dorado" else 0x2f2f38, "asfalto"), 0, 0, 7, -PI2)
for i in range(11): pon(None, plano(.9, .13), mat(0xb9a468, "hormigon", escala=2), -6.4 + i * 1.6, .006, 5.3, -PI2, 0, u(-.02, .02))
pon(None, caja(46, .14, .34, .03), mat(0x6e6b74, "hormigon"), 14, .05, 4.6 - 1.0) if False else None
for i in range(90): r = .03 + rnd.random() ** 2 * .15; x, z = u(-5.5, 6), u(-8, 9); (pon(None, piedra(r, i % 9), mat([0x57525c, 0x6a5f62, 0x45414c][i % 3], "hormigon"), x, r * .4, z, u(0, 3), u(0, 3), 0) if not (-1.6 < x < 1.1 and 1.2 < z < 4) or r < .06 else None)
for i in range(16): pon(None, plano(u(.12, .26), u(.16, .30)), mat([0xb0a890, 0x8a8478, 0xa09070][i % 3], "tela"), u(-4.6, 4), .012, u(-3, 6), -PI2, 0, u(0, 6))
for i in range(16): pon(None, cil(.055, .055, .13, 20), mat([0x9a9ca4, 0xa8482c, 0x3f7a6a][i % 3], "acero", .4), u(-3.4, 1.4), .055, u(-2, 4.6) if i % 2 else u(.4, 1.4), PI2, u(0, 3), 0)

M = lambda e=1.0: mat([0x77747c, 0x6c6870, 0x827c7e, 0x65646e][rnd.randrange(4)], "hormigon", escala=e)
def panel(x, w, h=4.05, z=-.1): pon(None, caja(w - .03, h, .46, .05), M(), x + w / 2, h / 2, z + u(-.03, .03), u(-.008, .008), 0, u(-.006, .006)); [pon(None, cil(.035, .035, .05, 16), mat(0x2c2622, "metal"), x + w / 2 + a * w * .36, b, z + .235, PI2) for a in (-1, 1) for b in (.5, h - .5)]
x = 1.02
for w in (1.35, 1.5, 1.42, 1.5, 1.5, 1.5, 1.5, 1.5): panel(x, w); x += w
pon(None, caja(.52, 4.05, .62, .05), M(), -1.24, 2.02, -.1); pon(None, caja(2.1, 1.06, .5, .04), M(), -.05, 3.52, -.1); pon(None, caja(15, .16, .74, .04), mat(0x5a5862, "hormigon"), 6.0, 4.13, -.1)
for i in range(11): h = 3.9 + u(-.05, .08); pon(None, caja(.42, h, 1.98, .05), M() if i % 4 != 2 else mat(0x4a5f63, "chapa"), -1.25, h / 2, -1.35 - i * 2.0, 0, u(-.012, .012), u(-.01, .01))
# grietas, impactos y hierros
for i in range(26): x, y = u(1.2, 7), u(.5, 3.8); pon(None, piedra(u(.03, .07), i % 9), mat(0x2b2930, "hormigon"), x, y, .125, s=(1, 1, .25))
for i in range(5): a = u(1.3, 6); tubo([(a, 4.2, -.1), (a + .03, 4.45, -.05), (a + u(-.14, .14), 4.62, .08)], .014, mat(0x5a3420, "metal"))
# alambre de concertina
co = mat(0xa8acb8, "acero", .3)
def espino(p0, p1, r, vueltas):
    n = vueltas * 12; L = []; dx, dy, dz = (p1[k] - p0[k] for k in range(3)); la = math.hypot(dx, dz) or 1
    for i in range(n + 1): t = i / n; a = t * vueltas * 2 * PI; q = r * (1 + .08 * math.sin(i * 1.7)); L.append((p0[0] + dx * t + q * math.cos(a) * (-dz / la), p0[1] + dy * t + q * math.sin(a), p0[2] + dz * t + q * math.cos(a) * (dx / la)))
    tubo(L, .011, co)
espino((-1.5, 4.42, -.1), (9, 4.42, -.1), .24, 40); espino((-1.25, 4.2, -.6), (-1.25, 4.2, -21), .24, 62); [pon(None, cil(.02, .02, .55, 8), mat(0x3a3a44, "metal"), -1.3 + i * 1.5, 4.4, -.1, .3) for i in range(8)]
# tubería, cables, cuadro eléctrico, carteles pegados
tubo([(2.75, 0, .2), (2.75, 1.4, .2), (2.75, 3.3, .2), (2.9, 3.45, .2), (4.5, 3.45, .2), (9, 3.45, .2)], .055, mat(0x7a4a30, "metal")); tubo([(-1.4, 3.9, .2), (-.6, 3.62, .32), (.3, 3.74, .32), (1.0, 3.95, .2), (2.2, 3.6, .22), (3.4, 3.95, .2)], .014, mat(0x111116, "goma")); tubo([(1.05, 3.9, .25), (1.15, 3.2, .22), (1.06, 2.4, .2), (1.1, 1.2, .2)], .016, mat(0x111116, "goma"))
pon(None, caja(.34, .48, .16, .02), mat(0x5a6a60, "metal"), 2.36, 1.75, .2); pon(None, caja(.10, .06, .02, .004), mat(0xe8c020), 2.36, 1.86, .285)
foto_plana(None, "cocinero", .50, .66, 3.18, 1.75, .152, 0, 0, .05); foto_plana(None, "menu", .46, .6, 3.75, 1.45, .154, 0, 0, -.04); foto_plana(None, "gemir", .52, .52, 3.4, 2.65, .153, 0, 0, .03); foto_plana(None, "wifi", .62, .33, 2.5, 2.65, .155, 0, 0, -.03)
foto_plana(None, "gemir", .56, .56, -1.02, 2.05, -3.4, 0, -PI2, .04); foto_plana(None, "cocinero", .52, .7, -1.49, 1.65, -.05, 0, -PI2) if False else None

# letrero principal: caja de luces de motel con neón
lt = grupo(None, -.05, 3.50, .36, .03, 0, .0); pon(lt, caja(2.42, .78, .16, .06), mat(0x15303a, "metal", .4, .5), 0, 0, 0); pon(lt, caja(2.52, .06, .2, .02), mat(0xb8402c, "metal"), 0, .40, .02); pon(lt, caja(2.52, .06, .2, .02), mat(0xb8402c, "metal"), 0, -.40, .02); [pon(lt, caja(.06, .84, .2, .02), mat(0xb8402c, "metal"), a, 0, .02) for a in (-1.24, 1.24)]
neon("REFUGIO", .43, -.33, -.005, .115, brilla(0xffb43c, 7.5), .0125, lt); neon("24", .60, .87, -.005, .115, brilla(0xff3d5e, 9), .015, lt)
for i in range(22): a = i / 21; [pon(lt, bola(.026, 12), brilla(0xffdca0, 5 if (i + (b > 0)) % 2 else 1.4), -1.19 + 2.38 * a, b, .125) for b in (-.40, .40)]
luz("panel", 0xffa850, 34, (-.4, 3.45, 1.0), (-.4, 2.6, 0), .9); luz("punto", 0xff4a60, 16, (.85, 3.3, .85), tam=.25)
[tubo([(a, 4.1, .0), (a, 3.95, .3)], .02, mat(0x222228, "metal")) for a in (-.95, .85)]
# banderola lateral: «HAY SITIO» en verde o «NO» en rojo, con flecha
ba = grupo(None, -2.02, 2.92, .1); pon(ba, caja(.96, 1.12, .14, .07), mat(0x201c30, "metal", .4, .5), 0, 0, 0); pon(ba, toro(.5, .02, 4, 6), mat(0xd8d8e0, "acero"), 0, 0, .08) if False else None; [pon(None, caja(.6, .05, .05, .01), mat(0x2a2a32, "metal"), -1.55, y, .05) for y in (2.55, 3.3)]
[pon(ba, caja(*q, .012), mat(0xe0d4b8, "metal", .4), x, y, .075) for q, x, y in (((.9, .025, .03), 0, .53), ((.9, .025, .03), 0, -.53), ((.025, 1.06, .03), -.45, 0), ((.025, 1.06, .03), .45, 0))]
for lz, c in (("verde", 0x2cff9a), ("rojo", 0xff2a2a)):
    m = brilla(c, 11, lz)
    if lz == "verde": neon("HAY", .33, 0, .33, .10, m, .004, ba, 0, True); neon("SITIO", .33, 0, .02, .10, m, .004, ba, 0, True)
    else: neon("NO", .62, 0, .17, .115, m, .016, ba)
    fl = [(-.34, -.31, .10), (.30, -.31, .10)]; tubo(fl, .013, m, ba); tubo([(.14, -.19, .10), (.31, -.31, .10), (.31, -.31, .10), (.14, -.43, .10)], .013, m, ba)
luz("panel", 0x3cffa0, 70, (-2.02, 2.8, 1.1), (-1.9, .8, 1.4), .8, grupo_="verde"); luz("punto", 0x3cffa0, 46, (-2.0, 2.85, .6), tam=.3, grupo_="verde")
gu = mat(0x35454a, "liso", .2)      # tubos apagados: se ven grises cuando la luz no está
# interior del refugio
capa("dentro"); ma = lambda c: mat(c, "madera")
pon(None, caja(1.9, 3, .06), ma(0x9a5c30), -.05, 1.45, -3.6); [pon(None, caja(.06, 3, 3.5), ma(0x8a4e2a), a, 1.45, -1.9) for a in (-1.0, .9)]; pon(None, caja(1.9, .06, 3.5), ma(0x6e4224), -.05, .0, -1.9); pon(None, caja(1.9, .06, 3.5), ma(0x5a3a22), -.05, 2.92, -1.9)
for y in (.75, 1.3, 1.85):
    pon(None, caja(1.0, .05, .34), ma(0xb8763c), .30, y, -3.35)
    for i in range(6): c = [0xc8402c, 0xe0a030, 0x4a8a58, 0xd8d0c0, 0x3a6aa0][rnd.randrange(5)]; h = u(.16, .28); pon(None, cil(.065, .065, h, 20), mat(c, "acero", .35, metal=None), -.12 + i * .165, y + .03 + h / 2, -3.33 + u(-.04, .04))
pon(None, caja(.62, .42, 1.3, .08), mat(0x7a3a48, "tela"), -.66, .42, -2.6); pon(None, caja(.6, .14, .34, .06), mat(0xe8dcc4, "tela"), -.66, .68, -3.05); foto_plana(None, "menu", .42, .55, -.55, 1.85, -3.56)
pon(None, cil(.16, .12, .26), mat(0xa85a34, "tela"), .62, .14, -2.3); funde(None, [(.62 + math.sin(i * 2.4) * .16, .42 + i * .035, -2.3 + math.cos(i * 2.4) * .14, .085) for i in range(10)], mat(0x3f8a44, "tela"), .025, 1)
for i in range(9): pon(None, bola(.035, 12), brilla(0xffd890, 14, "dentro"), -.95 + i * .23, 2.62 - math.sin(i / 8 * PI) * .16, -1.2)
pon(None, bola(.10), brilla(0xffe2a8, 16, "dentro"), -.05, 2.3, -2.0); tubo([(-.05, 2.9, -2), (-.05, 2.4, -2)], .012, 0x111116)
luz("punto", 0xffb868, 190, (-.05, 2.15, -2.0), tam=.2, grupo_="dentro"); luz("foco", 0xffb45e, 1500, (-.05, 2.2, -2.7), (-.1, .0, 2.2), .25, 1.5, "dentro"); luz("punto", 0xffb868, 9, (-.05, 2.0, -2.2), tam=.3)

capa("medio")
# farolas del muro lateral: charcos de luz sobre la cola
for i, z in enumerate((-2.2, -6.6, -11, -15.5)): pon(None, caja(.34, .05, .05, .01), mat(0x22222a, "metal"), -1.62, 3.35, z); pon(None, cil(.05, .17, .15), mat(0x30444a, "metal"), -1.8, 3.28, z); pon(None, bola(.075, 16), brilla(0xffd08a, 22 if i != 2 else 3), -1.8, 3.2, z); luz("foco", 0xffb668, 760 if i != 2 else 90, (-1.8, 3.15, z), (-2.1, 0, z + .5), .08, 2.2)
# coche abandonado
def coche(x, z, ry, c, esc=1.0):
    g = grupo(None, x, 0, z, 0, ry, .02, esc); m = mat(c, "metal", .38, .7); n = mat(0x0d0d14, "liso", .08, 0)
    pon(g, caja(3.7, .46, 1.56, .14), m, 0, .62, 0); pon(g, caja(1.15, .16, 1.46, .07), m, 1.2, .86, 0, 0, 0, -.06); pon(g, caja(.8, .16, 1.46, .07), m, -1.42, .88, 0); pon(g, caja(1.75, .5, 1.3, .16), m, -.25, 1.14, 0); pon(g, caja(1.6, .30, 1.34, .08), n, -.25, 1.14, 0); pon(g, caja(1.82, .30, 1.1, .08), n, -.25, 1.13, 0); [pon(g, caja(.07, .4, 1.36, .02), m, a, 1.14, 0) for a in (-.35, .42, -1.0)]
    for a in (-1.12, 1.15):
        for b in (-1, 1): pon(g, cil(.35, .35, .24, 28), mat(0x15151a, "goma"), a, .33 - (.07 if (a > 0 and b > 0) else 0), b * .70, PI2); pon(g, cil(.19, .19, .26, 20), mat(0x6a6a72, "acero", .5), a, .33 - (.07 if (a > 0 and b > 0) else 0), b * .71, PI2)
    for b in (-1, 1): pon(g, bola(.13), mat(0xd8d0b0, "liso", .1), 1.83, .68, b * .52, s=(.4, 1, 1)); pon(g, caja(.05, .13, .26, .02), mat(0x8a1a18, "liso", .2), -1.86, .70, b * .55)
    pon(g, caja(.12, .13, 1.62, .04), mat(0x55555e, "acero"), 1.88, .42, 0, 0, 0, .0); return g
coche(-4.35, -4.6, .75, 0x8a4028, 1.05); coche(-6.8, -12.5, -.5, 0x3c5a68, 1.0); coche(-3.6, -17.5, 1.9, 0x6a6458, 1.0)
# barreras de hormigón, poste caído, semáforo y árbol seco
def jersey(x, z, ry, L=1.9): g = grupo(None, x, 0, z, 0, ry, 0); m = M(1.3); pon(g, caja(L, .32, .56, .04), m, 0, .16, 0); pon(g, caja(L, .60, .26, .05), m, 0, .58, 0); foto_plana(g, "raya_h", L * .92, .12, 0, .70, .137) if rnd.random() < .7 else None; return g
jersey(-5.2, -8.4, .22); jersey(-7.3, -8.0, .02); jersey(-3.55, -13.6, -.12); jersey(-5.6, -14.2, .06); jersey(-7.8, -14.8, .1); jersey(-4.7, -1.5, .9, 1.6)
tubo([(-5.6, 0, -6.5), (-5.55, 3.5, -6.5), (-5.2, 6.4, -6.4)], .075, mat(0x3a2c24, "madera")); pon(None, caja(1.5, .1, .1, .02), mat(0x3a2c24, "madera"), -5.25, 5.9, -6.4, 0, 0, .12); [tubo([(-5.8 + a, 5.95 + a * .1, -6.4), (-3.4, 4.9 - a * .2, -5), (-1.3, 4.3, -3.5)], .012, mat(0x0e0e12, "goma")) for a in (0, .5, 1.05)]
sm = grupo(None, -3.35, 0, -6.6, 0, .25, -.10); pon(sm, cil(.045, .06, 3.1), mat(0x24262c, "metal"), 0, 1.55, 0); pon(sm, caja(.28, .78, .24, .05), mat(0x1c1e24, "metal"), 0, 3.3, .02); [pon(sm, cil(.085, .085, .06, 24), brilla(0xffa01a, 9) if i == 1 else mat(0x3a1a18 if i == 0 else 0x183a24, "liso", .2), 0, 3.54 - i * .24, .15, PI2) for i in range(3)]; luz("punto", 0xffa01a, 18, (-3.4, 3.3, -6.2), tam=.1)
for q in ((-6.4, -5.2, 1.0), (-8.2, -10.5, 1.25)):
    ar = mat(0x1f1a1a, "madera"); g = grupo(None, q[0], 0, q[1], 0, 0, 0, q[2])
    def rama(p, d, l, r, n):
        f = [p[k] + d[k] * l for k in range(3)]; md = [(p[k] + f[k]) / 2 + u(-.06, .06) * l for k in range(3)]; tubo([p, md, f], r, ar, g)
        if n:
            for _ in range(3): e = Vector((d[0] + u(-.75, .75), d[1] + u(-.25, .45), d[2] + u(-.5, .5))).normalized(); rama(f, e, l * u(.55, .75), r * .6, n - 1)
    rama((0, 0, 0), (.05, 1, 0), 1.7, .09, 3)
# bidón con fuego
g = grupo(None, BID[0], 0, BID[1]); pon(g, cil(.32, .31, .86, 40, .02), mat(0x5a3626, "metal", .5, .6), 0, .43, 0); [pon(g, toro(.325, .02, 40, 8), mat(0x3a241c, "metal"), 0, y, 0, PI2) for y in (.03, .30, .57, .85)]; pon(g, cil(.27, .27, .02), brilla(0xff7a20, 5, "fuego"), 0, .80, 0)
for i in range(7): a = i * 2 * PI / 7 + .3; pon(g, caja(.045, .13, .03, .008), brilla(0xff8a2a, 7, "fuego"), math.sin(a) * .312, .20, math.cos(a) * .312, 0, a, 0)
luz("punto", 0xff7c2e, 210, (BID[0], 1.35, BID[1] + .1), tam=.22, grupo_="fuego"); luz("punto", 0xff7c2e, 34, (BID[0], 1.35, BID[1] + .1), tam=.22)
for i in range(6): pon(None, capsula(.04, .5), mat(0x4a3020, "madera"), BID[0] + .55 + u(-.1, .15), .05 + (i % 3) * .07, BID[1] + .3 + u(-.12, .12), PI2, u(-.3, .3), 0)
for z, c, a, al in ((-5.5, 0x1c2a40, .15, 2.2), (-10, 0x263450, .24, 3.2), (-15, 0x3a3650, .34, 4.4), (-20, 0x563c48, .5, 6)): bruma(z, c, a, -.1, al, 26, -14.2)

# ================= FRENTE: marco de la puerta y garita (tapan a los personajes) =================
capa("frente"); AC = mat(0x3c4048, "metal", .45, .5)
for x in (-.99, .89): pon(None, caja(.2, 2.95, .42, .025), AC, x, 1.47, .2); foto_plana(None, "raya_v", .2, 2.9, x, 1.47, .416)
pon(None, caja(2.12, .26, .46, .03), AC, -.05, 2.88, .2); foto_plana(None, "raya_h", 2.08, .2, -.05, 2.88, .434); [pon(None, cil(.026, .026, .03, 12), mat(0x8a8a94, "acero"), x, y, .425, PI2) for x in (-.99, .89) for y in (.2, 1.0, 1.8, 2.6)]
pon(None, cil(.10, .12, .06), mat(0x24242a, "goma"), .90, 3.04, .3); pon(None, torno([(.085, 0), (.09, .1), (.075, .17), (0, .2)]), brilla(0xff2418, 16, "rojo"), .90, 3.07, .3); pon(None, torno([(.088, 0), (.093, .1), (.078, .175), (0, .205)]), mat(0x5a0c0a, "liso", .15), .90, 3.07, .3)
luz("punto", 0xff2a1a, 260, (.90, 3.2, .75), tam=.12, grupo_="rojo"); luz("panel", 0xff2a1a, 300, (-3.4, 3.8, 3.4), (-.4, .4, .6), 1.4, grupo_="rojo"); luz("panel", 0xff2a1a, 120, (4.5, 3.2, 4.8), (1.5, 1, 1), 1.4, grupo_="rojo")
# farola de la puerta: ilumina la marca
tubo([(-1.05, 3.05, .3), (-1.05, 3.32, .75), (-1.0, 3.30, 1.12)], .028, mat(0x22242a, "metal")); 
G = (1.62, 1.5); ga = grupo(None, G[0], 0, G[1]); CH = mat(0x2f7a72, "chapa", .5, .5); MD = mat(0xa8743c, "madera"); 
pon(ga, caja(1.5, 1.1, .12, .02), CH, 0, .56, .55); [pon(ga, capsula(.026, .98, 12), CH, -.70 + i * .1, .56, .61) for i in range(15)]; [pon(ga, caja(.07, 1.12, .2, .015), mat(0x24544f, "metal"), a, .56, .55) for a in (-.75, .75)]; pon(ga, caja(1.6, .08, .22, .015), mat(0x24544f, "metal"), 0, .05, .56)
pon(ga, caja(1.72, .09, .5, .025), MD, 0, 1.165, .55); pon(ga, caja(1.74, .05, .05, .012), mat(0x7a5028, "madera"), 0, 1.115, .80); [pon(ga, caja(.1, 2.0, .1, .015), mat(0x24544f, "metal"), a, 2.05, .55) for a in (-.74, .78)]; [pon(ga, caja(.05, .5, .05, .01), mat(0x24544f, "metal"), a, 2.75, .55, 0, 0, b) for a, b in ((-.58, .75), (.62, -.75))]
foto_plana(ga, "portero", 1.04, .31, .1, .62, .672, 0, 0, -.03); pon(ga, caja(1.08, .35, .03, .012), mat(0x8a5a2c, "madera"), .1, .62, .652, 0, 0, -.03); [pon(ga, cil(.018, .018, .02, 10), mat(0x9a9aa4, "acero"), .1 + a, .62 - a * .03 + b, .675, PI2) for a in (-.48, .48) for b in (-.12, .12)]
te = mat(0x8a3226, "chapa", .5, .6); [pon(ga, caja(.125, .05, 1.62, .012), te, -.90 + i * .135, 3.20 + (.018 if i % 2 else 0), .16, .13) for i in range(15)]; pon(ga, caja(2.04, .09, .05, .015), mat(0x5c2018, "metal"), .05, 3.05, .95)
[pon(ga, funde.__call__ and caja(.27, .20, .02, .008), mat([0xe0d0a8, 0xb0402c][i % 2], "tela"), -.84 + i * .255, 2.945, .965, .05) for i in range(8)]
for i in range(9): k = i / 8; pon(ga, bola(.036, 14), brilla([0xffd27a, 0xff8f5a, 0x9ff0d0][i % 3], 9), -.80 + k * 1.70, 2.80 - math.sin(k * PI) * .10, .99)
tubo([(-.82, 2.86, .99)] + [(-.80 + k / 8 * 1.70, 2.835 - math.sin(k / 8 * PI) * .10, .99) for k in range(1, 8)] + [(.92, 2.86, .99)], .008, mat(0x111114, "goma"), ga)
# trastos del mostrador: radio, taza, sello, timbre, cactus y papeles
ra = grupo(ga, .58, 1.21, .60, 0, -.25, 0); pon(ra, caja(.34, .20, .13, .025), mat(0x6a2a24, "liso", .4, .4), 0, .10, 0); pon(ra, cil(.066, .066, .02, 24), mat(0x1a1a1e, "metal"), -.085, .10, .066, PI2); pon(ra, caja(.12, .05, .01, .004), brilla(0xffc060, 4), .075, .135, .066); [pon(ra, cil(.016, .016, .03, 12), mat(0xd8c8a0, "liso"), a, .055, .072, PI2) for a in (.04, .11)]; tubo([(.14, .2, 0), (.20, .40, -.02), (.27, .56, -.04)], .006, mat(0xd8d8e0, "acero"), ra)
ta = grupo(ga, -.60, 1.21, .66); pon(ta, torno([(0, 0), (.055, 0), (.06, .06), (.06, .125), (.05, .125), (.048, .03), (0, .03)], 28, False), mat(0xe8e0cc, "liso", .25, .3)); pon(ta, toro(.034, .009, 16, 8), mat(0xe8e0cc, "liso", .25, .3), -.068, .065, 0); pon(ta, cil(.048, .048, .01), mat(0x2a1408, "liso", .1), 0, .11, 0)
se = grupo(ga, -.36, 1.21, .69, 0, .3, 0); pon(se, caja(.17, .035, .12, .012), mat(0x2a2a30, "liso"), 0, .018, 0); pon(se, caja(.12, .05, .07, .015), mat(0x7a2a20, "madera"), .02, .06, 0); pon(se, torno([(0, .08), (.02, .08), (.016, .13), (.034, .17), (0, .2)]), mat(0x9a4a28, "madera"), .02, 0, 0)
ca = grupo(ga, .20, 1.21, .72); pon(ca, cil(.062, .05, .09), mat(0xb0562c, "tela"), 0, .045, 0); pon(ca, capsula(.042, .09, 16), mat(0x3f8a4a, "tela"), 0, .16, 0); pon(ca, capsula(.02, .04, 12), mat(0x3f8a4a, "tela"), .055, .17, 0, 0, 0, -.7); pon(ca, bola(.02), mat(0xf06a9a, "liso"), 0, .25, 0)
[pon(ga, plano(.22, .30), mat(0xe8e0c8, "tela"), -.08 + i * .03, 1.213 + i * .003, .64 + i * .015, -PI2, 0, .3 - i * .25) for i in range(3)]; pon(ga, torno([(0, 0), (.055, 0), (.05, .03), (.02, .05), (0, .055)]), mat(0xf0c850, "acero", .15), -.03, 1.22, .74)
luz("foco", 0xffc27a, 150, (1.62, 2.98, 2.15), (1.60, 1.5, 1.4), .12, 2.2); luz("punto", 0xffb868, 15, (1.62, 2.7, 1.8), tam=.15)
# trasera de la garita: va con el fondo
capa("medio"); gb = grupo(None, G[0], 0, G[1]); [pon(gb, caja(.195, 3.05, .08, .012), mat([0x9a5a34, 0x8a4e2c, 0xa8663c][i % 3], "madera"), -.60 + i * .19, 1.52, -.52) for i in range(8)]; pon(gb, caja(.08, 3.05, 1.05, .02), mat(0x2f5c56, "chapa"), .78, 1.52, .02); pon(gb, caja(.62, .045, .2, .01), MD, .36, 2.30, -.38); [pon(gb, cil(.05, .05, h, 16), mat(c, "acero", .4), .14 + i * .13, 2.325 + h / 2, -.38) for i, (h, c) in enumerate(((.15, 0xc8402c), (.12, 0xd8a030), (.17, 0x4a7a90), (.13, 0xd8d0c0)))]
foto_plana(gb, "wifi", .52, .28, -.42, 2.35, -.44, 0, 0, .04); [pon(gb, plano(.17, .22), mat(0xe0d6bc, "tela"), -.5 + i * .2, 1.95 + (i % 2) * .05, -.44, 0, 0, u(-.1, .1)) for i in range(3)]

# ================= CERCA: primer plano oscuro que enmarca =================
capa("cerca")
def saco(x, y, z, r=0):
    a = grupo(None, x, y, z, u(-.05, .05), r + u(-.08, .08), u(-.05, .05)); o = pon(a, caja(.60, .24, .36, .11), mat([0x8a7350, 0x7a6444, 0x94805a][rnd.randrange(3)], "tela", None, .5)); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1
    [pon(a, caja(.05, .09, .12, .02), mat(0x6a5638, "tela"), l * .315, 0, 0) for l in (-1, 1)]
for r in range(3):
    for k in range(3 - r): saco(1.12 + k * .57 + r * .28, .13 + r * .225, 3.45, .05)
def bidon(x, z, c): g = grupo(None, x, 0, z, 0, u(0, 3), 0); pon(g, cil(.30, .30, .86, 40, .02), mat(c, "metal", .5, .6), 0, .43, 0); [pon(g, toro(.305, .018, 40, 8), mat(c, "metal", .5, .6), 0, y, 0, PI2) for y in (.03, .29, .57, .84)]
bidon(2.05, 5.4, 0x2f6a72); ca = grupo(None, 1.35, 0, 5.9, 0, .35, 0); pon(ca, caja(.74, .5, .6, .02), mat(0x8a6236, "madera"), 0, .25, 0); [pon(ca, caja(.78, .07, .03, .01), mat(0x5e4224, "madera"), 0, y, .31) for y in (.06, .44)]; [pon(ca, caja(.07, .5, .03, .01), mat(0x5e4224, "madera"), a, .25, .312) for a in (-.35, .35)]
g = grupo(None, -1.75, 0, 5.0, 0, .30, 0); m = mat(0x6e6b72, "hormigon"); pon(g, caja(1.9, .32, .56, .04), m, 0, .16, 0); pon(g, caja(1.9, .60, .26, .05), m, 0, .58, 0); foto_plana(g, "oyen", 1.25, .40, .20, .60, .133)
for x, z in ((-.62, 5.9),): g = grupo(None, x, 0, z, 0, .2, .05); pon(g, torno([(.17, .03), (.12, .25), (.06, .52), (.035, .6), (0, .6)], 28), mat(0xd8541c, "goma"), 0, 0, 0); pon(g, torno([(.128, .24), (.092, .39)], 28), mat(0xe8e2d4, "goma")); pon(g, caja(.44, .04, .44, .02), mat(0xd8541c, "goma"), 0, .02, 0)

# ================= PUERTA: persiana metálica (sube al abrir) =================
capa("puerta"); w = PUERTA["x1"] - PUERTA["x0"] + .1; cx = (PUERTA["x0"] + PUERTA["x1"]) / 2
for i in range(17): pon(None, capsula(.082, w, 20), mat(0x5d6672, "chapa", .42, .6, escala=1.0), cx, .20 + i * .165, 0, 0, 0, PI2, s=(1, 1, .62))
pon(None, caja(w, .17, .15, .02), mat(0x34383f, "metal"), cx, .085, .03); foto_plana(None, "raya_h", w, .13, cx, .085, .108); foto_plana(None, "muerdas", .84, .47, -.05, 1.80, .085, 0, 0, .045); pon(None, caja(.88, .51, .015, .006), mat(0x3a3430, "metal"), -.05, 1.80, .072, 0, 0, .045)
pon(None, caja(.52, .17, .04, .015), mat(0x24262c, "metal"), -.05, 1.16, .06); pon(None, caja(.42, .085, .02, .005), brilla(0xffb050, 2.6), -.05, 1.16, .078); [pon(None, caja(.10, .22, .05, .015), mat(0x8a8a94, "acero"), a, .60, .07) for a in (-.62, .52)]

# ================= luces generales =================
s.view_settings.exposure = {"dia": .75, "nievedia": .25, "dorado": .4}.get(AMB, 0)
FM = .34
if CLARO: FM = .85; ambiente(0xa8c8f0 if AMB == "dia" else 0xc4d0e4, FM)
elif AMB == "dorado": FM = .55; ambiente(0xb088a8, FM)
elif AMB == "nieve": FM = .55; ambiente(0x4a68a0, FM)
else: ambiente(0x35507c, FM)
if AMB == "dia": luz("sol", 0xfff0d4, 9, (-5, 9, 7), (0, 0, 0), .03); luz("sol", 0xfff0d4, 7, (-5, 9, 7), (0, 0, 0), .03, grupo_="lejos")
elif AMB == "nievedia": luz("sol", 0xeaf0ff, 1.7, (-4, 9, 7), (0, 0, 0), .5); luz("sol", 0xeaf0ff, 5, (-4, 9, 7), (0, 0, 0), .5, grupo_="lejos")
elif AMB == "dorado": luz("sol", 0xff9a5c, 5.2, (-9, 3.4, 6), (0, 0, 0), .03); luz("sol", 0xff9a6c, 3.5, (-9, 3.4, 6), (0, 0, 0), .03, grupo_="lejos"); luz("panel", 0xff9ac0, 700, (-7, 6, 8), (-1, 0, 0), 6)
if AMB and AMB != "nieve":      # sin luna ni farolas de noche
    luz_ = luz
    def luz(tipo, color, w, *a, **k): return luz_(tipo, color, w * (.12 if CLARO else .4), *a, **k)
luz("sol", 0x7fb0ff, 1.5, (-7, 10, -6), (0, 0, 0), .06)                                           # luna, por detrás
luz("panel", 0x4a78d0, 1100, (-7, 7, 9), (-1, 0, 0), 6)                                            # relleno frío
luz("foco", 0xffbe78, 3000, (-1.0, 3.2, 1.35), (.0, 0, 2.5), .12, 2.0)                        # farola de la puerta
capa("frente"); fa = grupo(None, -1.0, 3.26, 1.16, .35, 0, 0); pon(fa, torno([(0, .16), (.05, .16), (.07, .10), (.17, .0), (.18, -.015), (.16, -.01), (.06, .08), (0, .1)], 36, False), mat(0x2c4a4a, "metal")); pon(fa, bola(.07, 20), brilla(0xffe0a8, 40), 0, .02, 0)
luz("foco", 0xffc890, 3000, (3.4, 7.2, 7.5), (.7, 1.5, .6), .5, 1.15)                              # clave cálida desde la cámara: que se vea la garita y el muro

# ---------- cámara: la misma de siempre, para que todo siga en su sitio ----------
fv = 2 * math.atan(math.tan(math.radians(39) / 2) * MH / H); cam = camara((0, 4.3, 15), (0, 1.55, 0), fov=fv); cam.data.shift_y = -(MH / 2 - MY - H / 2) / MH * 1.0; bpy.context.view_layer.update()
s.render.resolution_x, s.render.resolution_y = MW, MH; bpy.context.view_layer.update()
def px(x, y, z): v = wv(s, cam, Vector((x, -z, y))); return [round(v.x * MW - MX), round((1 - v.y) * MH - MY)]
if "medidas" in QUE:
    esc = lambda x, z: px(x, 0, z)[1] - px(x, 1, z)[1]
    def Q(x, z): a = px(x, 0, z); f = [wv(s, cam, Vector((x, -z, h))).y * MH for h in (0, 1)]; return dict(x=a[0], y=a[1], e=round(f[1] - f[0], 1))
    a, b = px(PUERTA["x0"], PUERTA["y1"], 0), px(PUERTA["x1"], 0, 0)
    J = dict(cola=[Q(-1.62 - i * .27, 2.3 - i * 1.6) for i in range(9)], marca=Q(-.2, 2.5), umbral=Q(-.05, .2), dentro=Q(-.05, -1.8), portero=Q(1.62, 1.5), porteroBase=px(1.62, .82, 1.5), fuego=Q(*BID), fuegoTop=px(BID[0], .86, BID[1]), puerta=[*a, *b], zombis=[Q(-4.4, -10), Q(-3.4, -14), Q(-5.6, -16), Q(-7, -19)], farola=px(-1.0, 3.22, 1.2), sirena=px(.90, 3.15, .3), lampara=px(1.62, 2.95, 2.1))
    json.dump(J, open(f"{SAL}/medidas.json", "w"), indent=1); print(json.dumps(J))
if AMB.startswith("nieve"):      # nieve en todo lo que mira hacia arriba, con el borde irregular
    for m in list(bpy.data.materials):
        t = m.node_tree if m.use_nodes else None; b = t and t.nodes.get("Principled BSDF")
        if not b: continue
        ge = t.nodes.new("ShaderNodeNewGeometry"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); no = t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.3; no.inputs["Detail"].default_value = 6; ad = t.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; mr = t.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; L = t.links.new
        L(ge.outputs["Normal"], sp.inputs[0]); L(ge.outputs["Position"], no.inputs["Vector"]); L(no.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .9; L(sp.outputs[2], ad.inputs[2]); L(ad.outputs[0], mr.inputs["Value"]); mr.inputs["From Min"].default_value = 1.18; mr.inputs["From Max"].default_value = 1.42
        for n, v in (("Base Color", ((.46, .54, .74, 1) if AMB == "nieve" else (.74, .79, .90, 1))), ("Roughness", .75)):
            I = b.inputs[n]; mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA" if n == "Base Color" else "FLOAT"; k = (6, 7, 2) if n == "Base Color" else (2, 3, 0); L(mr.outputs["Result"], mx.inputs[0])
            if I.links: L(I.links[0].from_socket, mx.inputs[k[0]])
            else: mx.inputs[k[0]].default_value = I.default_value
            mx.inputs[k[1]].default_value = v; L(mx.outputs[k[2]], I)
for q in QUE:
    if q == "medidas": continue
    t0 = time.time(); c, lz = (q.split(":") + ["base"])[:2]
    for n, L in PARTES.items():
        ve = n == c or (n == "dentro" and c == "medio")
        for o in L:
            o.visible_camera = ve; o.hide_render = (n == "puerta" and lz == "dentro") or (n == "lejos") != (c == "lejos") or (bool(o.get("bruma")) and lz != "base") or (n == "cerca") != (c == "cerca") and n == "cerca"
    for g in ("verde", "rojo"):      # los tubos de la otra luz se quitan: apagados taparían a los encendidos
        for o in s.objects:
            if o.type == "CURVE" or o.type == "FONT": ms = {m.name for m in o.data.materials if m}; o.hide_render = o.hide_render or bool(ms & set(EMI[g])) and g != lz
    for o in s.objects:
        if o.type == "LIGHT": g = o["grupo"]; o.hide_render = (g == "lejos") != (c == "lejos") if lz == "base" and g in ("base", "lejos") else g != lz
    s.world.node_tree.nodes["Background"].inputs[1].default_value = FM if lz == "base" else 0
    for g, D in EMI.items():
        for n, k in D.items(): bpy.data.materials[n].node_tree.nodes["Emission"].inputs[1].default_value = k if g == lz else 0
    f = f"{SAL}/{c}{'' if lz == 'base' else '_' + lz}.png"
    if os.environ.get("PARCHE"):      # PARCHE=x0,y0,x1,y1: repite solo ese trozo; queda aparte, en parche-*.png
        x0, y0, x1, y1 = map(int, os.environ["PARCHE"].split(",")); saca(f"{SAL}/parche-{c}-{x0}-{y0}-{x1}-{y1}.png", MW, MH, MU, (x0 / MW, x1 / MW, 1 - y1 / MH, 1 - y0 / MH))
    else: saca(f, int(MW * ESC), int(MH * ESC), MU)
    print("HECHO", q, round(time.time() - t0, 1), "s", flush=True)
