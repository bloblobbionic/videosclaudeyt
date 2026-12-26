"""python arte/empaquetar.py <personajes> <decorado> <pinturas> <web/arte>
Piezas de los personajes -> un atlas; capas del decorado y luces sueltas -> WebP. arte.json dice dónde está cada cosa"""
import sys, json, glob, os
import numpy as np
from PIL import Image, ImageFilter
from concurrent.futures import ThreadPoolExecutor
SP, SD, PIN, O = sys.argv[1:5]; MX, MY, MW, MH = 160, 100, 1400, 2180; abre = lambda f: Image.open(f).convert("RGBA")
M = json.load(open(f"{SD}/medidas.json"))
for f in glob.glob(f"{O}/*.webp"):
    if not f.endswith("fuego.webp"): os.remove(f)


def capa(n, tam=(MW, MH)):
    im = abre(f"{SD}/{n}.png"); im = im if im.size == tam else im.resize(tam, Image.LANCZOS)
    for f in glob.glob(f"{SD}/parche-{n}-*.png"):      # trozos repetidos, con el borde difuminado
        x0, y0, x1, y1 = map(int, os.path.basename(f)[:-4].split("-")[2:]); m = Image.new("L", tam); m.paste(255, (x0 + 8, y0 + 8, x1 - 8, y1 - 8)); im = Image.composite(abre(f), im, m.filter(ImageFilter.GaussianBlur(3)))
    return im
HILOS = ThreadPoolExecutor(4); PEND = []
def guarda(im, n, q=88): PEND.append(HILOS.submit(im.save, f"{O}/{n}.webp", quality=q, method=0 if os.environ.get("RAPIDO") else 5))      # RAPIDO=1 para pruebas


cielo = abre(f"{PIN}/cielo.png"); cielo.alpha_composite(capa("lejos")); guarda(cielo.convert("RGB"), "lejos", 86); guarda(capa("medio"), "medio", 88)
for n in ("frente", "cerca", "puerta"):
    p = capa(n)
    if n == "cerca": p = p.filter(ImageFilter.GaussianBlur(2.2))
    b = p.getbbox(); guarda(p.crop(b), n, 88); M["puertaImg" if n == "puerta" else n] = [b[0] - MX, b[1] - MY]
luces = {}; TINTE = dict(rojo=(.80, .20, .15), verde=(.45, .85, .62))      # más color y menos blanco
for f in sorted(glob.glob(f"{SD}/*_*.png")):      # luz que se suma: el brillo pasa a transparencia, así no hace falta ningún modo de fusión
    n = os.path.basename(f)[:-4]; e = .6 if n.startswith("medio") else 1; t = (int(MW * e), int(MH * e)); a = np.asarray(abre(f).resize(t, Image.LANCZOS), float) / 255; rgb = np.clip(a[..., :3] * a[..., 3:] - .012, 0, 1) * np.array(TINTE.get(n.split('_')[1], (1, 1, 1))); al = rgb.max(2); c = np.where(al[..., None] > 0, rgb / np.maximum(al, .004)[..., None], 0)
    im = Image.fromarray((np.dstack([c, al]) * 255).astype("uint8"), "RGBA"); b = Image.fromarray(((al > .02) * 255).astype("uint8")).getbbox()
    if b: guarda(im.crop(b), n, 80); luces[n] = [round(v / e, 1) for v in (b[0] - MX * e, b[1] - MY * e, b[2] - b[0], b[3] - b[1])]
fr = {}; L = []; piv = {}; lee = lambda n: np.asarray(abre(f"{SP}/{n}.png"), float)


def mete(n, a, q=6):
    v = a[..., :3] / 255; a = np.dstack([255 * (1 - (1 - np.clip(v, 0, 1)) ** 1.28), a[..., 3]])      # un punto más de luz: son lo que hay que mirar
    a = np.clip(a, 0, 255).astype("uint8"); im = Image.fromarray(a, "RGBA"); b = Image.fromarray(((a[..., 3] > q) * 255).astype("uint8")).getbbox()
    if b: L.append((n, im.crop(b), b[0] - im.width / 2, b[1] - im.height * .955))


for f in sorted(glob.glob(f"{SP}/piv_*.json")):
    q = os.path.basename(f)[4:-5]; piv[q] = json.load(open(f)); base = None
    for k in ("brazoB", "piernaB", "piernaF", "brazoF", "brazoFn", "brazoFp", "brazoFm", "brazoFt", "escudo", "cab"):
        if os.path.exists(f"{SP}/{q}_{k}.png"):
            a = lee(f"{q}_{k}").copy()
            if k.startswith("pierna"): y0, y1 = piv[q]["l" + k[-1]][1] - 22, piv[q]["l" + k[-1]][1] + 34; y = np.arange(a.shape[0]) - a.shape[0] * .955; a[..., :3] *= np.interp(y, [y0, y1], [.38, 1])[:, None, None]
            mete(f"{q}_{k}", a)
    if os.path.exists(f"{SP}/{q}_torso.png"): a, b = lee(f"{q}_torso"), lee(f"{q}_torsoS"); a[..., :3] = a[..., :3] * .45 + b[..., :3] * .55; mete(f"{q}_torso", a)
    if os.path.exists(f"{SP}/{q}_n.png"):
        base = lee(f"{q}_n"); mete(f"{q}_n", base)
        for g in sorted(glob.glob(f"{SP}/{q}_?.png")):      # de las demás caras, solo lo que cambia
            k = g[-5]
            if k == "n": continue
            a = lee(f"{q}_{k}"); d = (np.abs(a[60:360] - base[60:360]).max(2) > 22).astype("uint8") * 255; d = Image.fromarray(d).filter(ImageFilter.MedianFilter(5)); b = d.getbbox()
            if not b: continue
            e = Image.new("L", (a.shape[1], a.shape[0])); e.paste(d, (0, 60)); d = e; m = d.filter(ImageFilter.GaussianBlur(7)).point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.GaussianBlur(4)); a = a.copy(); a[..., 3] *= np.clip(np.asarray(m, float) / 200, 0, 1); mete(f"{q}_{k}", a)
for f in glob.glob(f"{SP}/[te][01].png"): mete(os.path.basename(f)[:-4], np.asarray(abre(f), float))
L.sort(key=lambda a: (-a[1].height, a[0])); AN = 4096; x = y = alto = 0; pos = []
for n, im, dx, dy in L:
    if x + im.width > AN: x = 0; y += alto + 2; alto = 0
    fr[n] = [x, y, im.width, im.height, round(dx, 1), round(dy, 1)]; pos.append((im, x, y)); x += im.width + 2; alto = max(alto, im.height)
A = Image.new("RGBA", (AN, y + alto))
for im, x, y in pos: A.paste(im, (x, y))
guarda(A, "atlas", 90); [p.result() for p in PEND]; json.dump(dict(m=M, f=fr, piv=piv, luz=luces), open(f"{O}/arte.json", "w"), separators=(",", ":")); print(A.size, len(L), "recortes", {n: os.path.getsize(f"{O}/{n}") // 1024 for n in sorted(os.listdir(O))})
