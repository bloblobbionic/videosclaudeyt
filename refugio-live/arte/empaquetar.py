# python arte/empaquetar.py <capas> <web/arte>: capas PNG -> un atlas (recortes sin aire) y los planos del decorado en WebP
import sys, json, glob, os
from PIL import Image
S, O = sys.argv[1:3]; o = lambda n: Image.open(f"{S}/{n}.png").convert("RGBA")
o("lejos").convert("RGB").save(f"{O}/lejos.webp", quality=88, method=6)
M = json.load(open(f"{S}/medidas.json")); o("medio").save(f"{O}/medio.webp", quality=90, method=6)
for n in ("frente", "cerca"): p = o(n); b = p.getbbox(); p.crop(b).save(f"{O}/{n}.webp", quality=90, method=6); M[n] = [b[0] - 160, b[1] - 100]      # sitio en el cuadro (las capas llevan margen)
p = o("puerta"); p.crop(p.getbbox()).save(f"{O}/puerta.webp", quality=90); M["puertaImg"] = p.getbbox()
TAM = {"g": (330, 420), "z": (330, 420), "s": (330, 420), "p": (420, 450), "t": (900, 560), "e": (900, 560)}; L = []
for f in glob.glob(f"{S}/*.png"):
    n = os.path.basename(f)[:-4]
    if n in ("lejos", "medio", "frente", "cerca", "puerta"): continue
    im = o(n).resize(TAM[n[0]], Image.LANCZOS); b = im.getbbox(); L.append((n, im.crop(b), b, im.size))
L.sort(key=lambda a: (-a[1].height, a[0])); AN = 4096; x = y = alto = 0; fr = {}; pos = []
for n, im, b, t in L:
    if x + im.width > AN: x = 0; y += alto + 2; alto = 0
    fr[n] = [x, y, im.width, im.height, b[0], b[1], *t]; pos.append((im, x, y)); x += im.width + 2; alto = max(alto, im.height)
A = Image.new("RGBA", (AN, y + alto))
for im, x, y in pos: A.paste(im, (x, y))
A.save(f"{O}/atlas.webp", quality=88, method=6); json.dump({"m": M, "f": fr}, open(f"{O}/arte.json", "w"), separators=(",", ":")); print(A.size, len(L), "recortes")
