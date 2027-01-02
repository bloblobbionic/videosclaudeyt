"""Hace el ZIP para Windows.   python arte/empaqueta.py salida.zip"""
import sys, zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; crlf = lambda b: b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
A = {f: (R / f).read_bytes() for f in ("directo.py", "lector.py", "probar.py", "comprobar.py", "config.json", "requisitos.txt")} | {f: crlf((R / f).read_bytes()) for f in ("instalar.bat", "iniciar.bat", "demo.bat", "LEEME.txt")}
for d in ("web", "ruedas"): A.update({f.relative_to(R).as_posix(): f.read_bytes() for f in sorted((R / d).rglob("*")) if f.is_file()})
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for n, b in A.items(): z.writestr("Chica-vs-Chico/" + n, b)
print(len(A), "archivos,", round(Path(sys.argv[1]).stat().st_size / 1e6, 1), "MB")
