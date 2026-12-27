"""python pintura_bunker.py <salida> <plantilla.ttf> <maquina.ttf>: carteles y texturas del búnker nuclear"""
import sys, os, math
sys.argv[1:] = sys.argv[1:4]
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SAL, FT, FN = sys.argv[1:4]; os.makedirs(SAL, exist_ok=True); rng = np.random.default_rng(9)
F = lambda n, t: ImageFont.truetype(FT if n == "t" else FN, t)


def fbm(w, h, base=4, oct_=6, est=(1, 1)):
    A = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct_):
        n = base * 2 ** o; gx, gy = max(2, int(n * w / max(w, h) * est[0])) + 1, max(2, int(n * h / max(w, h) * est[1])) + 1
        A += amp * np.asarray(Image.fromarray((rng.random((gy, gx)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255; tot += amp; amp *= .55
    return A / tot


def gasta(im, k=.5, borde=True):
    w, h = im.size; a = np.asarray(im.convert("RGB"), float); n = fbm(w, h, 5, 7); m = np.clip((n - .55) * 9, 0, 1)[..., None] * k; a = a * (1 - m) + np.array([66, 44, 30]) * m
    v = fbm(w, h, 3, 5, (4, .4)); a *= (1 - np.clip((v - .52) * 4, 0, .5) * k)[..., None]
    if borde: X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); a *= (1 - .4 * np.clip(np.maximum(abs(X), abs(Y)) - .84, 0, 1) / .16)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def trebol(d, x, y, r, c):      # el símbolo de radiación
    d.ellipse((x - r * .2, y - r * .2, x + r * .2, y + r * .2), c)
    for a in (-90, 30, 150):
        P = [(x + q * r * math.cos(math.radians(a + t)), y + q * r * math.sin(math.radians(a + t))) for q, T in ((.30, range(-30, 31, 3)), (1, range(30, -31, -3))) for t in T]; d.polygon(P, c)


def cartel(nombre, w, h, fondo, lineas=(), k=.45, marco=None, tre=None):
    im = Image.new("RGB", (w * 2, h * 2), fondo); d = ImageDraw.Draw(im); w2, h2 = w * 2, h * 2
    if marco: d.rounded_rectangle((26, 26, w2 - 26, h2 - 26), 34, outline=marco, width=16)
    if tre: trebol(d, tre[0] * w2, tre[1] * h2, tre[2] * h2, tre[3])
    for t, x, y, f, tam, c in lineas:
        tam *= 2; q = F(f, tam)
        while d.textlength(t, q) > w2 - 90: tam -= 4; q = F(f, tam)
        d.text((x * w2, y * h2), t, c, q, "mm")
    gasta(im.resize((w, h), Image.LANCZOS), k).save(f"{SAL}/{nombre}.png")


def rayas(n, w, h, q=120, a="#e8ac14", b="#17151a", k=1):
    im = Image.new("RGB", (w * 2, h * 2), a); d = ImageDraw.Draw(im)
    for i in range(-h * 2, w * 2 + h * 2, q): d.polygon([(i, h * 2), (i + q / 2, h * 2), (i + q / 2 + h * 2, 0), (i + h * 2, 0)], b)
    im = im.resize((w, h), Image.LANCZOS); A = np.asarray(im, float); m = np.clip((fbm(w, h, 7, 7) - .56) * 14, 0, 1)[..., None] * k; A = A * (1 - m) + np.array([78, 58, 50]) * m; gasta(Image.fromarray(A.astype("uint8")), .45, False).save(f"{SAL}/{n}.png")


AM, NE, RO = "#f2b81a", "#1a1614", "#b8261c"
rayas("rayas", 1024, 128); rayas("aro", 4096, 128, 128)
cartel("bunker", 1280, 330, "#2c4a3c", [("BÚNKER 7", .60, .53, "t", 190, "#f6e7b8")], .4, "#f6e7b8", (.125, .5, .33, AM))
cartel("peligro", 480, 600, AM, [("PELIGRO", .5, .72, "t", 100, NE), ("RADIACIÓN", .5, .86, "t", 70, NE)], .5, NE, (.5, .36, .24, NE))
cartel("brillas", 560, 420, "#e9dfc4", [("SI BRILLAS", .5, .32, "t", 78, RO), ("NO PASAS", .5, .66, "t", 88, RO)], .55, RO)
cartel("setas", 420, 540, "#d9c79a", [("AVISO", .5, .16, "t", 84, RO), ("si la seta", .5, .40, "n", 54, NE), ("mide más", .5, .54, "n", 54, NE), ("que tú,", .5, .68, "n", 54, NE), ("no es cena", .5, .84, "n", 54, NE)], .5)
cartel("dias", 520, 420, "#f1ecdc", [("DÍAS SIN", .5, .2, "t", 72, NE), ("MUTANTES", .5, .4, "t", 72, NE), ("0", .5, .74, "t", 170, RO)], .45, NE)
cartel("bienvenido", 900, 300, "#2f6a48", [("BIENVENIDO", .5, .38, "t", 150, "#fff3cf"), ("límpiate los pies y la conciencia", .5, .77, "n", 46, "#ffe39a")], .3, "#fff3cf")
cartel("siete", 700, 700, "#59636a", [("7", .5, .52, "t", 640, AM)], .5)
cartel("placa", 900, 300, "#efe4c8", [], .16, "#4a3a2c")
cartel("yodo", 300, 300, "#f4efe2", [("YODO", .5, .34, "t", 96, RO), ("1 al día", .5, .68, "n", 52, NE)], .4, RO)
# esfera del medidor
im = Image.new("RGB", (800, 800), "#efe6cc"); d = ImageDraw.Draw(im)
for i, c in enumerate(("#4f9a3c", "#4f9a3c", "#e8b21a", "#e8b21a", "#d8461e", "#b01c14")): d.arc((90, 130, 710, 750), 200 + i * 23.4, 200 + (i + 1) * 23.4, c, 74)
for i in range(13): a = math.radians(200 + i * 11.7); d.line([(400 + 330 * math.cos(a), 440 + 330 * math.sin(a)), (400 + 262 * math.cos(a), 440 + 262 * math.sin(a))], NE, 10)
trebol(d, 400, 600, 84, NE); gasta(im, .3).save(f"{SAL}/esfera.png")
# chapa de la puerta: disco pintado con el trébol, letras en arco, golpes y óxido
n = 2048; im = Image.new("RGB", (n, n), "#3f7c78"); d = ImageDraw.Draw(im); c = n / 2
d.ellipse((c - 640, c - 640, c + 640, c + 640), "#2f625f"); trebol(d, c, c + 10, 560, AM)
txt = "ZONA LIMPIA  ·  NO LAMER LA PUERTA  ·  "; f = F("t", 118); tot = sum(d.textlength(q, f) for q in txt); a = -math.pi * .94
for q in txt:
    w = d.textlength(q, f); da = w / tot * 2 * math.pi; a += da / 2; t = Image.new("L", (240, 240)); ImageDraw.Draw(t).text((120, 120), q, 255, f, "mm"); t = t.rotate(-math.degrees(a) - 90, Image.BICUBIC); R = 800; im.paste(Image.new("RGB", (240, 240), "#e9dfc4"), (int(c + R * math.cos(a) - 120), int(c + R * math.sin(a) - 120)), t); a += da / 2
A = np.asarray(im, float); m = np.clip((fbm(n, n, 7, 8) - .63) * 14, 0, 1)[..., None]; A = A * (1 - m) + (np.array([112, 60, 32]) * (.7 + .6 * fbm(n, n, 20, 4)[..., None])) * m; m = np.clip((fbm(n, n, 14, 6) - .68) * 20, 0, 1)[..., None]; A = A * (1 - m) + np.array([150, 150, 146]) * m
gasta(Image.fromarray(np.clip(A, 0, 255).astype("uint8")), .45, False).save(f"{SAL}/puerta.png")
# cielo tóxico
w, h = 1600, 1600; Y = np.linspace(0, 1, h)[:, None]; n1 = fbm(w, h, 3, 7, (.8, 2.6)); n2 = fbm(w, h, 5, 6, (.7, 3))
lerp = lambda a, b, k: np.array(a) * (1 - k[..., None]) + np.array(b) * k[..., None]
k = np.clip(np.repeat(Y, w, 1) * 1.15 + (n1 - .5) * .5, 0, 1); S_ = np.where((k < .55)[..., None], lerp((38, 44, 60), (150, 92, 58), np.clip(k / .55, 0, 1)), lerp((150, 92, 58), (255, 196, 92), np.clip((k - .55) / .45, 0, 1)))
q = np.clip((n2 - .5) * 5, 0, 1) * (1 - Y * .5); S_ = lerp((0, 0, 0), (1, 1, 1), np.zeros((h, w))) * 0 + S_ * (1 - q[..., None] * .55) + np.array([74, 62, 60]) * q[..., None] * .55
v = np.clip((fbm(w, h, 2, 4, (1, 3)) - .5) * 4, 0, 1) * np.clip(1 - abs(Y - .7) * 3, 0, 1); S_ = S_ + np.array([-20, 70, -10]) * v[..., None]
Image.fromarray(np.clip(S_, 0, 255).astype("uint8")).save(f"{SAL}/cielo.png"); print("listo", os.listdir(SAL))
