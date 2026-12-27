"""python pintura_barco.py <salida> <letras.ttf> <titulos.ttf>: carteles, mapa, brújula y emblema del barco pirata"""
import sys, os, math
sys.argv[1:] = sys.argv[1:4]
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SAL, FT, FN = sys.argv[1:4]; os.makedirs(SAL, exist_ok=True); rng = np.random.default_rng(4)
F = lambda n, t: ImageFont.truetype(FT if n == "t" else FN, t)
TI, RO, OR, PAP = "#241a14", "#a3281c", "#e8b23a", "#e8d6a8"


def fbm(w, h, base=4, oct_=6, est=(1, 1)):
    A = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct_):
        n = base * 2 ** o; gx, gy = max(2, int(n * w / max(w, h) * est[0])) + 1, max(2, int(n * h / max(w, h) * est[1])) + 1
        A += amp * np.asarray(Image.fromarray((rng.random((gy, gx)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255; tot += amp; amp *= .55
    return A / tot


def gasta(im, k=.5, borde=True, sucio=(84, 54, 30)):
    w, h = im.size; a = np.asarray(im.convert("RGB"), float); m = np.clip((fbm(w, h, 5, 7) - .55) * 8, 0, 1)[..., None] * k; a = a * (1 - m) + np.array(sucio) * m; a *= (1 - np.clip((fbm(w, h, 3, 5, (4, .4)) - .52) * 4, 0, .5) * k)[..., None]
    if borde: X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); a *= (1 - .45 * np.clip(np.maximum(abs(X), abs(Y)) - .82, 0, 1) / .18)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def calavera(n, claro="#f2ead6", osc="#1a1514", bigote="#b8622a", sombra=True):
    """el emblema del barco: una calavera con el bigote del capitán, y dos tenedores cruzados con su croqueta"""
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = lambda *q: [v * n for v in q]
    def tenedor(sx):
        t = Image.new("RGBA", (n, n), (0, 0, 0, 0)); e = ImageDraw.Draw(t); c = claro
        e.rounded_rectangle(u(.475, .26, .525, .97), n * .025, c); e.rounded_rectangle(u(.42, .20, .58, .29), n * .04, c)
        for x in (.42, .487, .554): e.rounded_rectangle(u(x, .09, x + .030, .24), n * .014, c)
        e.ellipse(u(.405, .015, .595, .135), "#b8702c"); e.ellipse(u(.425, .03, .55, .085), "#d8944a")
        for i in range(16): a = i * 2.4; r = .07 * math.sqrt(i / 16); e.ellipse(u(.5 + r * 1.2 * math.cos(a) - .006, .075 + r * .75 * math.sin(a) - .006, .5 + r * 1.2 * math.cos(a) + .006, .075 + r * .75 * math.sin(a) + .006), "#8a4e1c")
        return t.rotate(sx * 48, Image.BICUBIC, center=(n * .5, n * .56))
    for sx in (1, -1): im.alpha_composite(tenedor(sx))
    d = ImageDraw.Draw(im); d.ellipse(u(.24, .16, .76, .66), claro); d.rounded_rectangle(u(.345, .54, .655, .77), n * .05, claro)      # cráneo
    for x in (.385, .615): d.ellipse(u(x - .078, .36, x + .078, .52), osc); d.ellipse(u(x - .045, .39, x - .005, .43), claro)
    d.polygon(u(.5, .505, .535, .575, .465, .575), osc)
    for x in (.42, .5, .58): d.rounded_rectangle(u(x - .007, .665, x + .007, .765), n * .006, osc)
    for s in (-1, 1):      # el bigotazo
        P = [(.495, .590), (.55, .568), (.62, .585), (.69, .635), (.755, .640), (.795, .600), (.790, .545), (.835, .600), (.810, .680), (.735, .725), (.64, .715), (.56, .670), (.495, .645)]
        C = []; m = len(P)
        for i in range(m):
            a, b, c, e = (np.array(P[(i + q) % m]) for q in (-1, 0, 1, 2))
            C += [tuple(.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - e) * k * k + (3 * b - a - 3 * c + e) * k ** 3)) for k in np.linspace(0, 1, 8, endpoint=False)]
        d.polygon([v * n for x, y in C for v in (.5 + (x - .5) * s, y)], bigote)
    d.line(u(.60, .20, .57, .26, .61, .30), osc, int(n * .012)); return im.resize((n // 2, n // 2), Image.LANCZOS)


def cartel(nombre, w, h, fondo, lineas=(), k=.45, marco=None, cal=None):
    im = Image.new("RGB", (w * 2, h * 2), fondo); d = ImageDraw.Draw(im); w2, h2 = w * 2, h * 2
    if marco: d.rounded_rectangle((26, 26, w2 - 26, h2 - 26), 30, outline=marco, width=14)
    if cal: q = calavera(int(cal[2] * h2) * 2); im.paste(q, (int(cal[0] * w2 - q.width / 2), int(cal[1] * h2 - q.height / 2)), q)
    for t, x, y, f, tam, c in lineas:
        tam *= 2; q = F(f, tam)
        while d.textlength(t, q) > w2 - 90: tam -= 4; q = F(f, tam)
        d.text((x * w2, y * h2), t, c, q, "mm")
    gasta(im.resize((w, h), Image.LANCZOS), k).save(f"{SAL}/{nombre}.png")


calavera(2048).save(f"{SAL}/calavera.png")
cartel("nombre", 1700, 300, "#5a1a16", [("LA CROQUETA NEGRA", .5, .53, "n", 190, "#f0c860")], .35, "#f0c860")
cartel("vomitar", 520, 400, "#d9c08a", [("PROHIBIDO", .5, .22, "t", 74, RO), ("VOMITAR", .5, .47, "t", 88, TI), ("contra el viento", .5, .74, "n", 48, TI)], .5, RO)
cartel("motin", 420, 460, "#f1e4c4", [("DÍAS SIN", .5, .17, "t", 62, TI), ("MOTÍN", .5, .36, "t", 80, TI), ("0", .5, .72, "t", 190, RO)], .45, TI)
cartel("calcetin", 420, 540, "#e4cf9c", [("SE BUSCA", .5, .14, "t", 74, RO), ("mi calcetín", .5, .36, "n", 60, TI), ("izquierdo", .5, .50, "n", 60, TI), ("RECOMPENSA:", .5, .72, "t", 48, TI), ("el derecho", .5, .86, "n", 58, RO)], .5)
cartel("menu", 440, 560, "#33291f", [("HOY HAY", .5, .15, "t", 70, "#f2ead6"), ("croquetas", .5, .37, "n", 62, "#f0c860"), ("croquetas", .5, .53, "n", 62, "#f0c860"), ("y croquetas", .5, .69, "n", 62, "#f0c860"), ("(sin pasas)", .5, .87, "n", 42, "#e0a890")], .3, "#8a6a44")
cartel("grumetes", 760, 260, "#7a4a26", [("CAMAROTE DE LUJO", .5, .36, "t", 84, "#f0d890"), ("si no te mueves, hay sitio", .5, .74, "n", 50, "#f2ead6")], .35, "#f0d890")
cartel("placa", 900, 300, "#efdcae", [], .2, "#7a4a26"); cartel("polvora", 460, 300, "#2a2220", [("PÓLVORA", .5, .36, "t", 86, "#f0c860"), ("y garbanzos", .5, .74, "n", 50, "#f2ead6")], .35)
# mapa del tesoro
w, h = 1100, 800; im = Image.new("RGB", (w * 2, h * 2), PAP); d = ImageDraw.Draw(im)
def isla(cx, cy, r, c, s):
    q = np.random.default_rng(s); P = [(cx + r * (1 + .28 * math.sin(3 * a + s) + .10 * q.random()) * math.cos(a), cy + r * .7 * (1 + .22 * math.cos(2 * a + s)) * math.sin(a)) for a in [i * 2 * math.pi / 60 for i in range(60)]]; d.polygon(P, c); d.line(P + P[:1], "#5a3a20", 9)
for i in range(14): y = 120 + i * 105; d.arc((160 + (i * 397) % 1700, y, 260 + (i * 397) % 1700, y + 50), 180, 360, "#9ab0a0", 8)
isla(620, 560, 330, "#c8b878", 2); isla(1560, 980, 420, "#bcae68", 5); isla(1650, 330, 170, "#c8b878", 9); isla(480, 1240, 160, "#c8b878", 12)
ca = [(560, 620), (760, 700), (900, 860), (1080, 900), (1230, 820), (1400, 860), (1530, 990), (1640, 1010)]
for a, b in zip(ca, ca[1:]):
    n = int(math.dist(a, b) / 46)
    for i in range(n): k0, k1 = i / n, (i + .55) / n; d.line((a[0] + (b[0] - a[0]) * k0, a[1] + (b[1] - a[1]) * k0, a[0] + (b[0] - a[0]) * k1, a[1] + (b[1] - a[1]) * k1), RO, 16)
for s in (1, -1): d.line((1640 - 70, 1010 - 70 * s, 1640 + 70, 1010 + 70 * s), RO, 34)
for x, y in ((560, 470), (700, 520), (1480, 840), (1760, 1080)): d.polygon([(x - 60, y + 40), (x, y - 70), (x + 60, y + 40)], "#8a6a40", "#5a3a20")
q = calavera(520); im.paste(q, (1110, 1190), q); d.text((420, 150), "AQUÍ NO", TI, F("t", 110), "mm"); d.text((1700, 1330), "¡AQUÍ!", RO, F("t", 120), "mm")
im = im.resize((w, h), Image.LANCZOS); gasta(im, .45, sucio=(120, 82, 42)).save(f"{SAL}/mapa.png")
# esfera de la brújula
n = 1200; im = Image.new("RGB", (n, n), "#efe0b4"); d = ImageDraw.Draw(im); c = n / 2; d.ellipse((60, 60, n - 60, n - 60), outline=TI, width=16); d.ellipse((190, 190, n - 190, n - 190), outline=TI, width=6)
for i in range(8):
    a = i * math.pi / 4; L = 380 if i % 2 == 0 else 250
    for s, k in ((1, RO if i % 2 == 0 else TI), (-1, "#d8b868")): d.polygon([(c, c), (c + L * math.sin(a), c - L * math.cos(a)), (c + 90 * math.sin(a + s * math.pi / 8), c - 90 * math.cos(a + s * math.pi / 8))], k, TI)
for i, t in enumerate("NESO"): a = i * math.pi / 2; d.text((c + 480 * math.sin(a), c - 480 * math.cos(a)), t, TI, F("t", 130), "mm")
gasta(im, .25, False).save(f"{SAL}/brujula.png")
# lona de la vela: tela con costuras, remiendos y el emblema
w, h = 1400, 1100; im = Image.new("RGB", (w, h), "#efe2c2"); d = ImageDraw.Draw(im)
for i in range(1, 7): x = i * w // 7; d.line((x, 0, x, h), "#c8b48a", 5); d.line((x + 9, 0, x + 9, h), "#dccba2", 3)
for x, y, a, b, c_, r in ((150, 700, 210, 170, "#c0603a", 8), (1130, 210, 180, 200, "#4f8a88", -10), (1010, 830, 190, 150, "#d8a840", 5)):
    t = Image.new("RGBA", (a + 60, b + 60), (0, 0, 0, 0)); e = ImageDraw.Draw(t); e.rectangle((30, 30, a + 30, b + 30), c_)
    for i in range(30, a + 30, 34): e.line((i, 16, i + 6, 44), TI, 6); e.line((i, b + 16, i + 6, b + 44), TI, 6)
    for i in range(30, b + 30, 34): e.line((16, i, 44, i + 6), TI, 6); e.line((a + 16, i, a + 44, i + 6), TI, 6)
    t = t.rotate(r, Image.BICUBIC, True); im.paste(t, (x, y), t)
q = calavera(1720, "#2a211c", "#efe2c2", "#a8481e"); im.paste(q, (w // 2 - 430, 130), q); gasta(im, .28, False, (150, 118, 72)).save(f"{SAL}/vela.png"); print("listo", len(os.listdir(SAL)))
