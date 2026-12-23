"""Directo «Refugio 24»: lee el chat de TikTok, pone las voces en local y manda la escena al navegador / OBS.
   python refugio.py          directo real (usuario en config.json)
   python refugio.py --demo   chat y regalos simulados"""
import asyncio, http.client, io, json, os, random, re, socket, subprocess, sys, time, urllib.request, wave, webbrowser, zlib
from pathlib import Path
from aiohttp import web, WSMsgType
from juego import Juego, AQUI

try: CFG = json.loads((AQUI / "config.json").read_text("utf-8-sig"))
except ValueError as e: sys.exit(f"config.json tiene un error de escritura (línea {getattr(e, 'lineno', '?')}): revisa comillas y comas.")
if CFG.get("precios") != 3:                    # configuración anterior: pone los precios nuevos sin tocar lo demás
    if CFG.get("precios") == 2: CFG["likes_por_caja"] = 1000
    CFG["regalos"].update(primero=25, suministros=100, jefe=500); CFG["regalos"].setdefault("turnos_de_jefe", 3); CFG["precios"] = 3
    (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); print("Precios actualizados: primero 25, suministros 100, jefe 500.")
DEMO = "--demo" in sys.argv
MIME = {".webp": "image/webp", ".ogg": "audio/ogg", ".woff2": "font/woff2", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".html": "text/html"}


class Saltado(Exception):
    """se ha pulsado «Cortar ya» (emergencia)"""


class Voz:
    """Piper: voces neuronales en la CPU, sin internet ni coste."""
    def __init__(self):
        self.v = {}; self.audios = {}; self.n = 0; self.ms = []
        try:
            from piper_tts import PiperVoice
            for k, n in CFG["voz"].items(): self.v[k] = PiperVoice.load(str(AQUI / "voces" / f"{n}.onnx"))
        except Exception as e: print(f"[voz] Sin voz ({e}). Ejecuta instalar.bat."); self.v = {}

    def crear(self, texto, quien, uid="", prisa=False):
        """-> (url, segundos, tono)"""
        t = re.sub(r"[«»\"*_#]", "", texto).replace("…", ".")
        if not self.v: return "", max(1.2, len(t) / 15), 1
        from piper_tts import SynthesisConfig
        h = zlib.crc32(uid.encode()); por = quien == "portero"; tono = .9 if por else (.94, 1.0, 1.06, 1.12)[h // 7 % 4]
        c = SynthesisConfig(speaker_id=None if por else h % 2, length_scale=(.84 if por else .95) * (.9 if prisa else 1))
        t0 = time.perf_counter(); b = io.BytesIO()
        with wave.open(b, "wb") as f: self.v[quien].synthesize_wav(t, f, syn_config=c); d = f.getnframes() / f.getframerate()
        self.ms = self.ms[-99:] + [(time.perf_counter() - t0) * 1000]
        self.n += 1; self.audios[self.n] = b.getvalue(); self.audios.pop(self.n - 24, None)
        return f"/voz/{self.n}.wav", d / tono, tono


class Directo:
    def __init__(self):
        self.j = Juego(CFG, AQUI / ("estado-demo.json" if DEMO else "estado.json")); self.voz = Voz(); self.ws = set()
        self.pausa = False; self.salta = asyncio.Event(); self.con = "demo" if DEMO else "desconectado"; self.log = []
        self.regalos, self.otros, self.vistos = [], [], set(); self.ex = ""; self.hambre = self.alerta = False

    async def manda(self, m):
        s = json.dumps(m, ensure_ascii=False)
        for w in list(self.ws):
            try: await asyncio.wait_for(w.send_str(s), 2)
            except Exception: self.ws.discard(w)

    async def estado(self): await self.manda({**self.j.estado(), "con": self.con, "pausa": self.pausa})

    async def di(self, texto, quien="portero", uid="", prisa=False):
        u, d, tono = await asyncio.to_thread(self.voz.crear, texto, quien, uid, prisa); return {"texto": texto, "audio": u, "dur": round(d, 2), "tono": tono}

    # ---------- entradas (TikTok, demo o panel) ----------
    async def comentario(self, uid, user, foto, texto):
        s = self.j.saldo.get(uid, 0); r = self.j.comentario(uid, user, foto, texto); self.log = self.log[-40:] + [f"@{user}: {texto[:90]}  → {r}"]
        if r == "pase" and s < CFG["regalos"]["primero"]: await self.mini("avanza", "Usa su pase y adelanta", user, foto)
        elif r == "pase": self.apunta("usa_pase", "¡USA SU PASE!", "Adelanta puestos en la cola", self.j.nombre(user), foto)
        if r in ("cola", "pase"): await self.estado()
        return r

    # Nada interrumpe una conversación: todo se apunta aquí y se anuncia al acabar el turno (da_avisos).
    async def regalo(self, uid, user, foto, nombre, monedas):
        self.log = self.log[-40:] + [f"🎁 @{user}: {nombre} ({monedas})"]
        if monedas < 1: return
        g = next((g for g in self.regalos if g["uid"] == uid and max(g["monedas"], monedas) < CFG["regalos"]["suministros"]), None)      # rosas sueltas: se suman
        if g: g["monedas"] += monedas
        elif monedas < CFG["regalos"]["primero"]:                      # regalo pequeño: se aplica al momento y sale en pequeño, sin voz
            a = self.j.regalo(uid, user, foto, nombre, monedas)
            if a: n = a.get("n", 0); await self.mini("avanza", f"Avanza {n} puesto{'s' * (n != 1)}" if n else "Tiene pase: escribe tu motivo" if a["tipo"] == "pase" else "¡Gracias! Ya te toca", user, foto, n); await self.estado()
        else: self.regalos.append({"uid": uid, "user": user, "foto": foto, "regalo": nombre, "monedas": monedas})

    def apunta(self, tipo, titulo, sub="", user="", foto=""): self.otros.append({"tipo": tipo, "titulo": titulo, "sub": sub, "user": user, "foto": foto})

    async def like(self, n):
        a = self.j.like(n)
        if a: self.otros.append(a)

    async def sigue(self, uid, user, foto):
        if uid not in self.vistos: self.vistos.add(uid); await self.mini("sigue", "Nuevo seguidor", user, foto)

    async def comparte(self, uid, user, foto):
        if ("c", uid) not in self.vistos: self.vistos.add(("c", uid)); await self.mini("comparte", "Ha compartido", user, foto)

    async def mini(self, tipo, sub, user, foto, n=0):      # aviso pequeño y mudo abajo a la izquierda: no espera ni frena la cola
        await self.manda({"t": "mini", "tipo": tipo, "sub": sub, "n": n, "user": self.j.nombre(user), "foto": foto if CFG["mostrar_fotos"] else ""})

    async def anuncia(self, a, frase):
        v = await self.di(frase); await self.manda({"t": "aviso", **a, "foto": a.get("foto", "") if CFG["mostrar_fotos"] else "", "voz": v}); await self.estado()
        await self.espera(max(2.3, v["dur"] + .5))

    async def da_avisos(self):
        j = self.j; n = 0
        while self.regalos and n < 4:                                  # los regalos, uno a uno y de mayor a menor
            g = max(self.regalos, key=lambda g: g["monedas"]); self.regalos.remove(g); a = j.regalo(**g); n += 1
            if a: await self.anuncia(a, j.frase_aviso(a["tipo"], a["user"]))
        if self.regalos:                                               # lluvia de regalos: el resto cuenta igual, en un solo aviso
            L = [a for g in sorted(self.regalos, key=lambda g: -g["monedas"]) if (a := j.regalo(**g))]; self.regalos = []; U = list(dict.fromkeys(a["user"] for a in L))
            if L: await self.anuncia({"tipo": "varios", "titulo": f"¡{len(L)} REGALO{'S' * (len(L) != 1)} MÁS!", "sub": ", ".join("@" + u for u in U[:4]) + (f" y {len(U) - 4} más" if len(U) > 4 else ""), "user": ""}, j.frase_aviso("varios"))
        if j.jefe: self.ex = j.jefe["user"]
        elif self.ex: self.apunta("fin_jefe", "FIN DEL MANDATO", "Vuelve a mandar el portero", self.ex); self.ex = ""
        if j.r["comida"] >= 25: self.hambre = False
        elif j.r["comida"] < 12 and not self.hambre: self.hambre = True; self.apunta("comida", "¡SIN COMIDA!", "Hacen falta cocineros o suministros")
        if j.turnos == CFG["turnos_por_noche"] - 1 and not self.alerta: self.alerta = True; self.apunta("horda", "¡HORDA EN 1 TURNO!", f"Defensa al {j.r['defensa']} %")
        if j.turnos == 0: self.alerta = False
        self.otros.sort(key=lambda a: a["tipo"] != "horda")
        for _ in range(2):                                             # el resto, dos por descanso para no frenar la cola
            if self.otros: a = self.otros.pop(0); await self.anuncia(a, j.frase_aviso(a["tipo"], a.get("user", "")))
        del self.otros[8:]

    def corte(self):
        if self.salta.is_set(): raise Saltado

    async def espera(self, s):
        try: await asyncio.wait_for(self.salta.wait(), s)
        except asyncio.TimeoutError: pass
        self.corte()

    # ---------- bucle del juego ----------
    async def prepara(self, x):
        if x.audio is None: x.audio = await self.di(x.texto, "gente", x.uid or x.id, len(self.j.cola) > 15)
        return x.audio

    async def turno(self):
        j = self.j; x = j.siguiente(); antes = dict(j.r); hecho = {"dicho": False, "suma": {}}
        try: await self.turno_de(x, antes, hecho)
        except Saltado:
            if not hecho["dicho"]:                 # se saltó antes del veredicto: no cuenta y puede volver a escribir
                for k, n in hecho["suma"].items(): j.r[k] = max(0, j.r[k] - n)
                j.ultimo.pop(x.uid, None)
            raise

    async def turno_de(self, x, antes, hecho):
        j = self.j; voz = await self.prepara(x); prisa = len(j.cola) > 15
        await self.manda({"t": "turno", "p": {**x.ver(), "foto": x.foto, "vecino": x.vecino}, "voz": voz}); await self.estado()
        orden = None; jefe = j.jefe and not x.vecino and j.jefe["uid"] != x.uid
        if jefe: j.orden = None
        d = None if jefe else j.decidir(x); hecho["suma"] = {k: j.r[k] - antes[k] for k in ("gente", "comida", "defensa")} if d else {}; g = None if jefe else asyncio.create_task(self.di(d["frase"], prisa=prisa))
        await self.espera(.75 + voz["dur"] + .15)
        if jefe:
            await self.manda({"t": "espera_jefe", "user": j.jefe["user"], "seg": 6}); fin = time.time() + 6
            while time.time() < fin and not j.orden and not self.salta.is_set(): await asyncio.sleep(.1)
            self.corte()
            orden = j.orden
            if not orden: j.jefe["turnos"] -= 1; j.jefe = j.jefe if j.jefe["turnos"] > 0 else None
            d = j.decidir(x, orden); g = asyncio.create_task(self.di(d["frase"], prisa=prisa))
        g = await g; self.corte(); hecho["dicho"] = True; await self.manda({"t": "veredicto", "id": x.id, **d, "voz": g}); pre = asyncio.create_task(self.prepara(j.proximo()))
        await self.espera(g["dur"] + .1); await self.estado(); await self.espera(1.5 if prisa else 1.9); await pre

    async def noche(self):
        n = self.j.noche(); a = await self.di(n["aviso"]); b = await self.di(n["final"])
        await self.manda({"t": "noche", **n, "voz": a, "voz2": b}); await self.espera(max(5.2, a["dur"] + 2.2)); await self.estado(); await self.espera(b["dur"] + 1.2)
        if n["record"]: self.apunta("record", "¡NUEVO RÉCORD!", f"Llegamos al día {n['dia']}")

    async def bucle(self):
        solos = 0
        while True:
            try:
                if self.pausa or not self.ws: await asyncio.sleep(.3); continue
                self.salta.clear(); await self.da_avisos()
                if self.j.toca_noche(): await self.noche(); continue
                if self.j.cola: solos = 0
                else:
                    solos += 1
                    if solos % 3 == 0:
                        v = await self.di(self.j.elige("l", self.j.F["llamada"])); await self.manda({"t": "llamada", "voz": v}); await self.espera(v["dur"] + .8)
                        if self.j.cola: continue
                await self.turno(); self.j.guardar()
            except Saltado: await self.manda({"t": "corta"}); await self.estado(); await asyncio.sleep(.45)
            except asyncio.CancelledError: raise
            except Exception as e: print("[juego]", type(e).__name__, e); await asyncio.sleep(1)

    # ---------- TikTok ----------
    async def tiktok(self):
        from TikTokLive import TikTokLiveClient
        from TikTokLive.client.errors import AgeRestrictedError, SignatureRateLimitError, UserNotFoundError, UserOfflineError
        espera = 15; yo = CFG["usuario_tiktok"]
        while True:
            fijo = 0; c = TikTokLiveClient(unique_id=CFG["usuario_tiktok"]); escuchar(c, self); t0 = time.time()
            try:
                self.con = "buscando el directo"; await self.estado(); await c.connect(process_connect_events=False)
                motivo = "se cortó la conexión"
            except UserOfflineError: motivo = f"{yo} no está en directo todavía. Me conecto solo cuando empieces"; fijo = 20
            except UserNotFoundError: motivo = f"TikTok no encuentra ningún directo de {yo}. Revisa que el usuario esté bien escrito (se cambia en config.json)"; fijo = 20
            except AgeRestrictedError: motivo = "el directo está marcado para mayores de 18 y no puedo leer el chat. Quita esa opción en LIVE Studio"
            except SignatureRateLimitError: motivo = "límite gratuito de conexiones, espero"; espera = max(espera, 120)
            except asyncio.CancelledError: raise
            except Exception as e: motivo = f"No consigo leer el directo ({type(e).__name__})"; print("[tiktok] detalle:", str(e)[:200])
            finally:
                try: await c.disconnect(); await c.web.close()
                except Exception: pass
            espera = fijo or (15 if time.time() - t0 > 120 else min(300, espera * 1.5))
            self.con = f"{motivo} (reintento en {int(espera)} s)"; print("[tiktok]", self.con); await self.estado(); await asyncio.sleep(espera)


def quien(u):
    f = getattr(u, "avatar_thumb", None); L = list(getattr(f, "url_list", None) or [])
    return str(u.id), u.unique_id or u.nickname or "", next((x for x in L if x.startswith("https://")), "")


def escuchar(c, d):
    from TikTokLive.events import CommentEvent, ConnectEvent, FollowEvent, GiftEvent, LikeEvent, ShareEvent
    async def con(e): d.con = "conectado"; print("[tiktok] conectado"); await d.estado()
    async def com(e):
        if e.user: await d.comentario(*quien(e.user), e.comment)
    async def reg(e):
        if e.user and e.gift and not e.streaking: await d.regalo(*quien(e.user), e.gift.name or "regalo", int(e.gift.diamond_count or 0) * max(1, int(e.repeat_count or 1)))
    async def lik(e): await d.like(int(e.count or 0))
    async def seg(e):
        if e.user: await d.sigue(*quien(e.user))
    async def sha(e):
        if e.user: await d.comparte(*quien(e.user))
    for ev, f in ((ConnectEvent, con), (CommentEvent, com), (GiftEvent, reg), (LikeEvent, lik), (FollowEvent, seg), (ShareEvent, sha)): c.add_listener(ev, f)


async def demo(d):
    """chat inventado para probar: todos los nombres empiezan por demo_"""
    M = ["quiero entrar porque sé cocinar paella", "Quiero entrar porque tengo mucha hambre", "quiero entrar xq mi perro tiene miedo", "Quiero entrar porque soy enfermera y tengo vendas", "quiero entrar pq juego al fortnite todo el dia",
         "quiero entrar porque arreglo motores", "QUIERO ENTRAR PORQUE ME PERSIGUE MI SUEGRA", "quiero entrar", "quiero entrar porque te quiero", "quiero entrar para usar el wifi", "quiero entrar porque me han mordido un poquito", "Quiero entrar porque necesito ir al baño",
         "quiero entrar porque tengo un unicornio en casa", "quiero entrar porque he perdido el autobús", "Quiero entrar porque mañana tengo examen", "hola que tal", "quiero entrar porque puedo pelear con zombis", "quiero entrar porque llevo un tractor lleno de tomates"]
    N = ["demo_lucia", "demo_marcos7", "demo_vane", "demo_iker", "demo_abuela", "demo_pixel", "demo_noa", "demo_toni", "demo_kiwi", "demo_rayo", "demo_sara", "demo_leo"]
    G = [("Rosa", 1), ("Rosa", 5), ("Corazón", 10), ("Rosquilla", 30), ("Confeti", 100), ("Corona", 500)]; n = 0
    while True:
        await asyncio.sleep(random.uniform(2.5, 6)); n += 1; u = random.choice(N)
        await d.comentario(u, u, "", random.choice(M)); await d.like(random.randint(5, 60))
        if n % 5 == 0: u = random.choice(d.j.cola).uid if d.j.cola and random.random() < .7 else random.choice(N); g = random.choices(G, [5, 4, 4, 2, 2, 1])[0]; await d.regalo(u, u, "", *g)
        if n % 7 == 0: u = f"demo_{random.choice(N)[5:]}{n}"; await d.sigue(u, u, "")
        if n % 11 == 0: u = f"demo_{random.choice(N)[5:]}{n}"; await d.comparte(u, u, "")


def app(d):
    a = web.Application(); ok = {f"http://{h}:{CFG['puerto']}" for h in ("127.0.0.1", "localhost")}; d.ventana = False

    async def ws(q):
        if q.headers.get("Origin") not in ok: raise web.HTTPForbidden()      # solo páginas de este mismo PC
        w = web.WebSocketResponse(heartbeat=20); await w.prepare(q); panel = "panel" in q.query
        if not panel: d.ws.add(w); d.ventana |= "ventana" in q.query; await d.estado()
        try:
            async for m in w:
                if m.type != WSMsgType.TEXT or not panel: continue
                c = json.loads(m.data); k = c.get("c")
                if k == "pausa": d.pausa = not d.pausa
                elif k == "saltar": d.salta.set()
                elif k == "vetar":
                    u = str(c.get("user", "")).lstrip("@").lower(); z = next((x for x in d.j.cola if x.user.lower() == u), None)
                    if z: d.j.r["vetados"].append(z.uid); d.j.cola.remove(z); d.j.guardar()
                elif k == "comentario": await d.comentario("panel_" + c["user"], c["user"], "", c["texto"])
                elif k == "regalo":
                    u = "panel_" + c["user"]
                    d.j.ultimo.pop(u, None); await d.comentario(u, c["user"], "", c["texto"])      # primero se pone a la cola, como haría un espectador
                    await d.regalo(u, c["user"], "", "prueba", int(c["monedas"]))
                elif k == "sigue": d.vistos.discard("panel"); await d.sigue("panel", c["user"], "")
                elif k == "comparte": d.vistos.discard(("c", "panel")); await d.comparte("panel", c["user"], "")
                elif k == "likes": await d.like(CFG["likes_por_caja"])
                elif k == "noche": d.j.turnos = 999
                if k != "ver": await d.estado()
                await w.send_json({**d.j.estado(), "con": d.con, "pausa": d.pausa, "log": d.log[-14:], "lista": [x.user for x in d.j.cola[:30]], "ms": round(sum(d.voz.ms) / len(d.voz.ms)) if d.voz.ms else 0, "pantallas": len(d.ws), "avisos": len(d.regalos) + len(d.otros)})
        finally: d.ws.discard(w)
        return w

    async def voz(q):
        b = d.voz.audios.get(int(q.match_info["n"]))
        if not b: raise web.HTTPNotFound()
        return web.Response(body=b, content_type="audio/wav")

    async def fich(q):
        n = q.match_info["f"] or "index.html"; f = (AQUI / "web" / n).resolve()
        if (AQUI / "web").resolve() not in f.parents or not f.is_file(): raise web.HTTPNotFound()
        return web.Response(body=f.read_bytes(), content_type=MIME.get(f.suffix, "application/octet-stream"), charset="utf-8" if f.suffix in (".html", ".js", ".css", ".json") else None, headers={"Cache-Control": "no-cache"})

    async def pub(q): return web.json_response(CFG["regalos"])

    async def cerrar(q):                                                   # lo pide otra copia que se acaba de abrir
        if q.headers.get("X-Refugio") != "1": raise web.HTTPForbidden()
        d.j.guardar(); print("\nHas abierto el programa otra vez: esta copia se cierra."); asyncio.get_running_loop().call_later(.3, os._exit, 0); return web.Response(text="ok")

    a.add_routes([web.post("/cerrar", cerrar), web.get("/config-publica", pub), web.get("/ws", ws), web.get(r"/voz/{n:\d+}.wav", voz), web.get("/{f:.*}", fich)]); return a


def pide(puerto, ruta="/", **k):
    q = urllib.request.Request(f"http://127.0.0.1:{puerto}{ruta}", **k)
    try: return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=2).read().decode("utf-8", "replace")
    except (OSError, ValueError, http.client.HTTPException): return ""


def libre(puerto):
    with socket.socket() as s:
        if os.name != "nt": s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try: s.bind(("127.0.0.1", puerto)); return True
        except OSError: return False


def puerto():
    """deja libre el puerto: cierra la copia que ya estuviera abierta; si lo usa otro programa o Windows, coge otro"""
    p = CFG["puerto"]
    if libre(p): return p
    if "<title>Refugio 24</title>" in pide(p):
        print("El programa ya estaba abierto (quizá la demo): cierro esa copia y sigo con esta.")
        if not pide(p, "/cerrar", data=b"", headers={"X-Refugio": "1"}) and os.name == "nt":      # copia de una versión anterior
            t = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, errors="replace").stdout
            n = re.search(rf"127\.0\.0\.1:{p}\s+0\.0\.0\.0:0\s+\S+\s+(\d+)", t)
            if n: subprocess.run(["taskkill", "/F", "/PID", n[1]], capture_output=True)
        for _ in range(40):
            if libre(p): return p
            time.sleep(.2)
        sys.exit("No he podido cerrar la otra copia. Cierra todas las ventanas negras de Refugio 24 y abre el programa otra vez.")
    n = next((n for n in (*range(p + 1, p + 6), 18024, 28024, 38024) if libre(n)), None)
    if not n: sys.exit("No encuentro ningún puerto libre. Reinicia el PC y prueba otra vez.")
    print(f"El puerto {p} lo usa otro programa: uso el {n}."); return n


async def abrir(d):
    """abre el panel y, si se pide, la escena en una ventana de Edge que no se duerme al taparla"""
    u = f"http://127.0.0.1:{CFG['puerto']}/"
    if "--ventana" in sys.argv:
        for _ in range(16):                                                # si la ventana de antes sigue abierta se reutiliza (LIVE Studio no pierde la captura)
            if d.ventana: break
            await asyncio.sleep(.2)
    if "--ventana" in sys.argv and not d.ventana:
        edge = next((p for v in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if (p := Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe").is_file()), None)
        if edge: subprocess.Popen([str(edge), f"--user-data-dir={Path(os.environ['LOCALAPPDATA']) / 'refugio24'}", f"--app={u}?ventana", "--window-size=560,1000", "--window-position=20,0", "--disable-features=CalculateNativeWinOcclusion", "--no-first-run", "--autoplay-policy=no-user-gesture-required", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
        else: webbrowser.open(u)
    webbrowser.open(u + "panel.html")


async def main():
    libre_ = puerto()
    if not DEMO and CFG["usuario_tiktok"] in ("", "@TU_CUENTA"):
        u = input("Escribe tu usuario de TikTok (por ejemplo @micuenta) y pulsa Intro: ").strip().strip("/").split("/")[-1].split("?")[0].lstrip("@")
        if not re.fullmatch(r"[\w.]{2,30}", u): sys.exit("Ese usuario no parece válido. Vuelve a abrir el programa y prueba otra vez.")
        CFG["usuario_tiktok"] = "@" + u; (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); print("Guardado: @" + u)
    CFG["puerto"] = libre_
    d = Directo(); r = web.AppRunner(app(d), access_log=None); await r.setup(); 
    try: await web.TCPSite(r, "127.0.0.1", CFG["puerto"]).start()
    except OSError: sys.exit(f"El puerto {CFG['puerto']} se ha ocupado justo ahora. Abre el programa otra vez.")
    print(f"\n  Escena:  http://127.0.0.1:{CFG['puerto']}/\n  Panel:   http://127.0.0.1:{CFG['puerto']}/panel.html\n\n  No cierres esta ventana negra mientras emites. Para apagar el programa, ciérrala.\n")
    if "--abrir" in sys.argv: await abrir(d)
    await asyncio.gather(d.bucle(), demo(d) if DEMO else d.tiktok())

if __name__ == "__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
