"""python pintura.py <salida> <titulo.ttf> <texto.ttf>: carteles, rayas de peligro y cielo (imágenes que usa el decorado)"""
import sys, os, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SAL, FT, FN = sys.argv[1:4]; os.makedirs(SAL, exist_ok=True); rng = np.random.default_rng(4)
F = lambda n, t: ImageFont.truetype(FT if n == "t" else FN, t)


def fbm(w, h, base=4, oct_=6, est=(1, 1)):
    A = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct_):
        n = base * 2 ** o; gx, gy = max(2, int(n * w / max(w, h) * est[0])) + 1, max(2, int(n * h / max(w, h) * est[1])) + 1
        A += amp * np.asarray(Image.fromarray((rng.random((gy, gx)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255; tot += amp; amp *= .55
    return A / tot


def gasta(im, k=.5, borde=True):      # suciedad, desconchones y bordes oscuros
    w, h = im.size; a = np.asarray(im.convert("RGB"), float); n = fbm(w, h, 5, 7); m = np.clip((n - .53) * 9, 0, 1)[..., None] * k; a = a * (1 - m) + np.array([58, 42, 30]) * m
    v = fbm(w, h, 3, 5, (4, .4)); a *= (1 - np.clip((v - .52) * 4, 0, .55) * k)[..., None]
    if borde: X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); a *= (1 - .45 * np.clip(np.maximum(abs(X), abs(Y)) - .82, 0, 1) / .18)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def cartel(nombre, w, h, fondo, lineas, k=.45, marco=None):
    im = Image.new("RGB", (w, h), fondo); d = ImageDraw.Draw(im)
    if marco: d.rounded_rectangle((14, 14, w - 14, h - 14), 18, outline=marco, width=9)
    for t, x, y, f, tam, c in lineas:
        q = F(f, tam)
        while d.textlength(t, q) > w - 50: tam -= 2; q = F(f, tam)
        d.text((x * w, y * h), t, c, q, "mm")
    gasta(im, k).save(f"{SAL}/{nombre}.png")


def rayas(n, w, h):
    im = Image.new("RGB", (w * 2, h * 2), "#e2a818"); d = ImageDraw.Draw(im); q = 120
    for i in range(-h * 2, w * 2 + h * 2, q): d.polygon([(i, h * 2), (i + q / 2, h * 2), (i + q / 2 + h * 2, 0), (i + h * 2, 0)], "#17151a")
    im = im.resize((w, h), Image.LANCZOS); a = np.asarray(im, float); m = np.clip((fbm(w, h, 7, 7) - .55) * 14, 0, 1)[..., None]; a = a * (1 - m) + np.array([74, 58, 52]) * m; gasta(Image.fromarray(a.astype("uint8")), .5, False).save(f"{SAL}/{n}.png")


cartel("portero", 768, 230, "#c99545", [("PORTERO", .5, .52, "t", 170, "#2b1a14")], .4)
cartel("muerdas", 640, 360, "#e7dcc0", [("NO", .5, .28, "t", 130, "#b3201c"), ("MUERDAS", .5, .68, "t", 130, "#b3201c")], .55, "#b3201c")
cartel("cocinero", 420, 560, "#e6d3a0", [("SE BUSCA", .5, .16, "t", 82, "#33241c"), ("COCINERO", .5, .33, "t", 70, "#b3301c"), ("que no", .5, .56, "n", 50, "#33241c"), ("se coma", .5, .68, "n", 50, "#33241c"), ("a nadie", .5, .80, "n", 50, "#33241c")], .55)
cartel("gemir", 420, 420, "#f0c22c", [("PROHIBIDO", .5, .33, "t", 76, "#1b1512"), ("GEMIR", .5, .62, "t", 116, "#1b1512")], .5, "#1b1512")
cartel("menu", 420, 560, "#23372f", [("MENÚ", .5, .15, "t", 92, "#ffd98a"), ("1.º lata", .5, .38, "n", 54, "#f4ecd8"), ("2.º otra lata", .5, .54, "n", 54, "#f4ecd8"), ("postre: lata", .5, .70, "n", 54, "#f4ecd8"), ("(vacía)", .5, .84, "n", 44, "#ff9c7a")], .35, "#8a5a34")
cartel("wifi", 560, 300, "#d8d4c8", [("NO HAY WIFI", .5, .36, "t", 86, "#2a4a78"), ("hablad entre vosotros", .5, .70, "n", 44, "#2a2a30")], .55, "#2a4a78")
cartel("oyen", 900, 300, "#8c8a90", [("SILENCIO: OYEN", .5, .5, "t", 118, "#c22a20")], .75)
rayas("raya_h", 1024, 128); rayas("raya_v", 128, 1024)

# cielo: noche fría arriba, resplandor de incendios abajo, luna, nubes y columnas de humo. Mismo encuadre que las capas (1400x2180)
W, H = 1400, 2180; y = np.linspace(0, 1, H)[:, None]; P = [(0, (5, 9, 26)), (.10, (9, 17, 42)), (.19, (22, 32, 62)), (.235, (70, 48, 66)), (.262, (176, 84, 52)), (.30, (240, 140, 66)), (1, (150, 80, 50))]
a = np.stack([np.interp(y[:, 0], [p[0] for p in P], [p[1][c] for p in P]) for c in range(3)], 1)[:, None, :] * np.ones((1, W, 1)); X, Y = np.meshgrid(np.arange(W), np.arange(H))
for _ in range(420):
    sx, sy = rng.integers(0, W), int(rng.integers(0, 420)); b = rng.random() ** 3 * 200 * (1 - sy / 460); a[sy:sy + 2, sx:sx + 2] += b
lx, ly = 395, 300; r = np.hypot(X - lx, Y - ly); a += np.exp(-r / 150)[..., None] * np.array([70, 96, 120]) + np.exp(-r / 45)[..., None] * np.array([80, 90, 90])
n = fbm(W, H, 5, 7, (1, 3.4)); nb = np.clip((n - .47) * 5, 0, 1) * np.clip(1 - (Y - 380) / 200, 0, 1); lz = np.exp(-r / 230)[..., None] * np.array([120, 140, 160]) + np.clip((Y - 200) / 330, 0, 1)[..., None] * np.array([120, 58, 36]) + np.array([16, 20, 38]); a = a * (1 - nb[..., None] * .72) + lz * nb[..., None] * .72
m = np.clip((86 - r) / 2.2, 0, 1)[..., None]; cr = fbm(W, H, 40, 4)[..., None]; a = a * (1 - m) + np.array([250, 240, 214]) * (.72 + .5 * cr) * m
hum = np.zeros((H, W))
for cx, an, dr, f in ((215, 34, 190, .8), (900, 46, 260, .7), (1180, 28, 160, .6), (560, 24, 120, .5)):
    t = np.clip((560 - Y) / 560, 0, 1); xc = cx + dr * t ** 1.5 + 26 * np.sin(t * 9 + cx); hum = np.maximum(hum, f * np.exp(-((X - xc) / (an + 120 * t)) ** 2) * (1 - t * .75) * (Y < 575))
q = np.clip(hum * (.35 + 1.3 * fbm(W, H, 14, 6)), 0, .93)[..., None]; cal = np.clip((Y - 260) / 320, 0, 1)[..., None]; a = a * (1 - q) + (np.array([14, 15, 25]) + cal * np.array([96, 42, 24])) * q
Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f"{SAL}/cielo.png")
