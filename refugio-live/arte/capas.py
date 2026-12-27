# Pasa las fotos del búnker a .webp para la página: python capas.py <carpeta de los png> <web/nuclear/arte> [ancho]
import sys, glob, os
from PIL import Image
de, a = sys.argv[1:3]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
for f in sorted(glob.glob(de + "/*.png")):
    n = os.path.basename(f)[:-4]; i = Image.open(f).convert("RGBA"); prof = n.endswith("_prof"); T = (1200, 2040) if prof else (W, W * 2040 // 1200)
    if i.size != T: i = i.resize(T, Image.NEAREST if prof else Image.LANCZOS)
    if i.getchannel("A").getextrema()[0] == 255: i = i.convert("RGB")
    i.save(f"{a}/{n}.webp", **(dict(lossless=True, exact=True, method=4) if prof else dict(quality=90, method=5))); print(n, i.mode, os.path.getsize(f"{a}/{n}.webp") // 1024, "KB")
