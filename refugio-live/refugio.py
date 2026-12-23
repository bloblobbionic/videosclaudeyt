"""Directo «Refugio 24»: lee el chat de TikTok, pone las voces en local y manda la escena al navegador / OBS.
   python refugio.py          directo real (usuario en config.json)
   python refugio.py --demo   chat y regalos simulados"""
import asyncio, io, json, os, random, re, subprocess, sys, time, wave, webbrowser, zlib
from pathlib import Path
from aiohttp import web, WSMsgType
from juego import Juego, AQUI

CFG = json.loads((AQUI / "config.json").read_text("utf-8")); DEMO = "--demo" in sys.argv
MIME = {".webp": "image/webp", ".ogg": "audio/ogg", ".woff2": "font/woff2", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".html": "text/html"}


class Saltado(Exception):
    """se ha pulsado «Saltar turno»"""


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
        r = self.j.comentario(uid, user, foto, texto); self.log = self.log[-40:] + [f"@{user}: {texto[:90]}  → {r}"]
        if r == "cola": await self.estado()
        return r

    async def regalo(self, uid, user, foto, nombre, monedas):
        a = self.j.regalo(uid, user, foto, nombre, monedas); self.log = self.log[-40:] + [f"🎁 @{user}: {nombre} ({monedas})"]
        if a: await self.manda({"t": "aviso", **a}); await self.estado()

    async def like(self, n):
        a = self.j.like(n)
        if a: await self.manda({"t": "aviso", **a}); await self.estado()

    async def sigue(self, user): await self.manda({"t": "sigue", "user": self.j.nombre(user)})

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

    async def bucle(self):
        solos = 0
        while True:
            try:
                if self.pausa or not self.ws: await asyncio.sleep(.3); continue
                self.salta.clear()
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
        from TikTokLive.client.errors import SignatureRateLimitError, UserOfflineError
        espera = 15
        while True:
            c = TikTokLiveClient(unique_id=CFG["usuario_tiktok"]); escuchar(c, self); t0 = time.time()
            try:
                self.con = "buscando el directo"; await self.estado(); await c.connect(process_connect_events=False)
                motivo = "se cortó la conexión"
            except UserOfflineError: motivo = "la cuenta no está en directo todavía"
            except SignatureRateLimitError: motivo = "límite gratuito de conexiones, espero"; espera = max(espera, 120)
            except asyncio.CancelledError: raise
            except Exception as e: motivo = f"{type(e).__name__}: {str(e)[:120]}"
            finally:
                try: await c.disconnect(close_client=True)
                except Exception: pass
            espera = 15 if time.time() - t0 > 120 else min(300, espera * 1.5)
            self.con = f"{motivo} (reintento en {int(espera)} s)"; print("[tiktok]", self.con); await self.estado(); await asyncio.sleep(espera)


def quien(u):
    f = getattr(u, "avatar_thumb", None); L = list(getattr(f, "url_list", None) or [])
    return str(u.id), u.unique_id or u.nickname or "", next((x for x in L if x.startswith("https://")), "")


def escuchar(c, d):
    from TikTokLive.events import CommentEvent, ConnectEvent, FollowEvent, GiftEvent, LikeEvent
    async def con(e): d.con = "conectado"; print("[tiktok] conectado"); await d.estado()
    async def com(e):
        if e.user: await d.comentario(*quien(e.user), e.comment)
    async def reg(e):
        if e.user and e.gift and not e.streaking: await d.regalo(*quien(e.user), e.gift.name or "regalo", int(e.gift.diamond_count or 0) * max(1, int(e.repeat_count or 1)))
    async def lik(e): await d.like(int(e.count or 0))
    async def seg(e):
        if e.user: await d.sigue(quien(e.user)[1])
    for ev, f in ((ConnectEvent, con), (CommentEvent, com), (GiftEvent, reg), (LikeEvent, lik), (FollowEvent, seg)): c.add_listener(ev, f)


async def demo(d):
    """chat inventado para probar: todos los nombres empiezan por demo_"""
    M = ["quiero entrar porque sé cocinar paella", "Quiero entrar porque tengo mucha hambre", "quiero entrar xq mi perro tiene miedo", "Quiero entrar porque soy enfermera y tengo vendas", "quiero entrar pq juego al fortnite todo el dia",
         "quiero entrar porque arreglo motores", "QUIERO ENTRAR PORQUE ME PERSIGUE MI SUEGRA", "quiero entrar", "quiero entrar porque te quiero", "quiero entrar para usar el wifi", "quiero entrar porque me han mordido un poquito", "Quiero entrar porque necesito ir al baño",
         "quiero entrar porque tengo un unicornio en casa", "quiero entrar porque he perdido el autobús", "Quiero entrar porque mañana tengo examen", "hola que tal", "quiero entrar porque puedo pelear con zombis", "quiero entrar porque llevo un tractor lleno de tomates"]
    N = ["demo_lucia", "demo_marcos7", "demo_vane", "demo_iker", "demo_abuela", "demo_pixel", "demo_noa", "demo_toni", "demo_kiwi", "demo_rayo", "demo_sara", "demo_leo"]
    G = [("Rosa", 1), ("Rosa", 5), ("Corazón", 10), ("Rosquilla", 30), ("Grulla", 99), ("Corona", 199)]; n = 0
    while True:
        await asyncio.sleep(random.uniform(2.5, 6)); n += 1; u = random.choice(N)
        await d.comentario(u, u, "", random.choice(M)); await d.like(random.randint(5, 60))
        if n % 5 == 0: u = random.choice(d.j.cola).uid if d.j.cola and random.random() < .7 else random.choice(N); g = random.choices(G, [5, 4, 4, 2, 2, 1])[0]; await d.regalo(u, u, "", *g)
        if n % 7 == 0: await d.sigue(random.choice(N))


def app(d):
    a = web.Application(); ok = {f"http://{h}:{CFG['puerto']}" for h in ("127.0.0.1", "localhost")}

    async def ws(q):
        if q.headers.get("Origin") not in ok: raise web.HTTPForbidden()      # solo páginas de este mismo PC
        w = web.WebSocketResponse(heartbeat=20); await w.prepare(q); panel = "panel" in q.query
        if not panel: d.ws.add(w); await d.estado()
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
                elif k == "regalo": await d.regalo("panel_" + c["user"], c["user"], "", "prueba", int(c["monedas"]))
                elif k == "noche": d.j.turnos = 999
                if k != "ver": await d.estado()
                await w.send_json({**d.j.estado(), "con": d.con, "pausa": d.pausa, "log": d.log[-14:], "lista": [x.user for x in d.j.cola[:30]], "ms": round(sum(d.voz.ms) / len(d.voz.ms)) if d.voz.ms else 0, "pantallas": len(d.ws)})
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

    a.add_routes([web.get("/config-publica", pub), web.get("/ws", ws), web.get(r"/voz/{n:\d+}.wav", voz), web.get("/{f:.*}", fich)]); return a


def abrir():
    """abre el panel y, si se pide, la escena en una ventana de Edge que no se duerme al taparla"""
    u = f"http://127.0.0.1:{CFG['puerto']}/"
    if "--ventana" in sys.argv:
        edge = next((p for v in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if (p := Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe").is_file()), None)
        if edge: subprocess.Popen([str(edge), f"--user-data-dir={Path(os.environ['LOCALAPPDATA']) / 'refugio24'}", f"--app={u}", "--window-size=560,1000", "--no-first-run", "--autoplay-policy=no-user-gesture-required", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
        else: webbrowser.open(u)
    webbrowser.open(u + "panel.html")


async def main():
    if not DEMO and CFG["usuario_tiktok"] in ("", "@TU_CUENTA"): sys.exit("Pon tu usuario de TikTok en config.json (usuario_tiktok) o usa demo.bat para probar.")
    d = Directo(); r = web.AppRunner(app(d), access_log=None); await r.setup(); 
    try: await web.TCPSite(r, "127.0.0.1", CFG["puerto"]).start()
    except OSError: sys.exit(f"El puerto {CFG['puerto']} está ocupado: seguramente el programa ya está abierto en otra ventana. Ciérrala y prueba otra vez.")
    if "--abrir" in sys.argv: abrir()
    print(f"\n  Escena:  http://127.0.0.1:{CFG['puerto']}/\n  Panel:   http://127.0.0.1:{CFG['puerto']}/panel.html\n")
    await asyncio.gather(d.bucle(), demo(d) if DEMO else d.tiktok())

if __name__ == "__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
