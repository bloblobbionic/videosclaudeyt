"""Demo en un solo archivo HTML, sin programa ni TikTok.   python arte/pagina.py salida.html"""
import base64, re, sys
from pathlib import Path
W = Path(__file__).resolve().parent.parent / "web"; b = lambda f: base64.b64encode((W / f).read_bytes()).decode()
css = re.sub(r"url\((\w+\.woff2)\)", lambda m: f"url(data:font/woff2;base64,{b(m[1])})", (W / "estilo.css").read_text("utf-8")); h = (W / "index.html").read_text("utf-8")
son = "{" + ",".join(f'"{f.stem}":"{b("son/" + f.name)}"' for f in sorted((W / "son").glob("*.mp3"))) + "}"; js = (W / "juego.js").read_text("utf-8").replace("</script", "<\\/script")
h = h.replace("<!doctype html>", "<!DOCTYPE html>").replace("</title>", '</title><meta name="claude:search" content="Playable demo of an interactive vertical live stream: a 3D girl and boy push a wall against each other. Buttons simulate comments and gifts, which fly in as balls and add hits and combos until one side wins the round. Pink and sky blue; tug of war, team battle, girl versus boy.">').replace('<link rel="stylesheet" href="estilo.css">', f"<style>{css}</style>").replace('<script type="module" src="juego.js"></script>', f'<script>window.DEMO=true;window.MUNECOS="{b("munecos.bin")}";window.SONIDOS={son}</script><script type="module">{js}</script>')
Path(sys.argv[1]).write_text(h, "utf-8"); print(round(len(h) / 1e6, 1), "MB")
