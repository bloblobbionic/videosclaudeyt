"""python arte/empaquetar_ambientes.py <capas por ambiente> <cielos> <capas de noche> <web/arte>: los demás decorados -> amb/*.webp
<capas por ambiente>/dia, dorado, nieve y nievedia tienen medio, frente, puerta y lejos; los cielos salen de cielos.py. Se recortan igual que los de noche, así encajan en el mismo sitio"""
import sys, json, os
from PIL import Image
A, C, N, O = sys.argv[1:5]; T = (1400, 2180); M = json.load(open(f"{O}/arte.json"))["m"]; os.makedirs(f"{O}/amb", exist_ok=True)
def abre(f): im = Image.open(f).convert("RGBA"); return im if im.size == T else im.resize(T, Image.LANCZOS)
def guarda(im, n, q=86): im.save(f"{O}/amb/{n}.webp", quality=q, method=5)
for a in ("dia", "dorado", "nieve", "nievedia"):
    guarda(abre(f"{A}/{a}/medio.png"), "muro_" + a)
    for n, k in (("frente", "frente"), ("puerta", "puertaImg")): w, h = Image.open(f"{O}/{n}.webp").size; x, y = M[k][0] + 160, M[k][1] + 100; guarda(abre(f"{A}/{a}/{n}.png").crop((x, y, x + w, y + h)), f"{n}_{a}")
for n, c, a in (("amanecer", "amanecer", "dorado"), ("dia", "dia", "dia"), ("tarde", "tarde", "dorado"), ("gris", "nublado", "dia"), ("nievedia", "nublado", "nievedia"), ("lluvia", "nochegris", ""), ("nieve", "nochegris", "nieve")): b = abre(f"{C}/cielo_{c}.png"); b.alpha_composite(abre(f"{A}/{a}/lejos.png" if a else f"{N}/lejos.png")); guarda(b.convert("RGB"), "cielo_" + n, 84)
print({n: os.path.getsize(f"{O}/amb/{n}") // 1024 for n in sorted(os.listdir(f"{O}/amb"))})
