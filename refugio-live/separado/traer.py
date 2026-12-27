"""Instalación aparte: busca el Refugio 24 que ya tengas en el PC y aprovecha sus voces y su cerebro para no descargarlos otra vez.
De esa carpeta solo lee: no cambia, mueve ni borra nada."""
import json, os, shutil, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI))
import cerebro, voz

NO = {"windows", "program files", "program files (x86)", "programdata", "appdata", "$recycle.bin", "system volume information", "node_modules", "python", "web", "voces"}


def es(d):
    """¿es la carpeta de un Refugio 24 (y no esta misma)?"""
    try: return d.resolve() != AQUI and all((d / f).is_file() for f in ("refugio.py", "voz.py", "config.json"))
    except OSError: return False


def carpetas(d):
    try: return [q for q in d.iterdir() if q.name.lower() not in NO and not q.name.startswith(".") and q.is_dir()]
    except OSError: return []


def sirve(f, tam):
    try: return f.is_file() and f.stat().st_size == tam
    except OSError: return False


def tesoro(d):
    """lo que se puede aprovechar de esa carpeta: {archivo de aquí: archivo de allí}"""
    L = {}
    for n, (tam, _) in voz.FICHEROS.items():
        if sirve(d / "voces/supertonic3" / n, tam): L[AQUI / "voces/supertonic3" / n] = d / "voces/supertonic3" / n
    try:
        for f in (d / "voces").glob("*.onnx"):
            if (j := f.with_name(f.name + ".json")).is_file() and f.stat().st_size > 1e6: L[AQUI / "voces" / j.name] = j; L[AQUI / "voces" / f.name] = f
    except OSError: pass
    for n, _, tam, _ in (cerebro.NORMAL, cerebro.GRANDE):
        if sirve(d / "cerebro" / n, tam): L[AQUI / "cerebro" / n] = d / "cerebro" / n
    m = d / "cerebro" / cerebro.EXE.parent.name
    if (m / cerebro.EXE.name).is_file(): L.update({AQUI / "cerebro" / m.name / f.relative_to(m): f for f in m.rglob("*") if f.is_file()})
    if (f := d / "cerebro/plan.txt").is_file(): L[AQUI / "cerebro/plan.txt"] = f
    return L


def busca(tope=20):
    """mira al lado de esta carpeta, en Descargas, Escritorio, Documentos y en la raíz de los discos, hasta dos niveles"""
    fin = time.time() + tope; casa = Path.home(); R = [AQUI.parent, AQUI.parent.parent] + [b / n for b in (casa, casa / "OneDrive") for n in ("Downloads", "Descargas", "Desktop", "Escritorio", "Documents", "Documentos", "")]
    if os.name == "nt": R += [Path(f"{l}:/") for l in "CDEFG"]
    vistas, H = set(), []
    for r in R:
        for d in [r] + (N := carpetas(r)) + [h for q in N for h in (carpetas(q) if time.time() < fin else [])]:
            if (k := os.path.normcase(str(d))) in vistas: continue
            vistas.add(k)
            if es(d): H.append(d)
    return H


def uso(d):
    """cuándo se emitió por última vez desde esa carpeta"""
    return max([f.stat().st_mtime for n in ("estado.json", "config.json") if (f := d / n).is_file()], default=0)


def peso(L): return sum(f.stat().st_size for f in L.values())


def pasa(de, a):
    """el mismo archivo con dos nombres (no ocupa sitio, y borrar una carpeta no afecta a la otra); si están en discos distintos, una copia"""
    a.parent.mkdir(parents=True, exist_ok=True); tam = de.stat().st_size
    if a.is_file() and a.stat().st_size == tam: return
    p = a.with_name(a.name + ".copia"); p.unlink(missing_ok=True)
    try:
        if tam < 1e6: raise OSError                                            # los pequeños, copiados: alguno se vuelve a escribir
        os.link(de, p)
    except OSError:
        if shutil.disk_usage(a.parent).free < tam + 1e9: raise RuntimeError("no hay sitio en el disco")
        shutil.copyfile(de, p)
    os.replace(p, a)


def ajustes(d):
    """tu usuario, tus precios, tus palabras prohibidas y la gente que tengas expulsada. Solo la primera vez"""
    c = json.loads((AQUI / "config.json").read_text("utf-8-sig"))
    if c.get("usuario_tiktok") not in ("", "@TU_CUENTA", None): return False
    v = json.loads((d / "config.json").read_text("utf-8-sig"))
    if v.get("usuario_tiktok") in ("", "@TU_CUENTA", None): return False
    c.update({k: v[k] for k in ("usuario_tiktok", "mostrar_fotos", "max_letras", "turnos_por_noche", "likes_por_caja", "probabilidad_mordido", "regalos", "precios", "rotulos", "menu_tiktok", "sorpresas", "ia") if k in v})
    if (d / "filtro.txt").is_file(): shutil.copyfile(d / "filtro.txt", AQUI / "filtro.txt")
    try: V = json.loads((d / "estado.json").read_text("utf-8")).get("vetados")
    except (OSError, ValueError): V = None
    if V and not (AQUI / "estado.json").exists(): (AQUI / "estado.json").write_text(json.dumps({"vetados": V, "tema": c["tema"]}, ensure_ascii=False), "utf-8")
    (AQUI / "config.json").write_text(json.dumps(c, ensure_ascii=False, indent=2), "utf-8"); return True


def main():
    if not voz.faltan() and (AQUI / "cerebro" / cerebro.NORMAL[0]).is_file(): return
    print("      Busco el Refugio 24 que ya tengas para aprovechar sus voces y su cerebro...", flush=True)
    H = [Path(a.strip().strip('"')) for a in sys.argv[1:]] or busca(); H = [d for d in H if es(d)]
    if not H and not os.environ.get("SINPAUSA"):
        r = input("      No lo encuentro. Arrastra aqui su carpeta y pulsa Intro (o solo Intro para descargarlo todo): ").strip().strip('"')
        if r and es(Path(r)): H = [Path(r)]
        elif r: print("      Ahi no esta el programa. Sigo y lo descargo.")
    if not H: return
    d, L = max(((d, tesoro(d)) for d in H), key=lambda q: (peso(q[1]), uso(q[0]))); gb = peso(L) / 1e9; print(f"      Encontrado: {d}\n      Aprovecho {gb:.1f} GB. En esa carpeta no se cambia nada.", flush=True)
    try:
        for a, de in L.items(): pasa(de, a)
    except (OSError, RuntimeError) as e: print(f"      No he podido traerlo todo ({e}). Lo que falte se descarga.")
    for q in sorted(H, key=uso, reverse=True):                               # los ajustes, de la que hayas usado la última vez
        try:
            if ajustes(q): print("      Tu usuario, tus precios y tus palabras prohibidas, copiados."); break
        except (OSError, ValueError, KeyError): pass


if __name__ == "__main__":
    try: main()
    except Exception as e: print(f"      Sigo sin aprovechar nada ({type(e).__name__}): se descarga.")      # nunca para la instalación
