"""python fuego.py <web/arte>: llama en bucle (32 cuadros de 128x192) dibujada con ruido"""
import sys, numpy as np
from PIL import Image
rng = np.random.default_rng(11); W, H, N = 128, 192, 32


def tesela(n, m, w, h):      # ruido suave que casa por los bordes de arriba y abajo
    a = rng.random((m, n + 4)); a = np.vstack([a[-3:], a, a[:3]]); im = np.asarray(Image.fromarray((a * 255).astype("uint8")).resize((int(w * (n + 4) / n), round(h * (m + 6) / m)), Image.BICUBIC), float) / 255; y = round(h * 3 / m); return im[y:y + h, :w]


A = tesela(5, 6, W, H * 2) * .5 + tesela(9, 12, W, H * 2) * .3 + tesela(18, 24, W, H * 2) * .2; B = tesela(4, 4, W, H * 2) * .6 + tesela(10, 10, W, H * 2) * .4
hoja = Image.new("RGBA", (W * 8, H * 4)); X, Y = np.meshgrid(np.linspace(-1, 1, W), np.linspace(0, 1, H)[::-1])      # Y: 0 abajo, 1 arriba
for f in range(N):
    q = f / N; a = np.roll(A, -int(q * H * 2) * 1, 0)[:H]; b = np.roll(B, -int(q * H * 2) * 1, 0)[:H]; dx = (b - .5) * 1.25 * Y ** .7
    an = .62 * (1 - Y) ** .62 * np.clip(Y * 9 + .55, 0, 1); d = 1 - np.abs(X + dx) / np.maximum(an, .02); i = np.clip(d * 1.25 + (a - .5) * 1.9 * (.35 + Y) - Y * .32, 0, 1.35) * np.clip((1 - Y) * 5, 0, 1) * np.clip((1 - np.abs(X)) * 6, 0, 1)
    P = [0, .18, .42, .7, 1, 1.35]; C = np.array([[60, 6, 0], [190, 36, 6], [255, 108, 14], [255, 186, 50], [255, 236, 150], [255, 250, 226]], float)
    rgb = np.stack([np.interp(i, P, C[:, k]) for k in range(3)], 2); al = np.clip(i * 1.9, 0, 1) ** 1.15 * 255
    hoja.paste(Image.fromarray(np.dstack([rgb, al]).astype("uint8"), "RGBA"), (f % 8 * W, f // 8 * H))
hoja.save(f"{sys.argv[1]}/fuego.webp", quality=82, method=6)
