"""python cielos.py <salida>: los demás cielos (amanecer, dia, tarde, nublado y nochegris), con el mismo encuadre que cielo.png"""
import sys, os
import numpy as np
from PIL import Image
SAL = sys.argv[1]; W, H = 1400, 2180; X, Y = np.meshgrid(np.arange(W), np.arange(H)); os.makedirs(SAL, exist_ok=True)


def fbm(rng, base=4, oct_=6, est=(1, 1)):
    A = np.zeros((H, W)); amp = 1; tot = 0
    for o in range(oct_):
        n = base * 2 ** o; gx, gy = max(2, int(n * W / H * est[0])) + 1, max(2, int(n * est[1])) + 1
        A += amp * np.asarray(Image.fromarray((rng.random((gy, gx)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC), float) / 255; tot += amp; amp *= .55
    return A / tot


def cielo(nombre, tramos, sol, nubes, humo, semilla):
    """tramos: [(altura 0..1, color)]; sol: (x, y, radio, color, halo); nubes: (cantidad, luz, sombra); humo: color de las columnas"""
    rng = np.random.default_rng(semilla); y = np.linspace(0, 1, H); a = np.stack([np.interp(y, [t[0] for t in tramos], [t[1][c] for t in tramos]) for c in range(3)], 1)[:, None, :] * np.ones((1, W, 1))
    if sol: sx, sy, r, col, ha = sol; d = np.hypot(X - sx, Y - sy); a += (np.exp(-d / 330) * .55 + np.exp(-d / 90) * .8)[..., None] * np.array(ha); m = np.clip((r - d) / 3, 0, 1)[..., None]; a = a * (1 - m) + np.array(col) * m
    k, lu, so = nubes; n = fbm(rng, 5, 7, (1, 3.2)); b = np.clip((n - (.60 - k * .26)) * 6, 0, 1) * np.clip(1 - (Y - 470) / 190, 0, 1); arr = np.clip((n - np.roll(n, 26, 0)) * 9 + .5, 0, 1)[..., None]; a = a * (1 - b[..., None] * .92) + (np.array(lu) * arr + np.array(so) * (1 - arr)) * b[..., None] * .92
    q = np.zeros((H, W))
    for cx, an, dr, f in ((215, 30, 190, .6), (900, 40, 260, .55), (1180, 26, 160, .45)): t = np.clip((560 - Y) / 560, 0, 1); xc = cx + dr * t ** 1.5 + 26 * np.sin(t * 9 + cx); q = np.maximum(q, f * np.exp(-((X - xc) / (an + 120 * t)) ** 2) * (1 - t * .8) * (Y < 575))
    q = np.clip(q * (.3 + 1.2 * fbm(rng, 14, 6)), 0, .8)[..., None]; a = a * (1 - q) + np.array(humo) * q; a += (rng.random((H, W, 1)) - .5) * 3
    Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f"{SAL}/cielo_{nombre}.png")


cielo("amanecer", [(0, (74, 86, 160)), (.12, (150, 122, 186)), (.20, (244, 156, 168)), (.27, (255, 206, 150)), (1, (255, 190, 140))], (300, 545, 66, (255, 250, 214), (190, 120, 60)), (.62, (255, 214, 200), (170, 116, 170)), (120, 86, 120), 3)
cielo("dia", [(0, (44, 118, 214)), (.14, (92, 168, 238)), (.24, (172, 216, 246)), (.30, (214, 232, 240)), (1, (200, 220, 230))], (980, 170, 58, (255, 253, 232), (110, 96, 56)), (.58, (255, 255, 255), (170, 194, 224)), (128, 136, 150), 5)
cielo("tarde", [(0, (40, 34, 92)), (.10, (104, 52, 124)), (.18, (214, 84, 92)), (.25, (255, 150, 66)), (.30, (255, 204, 108)), (1, (230, 130, 70))], (850, 540, 84, (255, 236, 170), (200, 90, 30)), (.66, (255, 150, 96), (96, 48, 100)), (70, 40, 66), 8)
cielo("nublado", [(0, (112, 126, 148)), (.18, (150, 164, 184)), (.30, (190, 200, 212)), (1, (180, 190, 204))], None, (1.0, (206, 214, 226), (112, 124, 146)), (110, 116, 130), 11)
cielo("nochegris", [(0, (10, 14, 30)), (.16, (24, 32, 58)), (.26, (62, 62, 88)), (.30, (104, 84, 92)), (1, (70, 60, 74))], None, (1.0, (58, 70, 104), (16, 20, 40)), (16, 16, 28), 13)
