"""python salas.py <salida> <pinturas> <titulo.ttf> <texto.ttf> <sala…>   (ESCALA=.35 MU=24 para pruebas)
Las habitaciones del refugio, con la misma cámara que la entrada. Cada una da <sala>.png (fondo) y <sala>_d.png (lo que queda por delante de la gente)
comedor cocina dormitorio salon taller huerto letrinas"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piezas import *; import comun
from piezas import tubo as tubo_
from PIL import Image, ImageDraw, ImageFont
SAL, PIN, FT, FN = sys.argv[1:5]; QUE = sys.argv[5:]; ESC = float(os.environ.get("ESCALA", 1)); MU = int(os.environ.get("MU", 72)); os.makedirs(SAL, exist_ok=True); H, MX, MY, MW, MH = 1920, 160, 100, 1400, 2180; PI2 = PI / 2
capa = lambda n: PARTE.__setitem__(0, n); u = lambda a, b: a + (b - a) * rnd.random()


def papel(nombre, w, h, fondo, L, marco=None):
    im = Image.new("RGB", (w, h), fondo); d = ImageDraw.Draw(im)
    if marco: d.rounded_rectangle((12, 12, w - 12, h - 12), 16, outline=marco, width=8)
    for t, y, f, tam, c in L:
        q = ImageFont.truetype(FT if f == "t" else FN, tam)
        while d.textlength(t, q) > w - 46: tam -= 2; q = ImageFont.truetype(FT if f == "t" else FN, tam)
        d.text((w / 2, y * h), t, c, q, "mm")
    im.save(f"{SAL}/_{nombre}.png"); return f"{SAL}/_{nombre}.png"


def cuelga(ruta, a, b, x, y, z, rz=0, ry=0, padre=None):      # cartel pegado a la pared
    m = bpy.data.materials.new("papel"); m.use_nodes = True; t = m.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = imagen(ruta); t.links.new(i.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"]); t.nodes["Principled BSDF"].inputs["Roughness"].default_value = .85
    me = plano(a, b).copy(); me.materials.clear(); return pon(padre, me, m, x, y, z, 0, ry, rz)


def neon(txt, tam, x, y, z, c, k=8, r=.016, rz=0):
    q = bpy.data.curves.new("n", "FONT"); q.body = txt; q.font = bpy.data.fonts.load(FT, check_existing=True); q.size = tam; q.align_x = q.align_y = "CENTER"; q.fill_mode = "NONE"; q.bevel_depth = r; o = bpy.data.objects.new("n", q); bpy.context.scene.collection.objects.link(o); o.parent = comun.RAIZ; o.location = (x, y, z); o.rotation_euler = (0, 0, rz); q.materials.append(mat(c, "brilla", fuerza=k)); PARTES.setdefault(PARTE[0], []).append(o); luz("punto", c, 26, (x, y, z + .5), tam=.3)


def bombillas(x0, x1, y, z, cae=.28, n=13, cols=(0xffd27a,), k=9):
    P = [(x0 + (x1 - x0) * i / n, y - sin(PI * i / n) * cae, z) for i in range(n + 1)]; pon(None, tubo_(P, .009, 6), mat(0x14141a, "goma")); [pon(None, bola(.045, 14), mat(cols[i % len(cols)], "brilla", fuerza=k), p[0], p[1] - .05, p[2]) for i, p in enumerate(P[1:-1])]


def lampara(x, y, z, w=170, c=0xffc27a, col=0x2f7a72): pon(None, cil(.008, .008, 5, 6, 0), mat(0x101014), x, y + 2.6, z); pon(None, torno([(.36, 0), (.33, .06), (.16, .20), (.07, .30), (.06, .36), (0, .36)], 40, False), mat(col, "metal", .4, .35), x, y, z); pon(None, bola(.10, 20), mat(0xffe2a8, "brilla", fuerza=16), x, y + .02, z); luz("foco", c, w * 7, (x, y - .05, z), (x, 0, z + .2), .14, 2.3); luz("punto", c, w * .10, (x, y - .2, z), tam=.15)


def saco(x, y, z, c=0x9a8258, r=0, s=1): a = grupo(None, x, y, z, 0, r, u(-.05, .05), s); pon(a, bloque(.66, .26, .40, .11, "saco"), mat(c, "tela", None, .4))
def lata(x, y, z, h=None, r=.075): h = h or u(.17, .24); pon(None, cil(r, r, h, 24, .008), mat([0xc8402c, 0xe0a030, 0x4a8a58, 0xd8d0c0, 0x3a6aa0, 0xc06aa0][rnd.randrange(6)], "liso", .35, .25), x, y + h / 2, z); [pon(None, cil(r * 1.03, r * 1.03, .014, 24, .003), mat(0xb8bcc8, "acero", .3), x, y + q, z) for q in (.01, h - .01)]
def estante(x, y, z, w, n=0, fondo=.36): pon(None, bloque(w, .06, fondo, .015), mat(0xa86a38, "madera"), x, y, z); [pon(None, bloque(.05, .22, .26, .01), mat(0x2c2f38, "metal"), x + l * (w / 2 - .15), y - .13, z - .03) for l in (-1, 1)]; [lata(x - w / 2 + .14 + i * (w - .28) / max(1, n - 1), y + .03, z + u(-.05, .05)) for i in range(n) if rnd.random() < .9]
def caja_madera(x, y, z, a=.8, b=.55, c=.6, r=0, padre=None):
    g = grupo(padre, x, y, z, 0, r, 0); pon(g, bloque(a, b, c, .02), mat(0x8a5c34, "madera"), 0, b / 2, 0)
    for k in (.09, .5, .91): pon(g, bloque(a + .04, b * .20, .03, .008), mat([0xb07a44, 0xa06a38][int(k * 10) % 2], "madera"), 0, b * k, c / 2 + .012)
    [pon(g, bloque(.09, b, .05, .01), mat(0x6e4626, "madera"), l * (a / 2 - .03), b / 2, c / 2 + .02) for l in (-1, 1)]


def cuarto(pared, suelo, zocalo, tablas=False, vigas=0x4a3020):      # paredes, suelo, vigas y tuberías
    if tablas:
        for i in range(30): pon(None, bloque(.31, 9, .12, .015), mat(tono(pared, u(.82, 1.12)), "madera"), -4.65 + i * .32, 4.5, -2.4)
    else:
        for i in range(7):
            for j in range(5): pon(None, bloque(1.46, 1.76, .3, .04), mat(tono(pared, u(.88, 1.08)), "hormigon", escala=.8, sucio=.2), -4.5 + i * 1.5, .9 + j * 1.8, -2.45)
    for l in (-1, 1): [pon(None, bloque(.3, 9, 1.7, .04), mat(tono(pared, u(.7, .85)), "madera" if tablas else "hormigon"), l * 4.35, 4.5, -1.6 + k * 1.72) for k in range(6)]
    if suelo[0] == "tablas":
        for i in range(34): pon(None, bloque(.30, .10, 14, .012), mat(tono(suelo[1], u(.8, 1.15)), "madera"), -5.1 + i * .31, -.05, 4)
    elif suelo[0] == "losas":
        for i in range(14):
            for j in range(18): pon(None, bloque(.735, .10, .735, .02), mat(suelo[1 + (i + j) % 2], "liso", .32, .5), -4.9 + i * .75, -.05, -2.2 + j * .75)
    else: pon(None, plano(12, 16), mat(suelo[1], "hormigon"), 0, 0, 5, -PI2)
    pon(None, bloque(9.4, .26, .10, .02), mat(zocalo, "madera" if tablas else "metal"), 0, .13, -2.27)
    for z in (-1.4, .9, 3.2): pon(None, bloque(9.4, .34, .30, .04), mat(vigas, "madera"), 0, 5.2 + (z + 1.4) * .16, z)
    for y, r, c in ((4.35, .085, 0x7a4a30), (4.62, .06, 0x5a6a60)): pon(None, cil(r, r, 9.4, 20), mat(c, "metal"), 0, y, -2.16, 0, 0, PI2); [pon(None, cil(r * 1.5, r * 1.5, .10, 20), mat(c, "metal"), x, y, -2.16, 0, 0, PI2) for x in (-3.1, -.7, 1.9)]


def entrada(x=-3.05):      # la puerta por la que se entra, vista por dentro
    pon(None, bloque(1.36, 2.75, .10, .03), mat(0x11182c, "liso", .9, 0), x, 1.38, -2.27); [pon(None, bloque(.17, 2.95, .34, .03), mat(0x3c4048, "metal"), x + l * .74, 1.46, -2.2) for l in (-1, 1)]; pon(None, bloque(1.66, .22, .36, .03), mat(0x3c4048, "metal"), x, 2.9, -2.2); [pon(None, capsula(.075, 1.32, 16), mat(0x5d6672, "chapa"), x, 2.62 - i * .15, -2.15, 0, 0, PI2) for i in range(3)]; luz("panel", 0x6f9cff, 60, (x, 1.6, -1.9), (x + .6, .4, 1.5), 1.1)
    pon(None, bloque(.80, .24, .05, .02), mat(0x1c5a3c, "liso", .4), x, 3.22, -2.16); neon("SALIDA", .15, x, 3.22, -2.11, 0x62ffa6, 5, .006)


def comedor():
    cuarto(0xc8b090, ("tablas", 0x9a7a58), 0x5a3420, True); entrada(); P_ = lambda n: f"{PIN}/{n}.png"
    for y in (1.45, 2.05): estante(.35, y, -2.12, 2.3, 11)
    cuelga(papel("hoy", 420, 540, "#23372f", [("HOY HAY", .14, "t", 74, "#ffd98a"), ("LATA", .38, "t", 120, "#ffffff"), ("mañana: lata", .63, "n", 46, "#f4ecd8"), ("pasado: sorpresa", .77, "n", 40, "#f4ecd8"), ("(lata)", .89, "n", 36, "#c8d8c8")], "#c8a060"), .78, 1.0, 2.25, 1.95, -2.32, .03); neon("COMEDOR", .42, .35, 3.05, -2.2, 0xffb43c, 7, .014)
    # cocina al fondo a la derecha
    pon(None, bloque(1.1, .95, .8, .05), mat(0x3a3f4a, "metal", .4), 3.35, .47, -1.8); pon(None, bloque(.7, .45, .04, .03), mat(0xff7a2a, "brilla", fuerza=2.6), 3.35, .45, -1.39); pon(None, cil(.36, .33, .46, 40), mat(0xb8bcc8, "acero", .3), 3.35, 1.20, -1.75); pon(None, cil(.33, .33, .02, 40, 0), mat(0xc8702c, "liso", .2), 3.35, 1.41, -1.75); pon(None, cil(.12, .12, 5, 24), mat(0x2c2f38, "metal"), 3.85, 3.6, -2.0); luz("punto", 0xff8a3a, 30, (3.3, .5, -1.1), tam=.2)
    bombillas(-2.2, 4.1, 3.9, -1.2, .45, 18, (0xffd27a, 0xff8f5a, 0x9ff0d0)); bombillas(-4.2, 4.2, 4.5, 1.6, .5, 18, (0xffd27a, 0xff8f5a, 0x9ff0d0)); lampara(1.5, 3.15, .6, 240)
    lampara(-1.4, 3.6, 1.2, 190); caja_madera(-1.75, 0, -1.95, .8, .5, .5); caja_madera(-1.7, .5, -1.95, .55, .4, .45, .2)
    capa("d")      # la mesa larga con la comida: tapa las piernas de quien está detrás
    for i in range(4): pon(None, bloque(3.5, .08, .245, .015), mat([0xb8783f, 0xa86a36, 0xc0824a, 0xb07040][i], "madera"), 1.75, .92, .82 + i * .25)
    [pon(None, bloque(.14, .9, .14, .02), mat(0x7a4a28, "madera"), x, .45, z) for x in (.2, 3.3) for z in (.85, 1.5)]; pon(None, bloque(3.3, .16, .06, .015), mat(0x8a5630, "madera"), 1.75, .78, 1.62)
    for i, x in enumerate((.45, 1.25, 2.05, 2.85)):
        c = [0xe8e0cc, 0x2f8fe0, 0xe8e0cc, 0xd8544c][i]; pon(None, torno([(0, 0), (.09, 0), (.17, .07), (.19, .12), (.175, .12), (.15, .07), (0, .05)], 32, False), mat(c, "liso", .25, .1), x, .96, 1.32); pon(None, cil(.155, .15, .02, 32, 0), mat(0xd07a2c, "liso", .15), x, 1.045, 1.32); [pon(None, bola(.03, 12), mat([0xe8a040, 0x5a9a48][k % 2], "liso"), x + sin(k * 2) * .08, 1.06, 1.32 + cos(k * 2) * .08) for k in range(4)]
        pon(None, tubo_([(x + .13, 1.06, 1.36), (x + .30, 1.12, 1.44)], .014), mat(0xc4c8d4, "acero"))
    pon(None, bloque(.42, .16, .2, .07), mat(0xc8843c, "tela", .7), 1.65, 1.04, 1.02); [pon(None, tubo_([(1.53 + k * .08, 1.115, .95), (1.56 + k * .08, 1.12, 1.08)], .012), mat(0xe8c080, "tela")) for k in range(3)]; lata(.86, .96, 1.05); lata(2.45, .96, 1.0); lata(2.62, .96, 1.08)
    for x in (.8, 2.7): pon(None, bloque(1.5, .07, .32, .02), mat(0x9a6034, "madera"), x, .48, 2.15); [pon(None, bloque(.08, .46, .24, .02), mat(0x6e4224, "madera"), x + l * .6, .23, 2.15) for l in (-1, 1)]


def cocina():
    cuarto(0x6fa39a, ("losas", 0xe0d8c4, 0x3f6a66), 0x2c4a48); entrada(-3.2)
    for i in range(22):      # azulejos
        for j in range(5): pon(None, bloque(.235, .235, .05, .02), mat(tono(0xe8e2d0, u(.84, 1.06)), "liso", .2, .25), -2.1 + i * .245, .95 + j * .245, -2.28)
    pon(None, bloque(5.3, .85, .7, .03), mat(0x2f6a62, "chapa"), .7, .43, -2.0); pon(None, bloque(5.4, .08, .78, .02), mat(0xb8783f, "madera"), .7, .89, -1.98); estante(-.9, 2.55, -2.1, 1.9, 9); estante(1.9, 2.55, -2.1, 2.4, 11)
    pon(None, cil(.018, .018, 3.6, 10), mat(0xb8bcc8, "acero"), .6, 2.28, -1.9, 0, 0, PI2)
    for i, x in enumerate((-.9, -.4, .15, 1.2, 1.75, 2.2)): pon(None, cil(.17, .15, .07, 28), mat([0x3a3a44, 0xb0623a, 0xb8bcc8][i % 3], "acero", .3), x, 1.88, -1.86, PI2); pon(None, bloque(.05, .30, .03, .01), mat(0x24242a), x, 2.12, -1.88)
    for x in (-1.6, -.9, 2.5, 3.0): lata(x, .93, -1.9); lata(x + .19, .93, -1.85)
    [pon(None, bola(.08, 16), mat(0xc8965a, "tela"), 1.0 + sin(i * 2.4) * .16, .99 + (i % 3) * .05, -1.85 + cos(i * 2.4) * .14) for i in range(9)]
    neon("COCINA", .46, .7, 3.35, -2.2, 0xff6a4a, 7, .014); cuelga(papel("probar", 420, 420, "#e6d3a0", [("SI SE MUEVE", .22, "t", 62, "#33241c"), ("NO", .5, "t", 130, "#b3301c"), ("ES SOPA", .8, "t", 76, "#33241c")], "#b3301c"), .72, .72, 2.95, 1.75, -2.2, -.05)
    lampara(-.9, 3.2, .6, 200, col=0xb8402c); lampara(1.6, 3.35, 1.0, 230, col=0xb8402c); [pon(None, bola(.06, 14), mat(0xf0e8d8, "liso"), 3.3 + sin(i) * .05, 2.0 + 1.0 - i * .10, -1.7) for i in range(0)]
    capa("d")      # el perolo gigante, delante de quien remueve
    pon(None, bloque(2.1, .55, 1.0, .05), mat(0x2c2f38, "metal", .4), .15, .27, 1.7); [pon(None, bloque(.36, .20, .05, .03), mat(0xff7a2a, "brilla", fuerza=4), -.45 + i * .6, .27, 2.20) for i in range(3)]; luz("punto", 0xff7a2a, 26, (.15, .3, 2.6), tam=.3)
    pon(None, torno([(0, 0), (.62, 0), (.74, .06), (.78, .30), (.78, .62), (.82, .66), (.82, .70), (.74, .70), (.72, .60), (0, .60)], 56, False), mat(0x9aa0b0, "acero", .28), .15, .56, 1.7); pon(None, cil(.72, .72, .02, 56, 0), mat(0xd8782c, "liso", .12), .15, 1.19, 1.7); [pon(None, bola(.07 + .02 * (i % 3), 16), mat([0xe8a040, 0x6aa84a, 0xc8402c, 0xf0dcae][i % 4], "liso", .3), .15 + sin(i * 2.4) * .5 * math.sqrt(i / 13), 1.20, 1.7 + cos(i * 2.4) * .5 * math.sqrt(i / 13)) for i in range(13)]
    for l in (-1, 1): pon(None, toro(.13, .03, 24, 10), mat(0x2c2f38, "metal"), .15 + l * .86, 1.05, 1.7, 0, 0, 0)
    caja_madera(2.55, 0, 2.0, .95, .5, .7, -.2); [pon(None, bola(.11, 18), mat(tono(0xc8965a, u(.8, 1.1)), "tela"), 2.25 + (i % 4) * .2, .54 + (i // 8) * .12, 1.85 + (i // 4 % 2) * .22) for i in range(12)]


def litera(x, z, r, cols):
    g = grupo(None, x, 0, z, 0, r, 0); m = mat(0x3f5a78, "metal", .4)
    for a in (-1, 1):
        for b in (-1, 1): pon(g, cil(.05, .05, 2.6, 16), m, a * 1.05, 1.3, b * .48); pon(g, bola(.075, 16), mat(0xe0b040, "acero", .3), a * 1.05, 2.64, b * .48)
    for y, c in zip((.52, 1.72), cols):
        pon(g, bloque(2.1, .10, .94, .02), m, 0, y - .12, 0); pon(g, bloque(2.0, .20, .88, .08), mat(0xe8dcc4, "tela"), 0, y, 0); pon(g, bloque(1.35, .15, .96, .07, "saco"), mat(c, "tela"), .30, y + .10, .01); pon(g, bloque(1.36, .42, .06, .03, "saco"), mat(c, "tela"), .30, y - .08, .48); pon(g, bloque(.46, .18, .62, .09), mat(0xf6f0e4, "tela"), -.70, y + .16, 0); remate(g, .30, y - .08, .515, 1.22, .30)
    [pon(g, cil(.022, .022, .5, 10), mat(0xb8bcc8, "acero"), .78, .45 + i * .30, .54, 0, 0, PI2) for i in range(6)]; [pon(g, cil(.026, .026, 2.0, 10), mat(0xb8bcc8, "acero"), .78 + l * .24, 1.1, .54) for l in (-1, 1)]


def dormitorio():
    cuarto(0x5a6f96, ("tablas", 0x7a5438), 0x33425e, True, 0x38445e); entrada(); litera(.10, -1.55, 0, (0xc8483c, 0x3a9a7a)); litera(2.85, -1.55, 0, (0xe0a030, 0x8a5ac0)); neon("A DORMIR", .40, 1.3, 3.55, -2.2, 0x8fb8ff, 7, .013)
    bombillas(-1.9, 4.2, 3.2, -1.0, .35, 20, (0xffe2a0, 0xffc06a)); bombillas(-4.2, 4.2, 4.4, 1.4, .5, 18, (0xffe2a0, 0xffc06a)); lampara(-1.5, 3.5, 1.0, 170, col=0x8a5ac0); lampara(1.9, 3.5, 1.3, 170, col=0x8a5ac0)
    cuelga(papel("ronca", 420, 420, "#f0c22c", [("QUIEN RONQUE", .25, "t", 60, "#1b1512"), ("DUERME", .5, "t", 84, "#1b1512"), ("FUERA", .76, "t", 104, "#b3201c")], "#1b1512"), .68, .68, -1.55, 2.0, -2.3, .05); caja_madera(-1.5, 0, -1.95, .6, .55, .45); pon(None, torno([(.09, 0), (.10, .03), (.03, .06), (.03, .26), (0, .26)]), mat(0xb8402c, "metal"), -1.5, .55, -1.95); pon(None, torno([(.17, .24), (.09, .42), (0, .42)], 28, False), mat(0xffd890, "brilla", fuerza=4), -1.5, .55, -1.95)
    pon(None, cil(1.5, 1.5, .03, 56), mat(0xa03a48, "tela"), -.2, .02, 1.7); pon(None, cil(1.15, 1.15, .035, 56), mat(0xe0b060, "tela"), -.2, .024, 1.7); pon(None, cil(.8, .8, .04, 56), mat(0x3a7a8a, "tela"), -.2, .028, 1.7)
    capa("d"); g = grupo(None, .1, 0, 2.15, 0, 0, 0)      # la cama donde se salta
    pon(g, bloque(2.5, .16, .30, .03), mat(0x3f5a78, "metal"), 0, .22, .52); [pon(g, cil(.055, .055, .62, 16), mat(0x3f5a78, "metal"), l * 1.25, .31, .55) for l in (-1, 1)]; [pon(g, bola(.085, 16), mat(0xe0b040, "acero", .3), l * 1.25, .65, .55) for l in (-1, 1)]; pon(g, bloque(2.4, .26, 1.0, .10), mat(0xe8dcc4, "tela"), 0, .42, 0); pon(g, bloque(1.7, .14, 1.06, .07, "saco"), mat(0xd8544c, "tela"), .35, .52, .01); pon(g, bloque(1.72, .40, .07, .03, "saco"), mat(0xd8544c, "tela"), .35, .36, .54); remate(g, .35, .36, .585, 1.55, .28); pon(g, bloque(.55, .22, .74, .10), mat(0xf6f0e4, "tela"), -.85, .60, 0)


def salon():
    cuarto(0x7a3f5c, ("tablas", 0x6e4630), 0x3a1c30, True, 0x3a2030); entrada(); neon("FIESTA", .62, 1.75, 3.35, -2.2, 0xff5fd0, 9, .02, .05); neon("24", .5, 2.9, 2.65, -2.2, 0x5fe0ff, 8, .018, -.08)
    pon(None, bloque(1.15, .62, .5, .04), mat(0x6e4224, "madera"), .55, .31, -1.95); tv = grupo(None, .55, .62, -1.95, 0, .12, 0); pon(tv, bloque(1.0, .76, .5, .08), mat(0xc87a2c, "liso", .35), 0, .40, 0); pon(tv, bloque(.68, .56, .06, .05), mat(0x86e8ff, "brilla", fuerza=2.4), -.12, .41, .25); [pon(tv, cil(.045, .045, .04, 20), mat(0x24242a), .37, .56 - i * .16, .26, PI2) for i in range(3)]; [pon(tv, tubo_([(l * .05, .78, 0), (l * .30, 1.25, 0)], .012), mat(0xc4c8d4, "acero")) for l in (-1, 1)]; luz("panel", 0x7fe0ff, 60, (.5, 1.0, -1.4), (.4, .6, 1.5), .6)
    for x in (2.1, 3.6): pon(None, bloque(.72, 1.35, .55, .04), mat(0x24202c, "madera"), x, .68, -1.9); [(pon(None, toro(r, .03, 32, 10), mat(0x6a6a78, "acero"), x, y, -1.61), pon(None, cil(r, r, .03, 32), mat(0x14141a, "goma"), x, y, -1.62, PI2), pon(None, bola(r * .38, 20), mat(0xe8c84a, "acero", .3), x, y, -1.62, s=(1, 1, .5))) for r, y in ((.24, .42), (.15, .98))]
    pon(None, bloque(.72, .40, .55, .04), mat(0x8a5630, "madera"), 2.85, .20, -1.9); pon(None, bloque(.66, .12, .5, .03), mat(0xb8402c, "liso", .3), 2.85, .46, -1.9); pon(None, cil(.22, .22, .02, 40), mat(0x101014, "liso", .1), 2.80, .535, -1.88); pon(None, cil(.07, .07, .024, 24), mat(0xffc62e), 2.80, .537, -1.88)
    # bola de espejos
    pon(None, cil(.01, .01, 3, 6, 0), mat(0x101014), -.35, 5.1, .4); pon(None, bola(.36, 36), mat(0x9aa0b8, "acero", .3), -.35, 3.55, .4)
    for j in range(9):
        f = -1.25 + j * .3125; k = max(5, int(24 * cos(f)))
        for i in range(k): a = 2 * PI * i / k; pon(None, caja(.075, .075, .012, .002), mat([0xffffff, 0xffb0e8, 0xa0e8ff, 0xfff0a0][(i * 7 + j * 3) % 4], "acero", .08, 0), -.35 + sin(a) * cos(f) * .365, 3.55 + sin(f) * .365, .4 + cos(a) * cos(f) * .365, -f, a, 0)
    for x, c, d in ((-2.6, 0xff4ac0, -.8), (3.2, 0x40c8ff, .8), (.3, 0xffc040, 0), (-1.0, 0x8a5aff, 1.6)): luz("foco", c, 2600, (x, 5.0, 1.0), (d, 0, 1.4), .2, 1.0)
    luz("panel", 0xffb0d8, 260, (0, 3.6, 6), (0, 1, 0), 2.4)
    q = random.Random(3); [pon(None, plano(u(.07, .13), u(.06, .11)), mat([0xff9ae0, 0x9ae8ff, 0xfff0a0][i % 3], "brilla", fuerza=q.uniform(.7, 1.8)), q.uniform(-4, 4), q.uniform(1.2, 5), -2.30, 0, 0, q.uniform(-.4, .4)) for i in range(34)]; [pon(None, plano(u(.10, .2), u(.08, .15)), mat([0xff9ae0, 0x9ae8ff, 0xfff0a0][i % 3], "brilla", fuerza=q.uniform(.4, 1)), q.uniform(-3.4, 3.4), .012, q.uniform(-1, 5), -PI2, 0, q.uniform(0, 3)) for i in range(34)]
    bombillas(-4.2, 4.2, 4.5, 1.5, .5, 18, (0xff5fd0, 0x5fe0ff, 0xffd23f)); cuelga(papel("baila", 420, 420, "#2b1a4a", [("AQUÍ BAILA", .28, "t", 74, "#ffd23f"), ("HASTA", .5, "t", 74, "#ffffff"), ("EL CONTABLE", .74, "t", 70, "#ff7ad0")], "#ff7ad0"), .66, .66, -1.5, 1.95, -2.3, -.05)
    capa("d")      # el sofá, de espaldas
    pon(None, bloque(2.0, .82, .30, .13, "saco"), mat(0x2f8a86, "tela"), 2.75, .62, 2.55); [pon(None, bloque(.34, .66, .95, .13), mat(0x287874, "tela"), 2.75 + l * 1.05, .40, 2.25) for l in (-1, 1)]; pon(None, bloque(1.9, .32, .3, .06), mat(0x287874, "tela"), 2.75, .20, 2.55); pon(None, bloque(.42, .42, .06, .03), mat(0xe0a030, "tela"), 2.35, .66, 2.72, 0, 0, .15); remate(None, 2.35, .66, 2.755, .34, .34)


def taller():
    cuarto(0x7c7a80, ("liso", 0x55525a), 0x2c2f38); entrada(-3.2)
    # la ventana tapiada, con manos de zombi
    pon(None, bloque(2.5, 1.9, .10, .03), mat(0x16243a, "liso", .9, 0), .5, 1.95, -2.26); luz("panel", 0x6fd070, 90, (.5, 2.0, -2.0), (.4, 1.2, 1), 1.2)
    v = mat(0x7cc04a, "piel"); r = mat(0x5a4a6a, "tela")
    for x, y, a in ((-.35, 2.35, .3), (.25, 1.55, -.2), (.95, 2.2, .1), (1.45, 1.6, -.4)):
        b = grupo(None, x, y, -2.05, 0, 0, a); pon(b, bloque(.17, .34, .17, .06, "roto"), r, 0, -.18, .02); pon(b, bloque(.15, .30, .15, .06), v, 0, .10, .06, .25); [pon(b, capsula(.028, .10, 10), v, -.055 + i * .037, .30 + (i % 2) * .02, .12, .5, 0, (i - 1.5) * -.15) for i in range(4)]
    for x, y, a in ((-.45, 2.72, 0),): [pon(None, bola(.05, 16), mat(0xffe84a, "brilla", fuerza=4), .35 + l * .10 + k * .95, 2.02 + k * .2, -2.18) for l in (-1, 1) for k in (0, 1)]
    for i, (y, a) in enumerate(((2.70, .05), (2.30, -.09), (1.86, .07), (1.44, -.05), (1.12, .03))): pon(None, bloque(2.9, .25, .07, .02), mat([0xb07a44, 0x9a6636, 0xc08a50][i % 3], "madera"), .5, y, -1.94 + (i % 2) * .05, 0, 0, a); [pon(None, cil(.022, .022, .03, 10), mat(0xc4c8d4, "acero"), .5 + l * 1.3, y + l * 1.3 * a + k * .05, -1.88 + (i % 2) * .05, PI2) for l in (-1, 1) for k in (-1, 1)]
    neon("MURALLA", .40, .5, 3.55, -2.2, 0xff4a3a, 8, .014); pon(None, bloque(1.7, 1.5, .06, .02), mat(0x8a5c34, "madera"), 3.1, 2.0, -2.2)
    for i, x in enumerate((2.5, 2.85, 3.2, 3.55)):
        pon(None, cil(.024, .028, .62, 12), mat(0xc08a50, "madera"), x, 1.95, -2.10); pon(None, [bloque(.26, .11, .10, .02), bloque(.05, .34, .22, .01), bloque(.20, .20, .05, .02), bloque(.30, .08, .08, .02)][i], mat([0x8a90a0, 0xd22f2a, 0xc4c8d4, 0x3a3a44][i], "acero", .3), x + .02, 2.28, -2.10)
    for k in range(3): [saco(-1.95 + i * .60 + (k % 2) * .28, .13 + k * .23, -1.75) for i in range(2)]
    cuelga(papel("clavos", 420, 420, "#f0c22c", [("MÁS CLAVOS", .27, "t", 74, "#1b1512"), ("MENOS", .52, "t", 86, "#1b1512"), ("MORDISCOS", .77, "t", 80, "#b3201c")], "#1b1512"), .66, .66, -1.55, 2.2, -2.24, .06)
    lampara(-.8, 3.3, .8, 210, col=0xc87a2c); lampara(1.9, 3.3, 1.1, 230, col=0xc87a2c); [pon(None, bloque(.24, 3.2, .06, .02), mat([0xb07a44, 0x9a6636][i % 2], "madera"), 3.75 + i * .05, 1.5, -1.5 + i * .12, 0, .5, .08 + i * .03) for i in range(4)]
    capa("d")      # el banco de trabajo
    pon(None, bloque(2.9, .14, .85, .03), mat(0xb8783f, "madera"), .35, .92, 1.75); [pon(None, bloque(.16, .88, .16, .02), mat(0x7a4a28, "madera"), .35 + l * 1.3, .44, z) for l in (-1, 1) for z in (1.45, 2.05)]; pon(None, bloque(2.7, .14, .06, .02), mat(0x8a5630, "madera"), .35, .76, 2.14); pon(None, bloque(1.7, .10, .30, .02), mat(0xd8a868, "madera"), .05, 1.04, 1.70, 0, .06, 0)
    [pon(None, cil(.03, .012, .20, 10), mat(0xc4c8d4, "acero", .25), x, 1.17, 1.72, 0, 0, a) for x, a in ((-.45, .1), (-.15, -.12), (.62, .06))]; ba = grupo(None, 1.35, .99, 1.85, 0, -.2, 0); pon(ba, bloque(.60, .26, .30, .03), mat(0xd22f2a, "metal", .35), 0, .14, 0); pon(ba, tubo_([(-.2, .27, 0), (-.18, .40, 0), (.18, .40, 0), (.2, .27, 0)], .022), mat(0x2c2f38, "metal"))
    pon(None, torno([(.17, 0), (.20, .30), (.18, .30), (.16, .03), (0, .03)], 32, False), mat(0x8a90a0, "acero"), 2.45, 0, 2.3); [pon(None, capsula(.02, .30, 8), mat(0xc4c8d4, "acero"), 2.45 + sin(i * 2) * .1, .34, 2.3 + cos(i * 2) * .1, u(-.3, .3), 0, u(-.3, .3)) for i in range(9)]


def planta(x, y, z, tipo, s=1):
    g = grupo(None, x, y, z, 0, u(0, 6), 0, s); v = mat([0x4aa04a, 0x3f8f52, 0x5ab04a][rnd.randrange(3)], "tela", .7)
    if tipo == "tomate":
        pon(g, cil(.012, .016, .95, 8), mat(0xa06a38, "madera"), 0, .47, 0); [pon(g, bola(.13, 14), v, sin(i * 2.4) * .13, .16 + i * .09, cos(i * 2.4) * .13, 0, i, 0, (1.2, .55, .9)) for i in range(9)]; [pon(g, bola(.062, 16), mat(0xe8322a if i % 4 else 0xf0a030, "liso", .2, 0), sin(i * 2.1 + 1) * .20, .20 + i * .10, cos(i * 2.1 + 1) * .20) for i in range(8)]
    elif tipo == "lechuga": [pon(g, bola(.15, 16), mat(tono(0x7cc84a, .8 + .05 * (i % 6)), "tela", .7), sin(i * 2.4) * .10 * (i / 6), .10 + (6 - i) * .012, cos(i * 2.4) * .10 * (i / 6), sin(i) * .6, 0, cos(i) * .6, (1, .8, .28)) for i in range(11)]
    else: [pon(g, tubo_([(0, 0, 0), (sin(i * 1.05) * .10, .22, cos(i * 1.05) * .10), (sin(i * 1.05) * .24, .30, cos(i * 1.05) * .24)], lambda t: .022 * (1 - t * .6)), v) for i in range(6)]; pon(g, torno([(0, -.03), (.05, -.01), (.06, .03), (0, .05)]), mat(0xf0802a, "liso", .4), 0, .01, 0)


def bancal(x, z, w, tipo, n, alto=.42, fondo=.62):
    pon(None, bloque(w, alto, fondo, .03), mat(0x9a6438, "madera"), x, alto / 2, z); [pon(None, bloque(w + .05, .10, fondo + .05, .02), mat(0xb87c46, "madera"), x, y, z) for y in (.07, alto - .04)]; pon(None, bloque(w - .10, .10, fondo - .10, .03), mat(0x3a2418, "tela", .95, .5), x, alto + .02, z); [planta(x - w / 2 + .24 + i * (w - .48) / max(1, n - 1), alto + .05, z + u(-.05, .05), tipo) for i in range(n)]


def huerto():
    cuarto(0x5c7a5a, ("liso", 0x5a4a3c), 0x2f4030, True, 0x3a3a28); entrada(); neon("HUERTO", .46, .9, 3.6, -2.2, 0x6aff7a, 7, .014); bancal(-.4, -1.75, 1.9, "tomate", 5); bancal(1.75, -1.75, 1.9, "tomate", 5); bancal(3.7, -1.5, 1.4, "lechuga", 4)
    for x in (-.4, 1.75): pon(None, bloque(1.8, .10, .34, .03), mat(0xe8e8f0, "metal"), x, 2.55, -1.6); pon(None, bloque(1.6, .03, .22, .01), mat(0xff7ae0, "brilla", fuerza=6), x, 2.49, -1.6); luz("panel", 0xff8ae8, 70, (x, 2.4, -1.5), (x, .5, -1.4), .9); [pon(None, cil(.008, .008, 2.5, 6, 0), mat(0x101014), x + l * .7, 3.8, -1.6) for l in (-1, 1)]
    cuelga(papel("lechuga", 420, 420, "#e6e0b0", [("NO HABLES", .22, "t", 72, "#2f5a28"), ("CON LAS", .45, "t", 72, "#2f5a28"), ("LECHUGAS", .68, "t", 80, "#b3301c"), ("se crecen", .87, "n", 44, "#33241c")], "#2f5a28"), .66, .66, 2.95, 1.95, -2.32, .05); bombillas(-4.2, 4.2, 4.4, 1.5, .5, 18, (0xfff0b0, 0x9fffb0)); lampara(-.9, 3.4, 1.1, 210, 0xffd89a, 0x3f7a42); lampara(1.9, 3.4, 1.1, 210, 0xffd89a, 0x3f7a42)
    q = random.Random(5); [pon(None, tubo_([(q.uniform(-3.3, 3.3), .012, q.uniform(-.8, 4)) for _ in range(1)] * 2, .001), mat(0xd8b050, "tela")) for i in range(1)]; [pon(None, capsula(.012, q.uniform(.12, .28), 6), mat([0xe0b850, 0xc89a3a][i % 2], "tela"), q.uniform(-3.4, 3.6), .015, q.uniform(-.9, 4.2), PI2, q.uniform(0, 3), 0) for i in range(150)]; pon(None, bloque(.9, .6, .6, .1, "saco"), mat(0xe0b850, "tela"), -1.75, .3, -1.8)
    capa("d"); bancal(.35, 1.75, 2.7, "lechuga", 7, .46, .66); [planta(-.8 + i * .33, .50, 1.55, "zanahoria", .9) for i in range(8)]


def letrinas():
    cuarto(0x7f9aa6, ("losas", 0xc8d4d4, 0x7a98a0), 0x3a5058); entrada(-3.25); neon("LETRINAS", .40, .95, 3.62, -2.2, 0xc6ff4a, 7, .013)
    for i, x in enumerate((-.65, .95, 2.55)):
        pon(None, bloque(1.42, 2.75, .10, .03), mat(0x6e4424, "madera"), x, 1.38, -2.2); [pon(None, bloque(.20, 2.35, .07, .015), mat(tono(0xa86a38, u(.85, 1.1)), "madera"), x - .42 + k * .21, 1.25, -2.10) for k in range(5)]; [pon(None, bloque(.12, 2.7, .26, .02), mat(0x5a3820, "madera"), x + l * .70, 1.35, -2.1) for l in (-1, 1)]; pon(None, bloque(1.56, .16, .5, .03), mat(0x8a3226, "chapa"), x, 2.80, -2.02, .15)
        lu = pon(None, toro(.17, .17, 36, 12, PI), mat(0x140c08), x - .02, 1.95, -2.075, 0, 0, PI2 + .3, (.8, .8, .1)); pon(None, bola(.05, 16), mat(0xe0b040, "acero", .3), x + .38, 1.15, -2.03); t = ["OCUPADO", "OCUPADO", "NI LO PIENSES"][i]; cuelga(papel(f"wc{i}", 420, 150, ["#b3201c", "#b3201c", "#e2a818"][i], [(t, .5, "t", 84, "#ffffff" if i < 2 else "#1b1512")]), .74, .26, x, 1.50, -2.05, [.04, -.05, .03][i])
    for x in (-1.35, 3.6): pon(None, bloque(.16, .05, .03, .01), mat(0xb8bcc8, "acero"), x, 1.5, -2.2)
    lampara(-.7, 3.4, .9, 200, 0xe8ffc0, 0x5a7a3a); lampara(1.9, 3.4, .9, 210, 0xe8ffc0, 0x5a7a3a); q = random.Random(8); [pon(None, cil(.10 + q.random() * .22, .10 + q.random() * .22, .012, 28, 0), mat(0x86a83a, "liso", .05), q.uniform(-2.4, 3), .006, q.uniform(-.8, 3.4), s=(1.5, 1, 1)) for i in range(9)]
    capa("d"); g = grupo(None, .45, 0, 1.85, 0, .35, 0); m = mat(0xf0ece0, "liso", .15, .3)      # la taza y el cubo
    pon(g, torno([(0, 0), (.28, 0), (.26, .06), (.17, .16), (.19, .28), (.33, .44), (.36, .52), (.30, .53), (.24, .44), (0, .40)], 48), m); pon(g, toro(.31, .055, 48, 12), mat(0xa86a38, "madera"), 0, .56, 0, PI2, 0, 0, (1, 1.1, .8)); pon(g, bloque(.66, .60, .26, .06), m, 0, .86, -.46); pon(g, bloque(.72, .08, .32, .03), m, 0, 1.19, -.46); pon(g, bloque(.05, .10, .05, .02), mat(0xb8bcc8, "acero"), -.22, 1.05, -.31); pon(g, cil(.25, .25, .02, 40, 0), mat(0x8ac83a, "liso", .08), 0, .49, 0); [pon(g, bola(.05 + .02 * (i % 3), 14), mat(0xa8e04a, "liso", .1), sin(i * 2.4) * .15, .50, cos(i * 2.4) * .15) for i in range(6)]
    c = grupo(None, 1.55, 0, 2.1); pon(c, torno([(.20, 0), (.27, .44), (.25, .44), (.18, .03), (0, .03)], 40, False), mat(0x2f8fe0, "liso", .35)); pon(c, cil(.235, .235, .02, 40, 0), mat(0xbfe8ff, "liso", .05), 0, .36, 0); [pon(c, bola(.05 + .02 * (i % 3), 14), mat(0xffffff, "liso", .1, 0), sin(i * 2.4) * .15, .39, cos(i * 2.4) * .15) for i in range(9)]


for q in QUE:
    t0 = time.time(); s = empieza(); s.view_settings.exposure = .42; rnd.seed(7); capa("f"); globals()[q](); ambiente(0x6a6478, .5); luz("panel", 0xffe4c4, 420, (1.8, 5.2, 9), (0, 1.0, 0), 2.6); luz("panel", 0x86a0ff, 120, (-4, 4.5, 8), (0, 1, 0), 3)
    fv = 2 * math.atan(math.tan(math.radians(39) / 2) * MH / H); cam = camara((0, 4.3, 15), (0, 1.55, 0), fov=fv); cam.data.shift_y = -(MH / 2 - MY - H / 2) / MH
    for c in ("f", "d"):
        for n, L in PARTES.items():
            for o in L: o.visible_camera = n == c
        if c in PARTES: saca(f"{SAL}/{q}{'_d' if c == 'd' else ''}.png", int(MW * ESC), int(MH * ESC), MU)
    print("HECHO", q, round(time.time() - t0, 1), "s", flush=True)
