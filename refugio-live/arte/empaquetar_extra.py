"""python arte/empaquetar_extra.py <trastos> <salas> <web/arte>: trastos -> extra.webp; habitaciones -> salas/*.webp; extra.json dice dónde está cada cosa"""
import sys, json, glob, os
import numpy as np
from PIL import Image
ST, SS, O = sys.argv[1:4]; MX, MY = 160, 100; L = []; fr = {}; salas = {}; os.makedirs(f"{O}/salas", exist_ok=True)
for f in sorted(glob.glob(f"{ST}/*.png")):
    a = np.asarray(Image.open(f).convert("RGBA"), float); a = np.dstack([255 * (1 - (1 - a[..., :3] / 255) ** 1.28), a[..., 3]]).clip(0, 255).astype("uint8"); im = Image.fromarray(a, "RGBA"); b = Image.fromarray(((a[..., 3] > 6) * 255).astype("uint8")).getbbox(); n = os.path.basename(f)[:-4]
    L.append((n, im.crop(b), round(b[0] - im.width / 2, 1), round(b[1] - (im.height - .12 * 243.5), 1)))
L.sort(key=lambda q: -q[1].height); AN = 2048; x = y = alto = 0; pos = []
for n, im, dx, dy in L:
    if x + im.width > AN: x = 0; y += alto + 2; alto = 0
    fr[n] = [x, y, im.width, im.height, dx, dy]; pos.append((im, x, y)); x += im.width + 2; alto = max(alto, im.height)
A = Image.new("RGBA", (AN, y + alto)); [A.paste(im, (x, y)) for im, x, y in pos]; A.save(f"{O}/extra.webp", quality=88, method=5)
for f in sorted(glob.glob(f"{SS}/[a-z]*.png")):
    n = os.path.basename(f)[:-4]
    if n.endswith("_d"): continue
    Image.open(f).convert("RGB").save(f"{O}/salas/{n}.webp", quality=84, method=5); salas[n] = None
    if os.path.exists(d := f"{SS}/{n}_d.png"): im = Image.open(d).convert("RGBA"); b = im.getbbox(); im.crop(b).save(f"{O}/salas/{n}_d.webp", quality=86, method=5); k = im.width / 1400; salas[n] = [round(b[0] / k - MX), round(b[1] / k - MY)]
json.dump(dict(f=fr, salas=salas), open(f"{O}/extra.json", "w"), separators=(",", ":")); print(A.size, {n: os.path.getsize(f"{O}/{n}") // 1024 for n in ("extra.webp", *("salas/" + q for q in sorted(os.listdir(f"{O}/salas"))))})
