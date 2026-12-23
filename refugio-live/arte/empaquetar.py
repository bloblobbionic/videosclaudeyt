# python arte/empaquetar.py <capas> <web/arte>: capas PNG -> un atlas y fondos WebP
import sys, json, glob, os
from PIL import Image
S, O = sys.argv[1:3]; o = lambda n: Image.open(f"{S}/{n}.png").convert("RGBA")
o("fondo").convert("RGB").save(f"{O}/fondo.webp", quality=90, method=6)
o("frente").save(f"{O}/frente.webp", quality=92, method=6)
M = json.load(open(f"{S}/medidas.json")); p = o("puerta"); p.crop(p.getbbox()).save(f"{O}/puerta.webp", quality=90); M["puertaImg"] = p.getbbox()
A = Image.new("RGBA", (1980, 3840)); fr = {}; x = y = 0
def pon(n, w, h):
    global x, y
    if x + w > A.width: x = 0; y += h
    A.paste(o(n).resize((w, h), Image.LANCZOS), (x, y)); fr[n] = [x, y, w, h]; x += w
for i in range(12):
    for k in "nch": pon(f"g{i}{k}", 330, 420)
for i in range(3):
    for k in "ab": pon(f"z{i}{k}", 330, 420)
x = 0; y += 420
for k in "nchisx": pon("p" + k, 420, 450)
A.crop((0, 0, 1980, y + 450)).save(f"{O}/atlas.webp", quality=90, method=6)
json.dump({"m": M, "f": fr}, open(f"{O}/arte.json", "w"), separators=(",", ":"))
