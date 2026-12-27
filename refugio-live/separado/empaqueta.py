"""Hace el ZIP del barco pirata suelto: mismo programa, con su nombre, su puerto y solo su juego.
   python separado/empaqueta.py salida.zip"""
import json, sys, zipfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent; S = R / "separado"; NOMBRE = "Barco Pirata 24"; CARPETA = "Barco-Pirata-24"
crlf = lambda t: t.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"); cfg = json.loads((R / "config.json").read_text("utf-8-sig"))
cfg = {"nombre": NOMBRE, "juegos": ["pirata"], "tema": "pirata", **{k: v for k, v in cfg.items() if k not in ("nombre", "juegos", "tema", "expres")}, "usuario_tiktok": "@TU_CUENTA", "puerto": 8064}
A = {"config.json": json.dumps(cfg, ensure_ascii=False, indent=2).encode(), "LEEME.txt": crlf((S / "LEEME.txt").read_text("utf-8")), "traer.py": (S / "traer.py").read_bytes()}
for f in ("refugio.py", "voz.py", "lector.py", "juego.py", "cerebro.py", "probar.py", "comprobar.py", "frases.json", "frases-nuclear.json", "frases-pirata.json", "filtro.txt", "requisitos.txt"): A[f] = (R / f).read_bytes()
for f in ("demo.bat", "iniciar.bat", "iniciar-con-ventana.bat", "instalar.bat"): A[f] = crlf((R / f).read_bytes().decode("ascii").replace("Refugio 24", NOMBRE))
a = b'if not exist voces mkdir voces\r\n'; assert A["instalar.bat"].count(a) == 1; A["instalar.bat"] = A["instalar.bat"].replace(a, a + b'"%PY%" traer.py\r\n').replace(b"Voces (unos 550 MB, puede tardar unos minutos)", b"Voces (si ya tienes el Refugio 24, no se descargan otra vez)")
for d in ("web", "ruedas"): A.update({f.relative_to(R).as_posix(): f.read_bytes() for f in sorted((R / d).rglob("*")) if f.is_file() and "__pycache__" not in f.parts})
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for n, b in A.items(): z.writestr(f"{CARPETA}/{n}", b)
print(sys.argv[1], len(A), "archivos,", round(Path(sys.argv[1]).stat().st_size / 1e6, 1), "MB")
