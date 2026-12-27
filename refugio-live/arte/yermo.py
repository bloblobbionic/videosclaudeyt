"""python yermo.py <salida> <pinturas> <plantilla.ttf> <capa>…   (ESCALA, MU)
El exterior del búnker, para los sucesos gordos (la bomba y el rescate). Capas: cielo, tierra, azul (el cielo despejado). Misma cámara que el búnker, así que los muñecos encajan igual"""
import os, sys
_q = sys.argv[4:]; _aqui = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _aqui)
_t = open(_aqui + "/bunker.py", encoding="utf-8").read(); exec(compile(_t.split("# ================= FUERA")[0], "bunker.py", "exec")); exec(compile("def saco(" + _t.split("def saco(")[1].split("\nfor ")[0], "bunker.py", "exec"))      # las mismas herramientas
QUE = _q; rnd.seed(11); EMI.clear()
TIE = lambda k=0: mat((0x9a7a4c, 0x8a6c44, 0xa8875a, 0x7c6040)[k % 4], "hormigon")

capa("cielo")
for x, y, z, r, c in ((-7, 15.5, -52, 2.6, 0xd88a50), (8, 18.5, -55, 3.2, 0xb8683c), (1.5, 21, -58, 2.8, 0xa05a3a), (-11, 21.5, -58, 3.4, 0x9a5638), (11, 12.6, -56, 2.0, 0xe8a45c)):      # nubes de plastilina
    funde(None, [(u(-1.7, 1.7) * r, u(-.12, .22) * r, u(-.3, .3) * r, r * u(.34, .72), (1.25, .72, 1)) for _ in range(10)], mat(c, "liso", 1, 0), .16, 5, x, y, z)

capa("tierra")
def loma(x, z, a, h, c, b=None):      # colina redondeada
    pon(None, bola(1, 48), mat(c, "hormigon", escala=.4), x, -h * .12, z, s=(a, h * 1.12, b or a * .5))
for x, z, a, h, c in ((-13, -40, 9, 4.2, 0x8a5c40), (2, -44, 11, 3.6, 0x7e5440), (14, -40, 9, 5.0, 0x865a40), (-8, -27, 6, 2.6, 0x946840), (10, -25, 7, 2.2, 0x9a7044)): loma(x, z, a, h, c)
pon(None, plano(160, 120), mat(0x94744a, "hormigon", escala=.5), 0, -.03, -40, -PI2)
def grietas():      # suelo cuarteado: placas de barro irregulares con hueco entre medias
    def f(bm):
        import mathutils
        n, m, p = 15, 17, .92; C = {(i, j): ((i - n / 2 + (j % 2) * .5) * p + u(-.2, .2), (j - 3.2) * -p * .92 + u(-.2, .2)) for i in range(n) for j in range(m)}
        for (i, j), (cx, cz) in C.items():
            V = [q for (a, b), q in C.items() if (a, b) != (i, j) and abs(a - i) < 3 and abs(b - j) < 3]; P = [Vector((cx - 2, cz - 2)), Vector((cx + 2, cz - 2)), Vector((cx + 2, cz + 2)), Vector((cx - 2, cz + 2))]
            for qx, qz in V:      # celda de Voronói recortada por mitades
                d = Vector((qx - cx, qz - cz)); L = d.length; d /= L; lim = d.dot(Vector((cx, cz))) + L / 2 - .022; N = []
                for k in range(len(P)):
                    A, B = P[k], P[(k + 1) % len(P)]; a, b = d.dot(A) - lim, d.dot(B) - lim
                    if a <= 0: N.append(A)
                    if (a < 0) != (b < 0) and a != b: N.append(A + (B - A) * (a / (a - b)))
                P = N
                if len(P) < 3: break
            if len(P) < 3: continue
            y = u(-.012, .012); top = [bm.verts.new((v.x, y, v.y)) for v in P]; bot = [bm.verts.new((v.x, -.12, v.y)) for v in P]; bm.faces.new(top); e = []
            for k in range(len(P)): bm.faces.new((top[k], bot[k], bot[(k + 1) % len(P)], top[(k + 1) % len(P)]))
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(abs(v.co.y) < .02 for v in e.verts)], offset=.016, segments=2, profile=.6, affect="EDGES", clamp_overlap=True)
    return comun._hace(("grietas",), f, True, .7)
pon(None, grietas(), mat(0xa8865a, "hormigon"), 0, 0, 0); pon(None, plano(30, 30), mat(0x4a3420), 0, -.10, -6, -PI2)
# la central al fondo: torres con humo, nave y chimenea a rayas
def torre(x, z, h, c): m = mat(c, "hormigon", escala=.2); pon(None, torno([(h * .36, 0), (h * .30, h * .25), (h * .235, h * .62), (h * .245, h * .85), (h * .262, h)], 64), m, x, 0, z); [pon(None, toro(h * q, h * .012, 48, 8), mat(0xb8402c, "metal"), x, h * y, z, PI2) for q, y in ((.255, .93),)]; pon(None, cil(h * .25, h * .25, .02, 40, 0), mat(0x2a2420), x, h * .985, z)
torre(3.0, -23, 6.6, 0xc8a884); torre(6.4, -28, 7.2, 0xb8967a)
for x, y, z, r in ((3.0, 7.3, -23, .9), (3.5, 8.5, -23.3, 1.15), (4.2, 9.9, -23.6, 1.4), (6.4, 7.9, -28, 1.0), (7.0, 9.3, -28, 1.3)): funde(None, [(u(-.5, .5) * r, u(-.4, .4) * r, 0, r * u(.55, .85)) for _ in range(6)], mat(0xe0cfa4, "liso", 1, 0), .09, 5, x, y, z)
g = grupo(None, -.4, 0, -25); [pon(g, caja(a, h, 2, .06), mat(c, "hormigon", escala=.3), x, h / 2, 0) for x, a, h, c in ((0, 2.6, 1.7, 0x9a8a78), (-1.7, 1.2, 1.1, 0x8a7a6a))]; [pon(g, caja(.34, .3, .1, .02), brilla(0xffc060, 2.2), -1 + i * .5, 1.1, 1.0) for i in range(5)]
for i in range(7): pon(None, cil(.22 - .008 * i, .22 - .008 * (i - 1), .72, 28, .01), mat((0xd84a30, 0xf0e4d0)[i % 2], "metal", .6), 1.0, .36 + i * .72, -25)
# la entrada del búnker: montículo de hormigón con su puerta redonda y el letrero
BX, BZ = -1.45, -8.2; pon(None, bola(1, 64), mat(0x7c7a6a, "hormigon"), BX, -.15, BZ - 1.5, s=(2.5, 2.55, 1.75)); pon(None, bola(1, 48), TIE(3), BX - 1.5, -.3, BZ - 1.3, s=(2.4, 1.7, 1.7))
pon(None, cil(1.16, 1.16, .9, 72, .05), HOR(2), BX, 1.0, BZ + .15, PI2)
g = PARTES["tierra"]; aro(.86, 1.08, 0, .06, pinta("aro", rug=.5, metal=.2), BX, 1.0, img="aro"); g[-1].location.z = BZ + .60
disco(.86, 0, pinta("puerta", rug=.45, metal=.25), BX, 1.0); g[-1].location.z = BZ + .62; pon(None, caja(1.7, .16, .5, .04), GRIS(), BX, .06, BZ + .8)
letrero(None, "bunker", 1.75, .45, BX, 2.42, BZ + .55, .02, .07); [pon(None, caja(.07, .5, .07, .01), GRIS(), BX + q, 2.15, BZ + .5) for q in (-.6, .6)]
for q in (-1.32, 1.36): pon(None, cil(.03, .04, 1.3, 16), OSC(), BX + q, .65, BZ + 1.1); pon(None, bola(.10, 20), brilla(0xffb040, 12), BX + q, 1.38, BZ + 1.1)
for i in range(4): saco(BX + 1.75 + i * .52, .12, BZ + 1.2, .1); (i < 3) and saco(BX + 2.0 + i * .52, .33, BZ + 1.2, -.05)
# trastos: bidones, árboles secos, señal, piedras y charcos verdes
def bidon(x, z, y=0, rz=0, c=0xe2a51a, ry=0):
    g = grupo(None, x, y, z, 0, ry, rz); m = mat(c, "metal", .42, .5); pon(g, cil(.27, .27, .80, 48, .02), m, 0, .40, 0); [pon(g, toro(.275, .016, 48, 10), m, 0, h, 0, PI2) for h in (.03, .28, .53, .785)]; pon(g, aspa_(), OSC(), 0, .42, .272); pon(g, cil(.25, .25, .02, 40, .004), OSC(), 0, .80, 0)
def aspa_():
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.03, radius2=.03, depth=.012)
        for k in range(3):
            a0 = PI2 + k * 2 * PI / 3 - PI / 6; F = [bm.verts.new((math.cos(a) * r, math.sin(a) * r, .004)) for r, L in ((.05, range(7)), (.15, range(6, -1, -1))) for a in [a0 + i * PI / 18 for i in L]]; bm.faces.new(F)
    return comun._hace(("aspa",), f, False)
bidon(1.72, -2.9, 0, 0, 0xe2a51a, -.2); bidon(2.25, -3.3, 0, 0, 0xc98a1a, .3); bidon(-2.35, -4.2, .27, PI2 - .05, 0xd89a1a, .5)
GOO = mat(0x58c81a, "liso", .07, 0); GOO.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = lin(0x4fe010); GOO.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .22; funde(None, [(math.cos(k) * .5 * u(.3, .9), 0, math.sin(k) * .4 * u(.3, .9), u(.16, .30), (1, .12, 1)) for k in range(9)], GOO, .02, 5, 1.45, .01, -2.45); funde(None, [(math.cos(k) * .4 * u(.3, .9), 0, math.sin(k) * .3 * u(.3, .9), u(.12, .24), (1, .12, 1)) for k in range(8)], GOO, .02, 5, -1.75, .01, -3.6)
def arbol(x, z, k, d0=1):
    m = mat(0x3a2c26, "madera"); tubo([(x, -.05, z), (x + .05 * d0, .9 * k, z), (x - .06 * d0, 1.7 * k, z), (x + .14 * d0, 2.6 * k, z)], .09 * k, m); [tubo([(x, h * k, z), (x + d * d0 * .4 * k, (h + .35) * k, z), (x + d * d0 * .8 * k, (h + 1.0) * k, z)], .042 * k, m) for h, d in ((.9, 1), (1.3, -1), (1.7, .8), (1.6, -.6), (2.0, 1.1))]
arbol(2.9, -6.6, 1.25, -1); arbol(-3.3, -5.2, 1.1); arbol(4.6, -13, 1.6); arbol(1.0, -15, 1.2, -1)
g = grupo(None, 1.75, 0, -5.4, 0, -.25, .06); pon(g, cil(.03, .035, 1.5, 16), mat(0x7a5030, "madera"), 0, .75, -.03); letrero(g, "peligro", .60, .75, 0, 1.45, 0, 0, .03)
for i in range(46): x = u(-5, 5); z = u(-16, 1.2); abs(x) < 1.5 and z > -7 or pon(None, piedra(u(.05, .22), i), mat((0x7a6650, 0x8a745a, 0x66543f)[i % 3], "hormigon"), x, .02, z, u(0, 3), u(0, 3), 0)
for i in range(26): x = u(-1.8, 1.8); z = u(-6, 1.6); pon(None, piedra(u(.012, .035), i), mat(0x6a563f, "hormigon"), x, .01, z, u(0, 3), u(0, 3), 0)

luz("sol", 0xffc890, 4.7, (5, 7.5, 5), (0, 0, -4), .06); luz("sol", 0xff9a5a, .9, (6, 3, -20), (0, 1, -4), .2); luz("panel", 0x8ab0ff, 420, (-7, 5, 6), (0, 1, -5), 5)
def cielo():      # degradado: verde azulado arriba, naranja tóxico en el horizonte
    w = s.world.node_tree; N = w.nodes.new; B = w.nodes["Background"]; tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); ra = N("ShaderNodeValToRGB"); w.links.new(tc.outputs["Generated"], sx.inputs[0]); w.links.new(sx.outputs[2], ra.inputs[0]); w.links.new(ra.outputs[0], B.inputs[0]); B.inputs[1].default_value = .85
    E = ra.color_ramp.elements; E[1].position = .6; E[1].color = lin(0x1c2c36); E[0].color = lin(0xffd27a)
    for p, c in ((.04, 0xffb45c), (.11, 0xe88a50), (.20, 0xa06a5c), (.31, 0x56606a), (.42, 0x31434e)): e = E.new(p); e.color = lin(c)
cielo(); fv = 2 * math.atan(math.tan(math.radians(16)) * 2040 / 1920); camara((0, 2.35, 8.58), (0, 1.79, 0), fov=fv)
for q in QUE:
    t0 = time.time(); s.render.film_transparent = q == "tierra"; es = "tierra" if q == "tierra" else "cielo"
    if q == "azul":      # el cielo de la victoria
        for e, c in zip(next(n for n in s.world.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements, (0xfff0c0, 0xd8ecd8, 0xa8dcec, 0x78c4ec, 0x50a8e4, 0x3c90d8, 0x2c74c0)): e.color = lin(c)
        for o in PARTES["cielo"]: o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat(0xfaf4ea, "liso", 1, 0)
    for p, O in PARTES.items():
        for o in O: o.hide_render = p != es
    saca(f"{SAL}/yermo_{dict(cielo='cielo_base', azul='cielo_azul').get(q, q)}.png", int(1200 * ESC), int(2040 * ESC), MU); print("HECHO", q, round(time.time() - t0), "s", flush=True)
