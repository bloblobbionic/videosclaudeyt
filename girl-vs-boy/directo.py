"""Directo «Girl vs Boy»: lee comentarios y regalos de TikTok y los manda a la escena (navegador).
   python directo.py          directo real (usuario en config.json)
   python directo.py --demo   público inventado"""
import asyncio, html, http.client, json, os, random, re, socket, sys, time, traceback, unicodedata, urllib.request, webbrowser, subprocess
from collections import OrderedDict
from pathlib import Path
from aiohttp import web, WSMsgType
from lector import Lector

AQUI = Path(__file__).resolve().parent; VERSION = "en-2-ene-1"; NOMBRE = "Girl vs Boy"; DEMO = "--demo" in sys.argv; EQ = ("GIRL", "BOY")
try: CFG = json.loads((AQUI / "config.json").read_text("utf-8-sig"))
except ValueError as e: sys.exit(f"config.json tiene un error de escritura (línea {getattr(e, 'lineno', '?')}): revisa comillas y comas.")
MIME = {".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".bin": "application/octet-stream", ".mp3": "audio/mpeg", ".woff2": "font/woff2"}
ICONO = "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/"
PAPEL = {"chica": (0, False), "chico": (1, False), "super_chico": (1, True), "super_chica": (0, True)}      # en este orden salen arriba a la derecha
REGALO = {"chica": (5655, "Rosa", 1, ICONO + "eba3a9bb85c33e017f3648eaf88d7189~tplv-obj.webp"), "chico": (5269, "TikTok", 1, ICONO + "802a21ae29f9fae5abe3693de9f874bd~tplv-obj.webp"),
    "super_chica": (8913, "Rosa grande", 10, ICONO + "eb77ead5c3abb6da6034d3cf6cfeb438~tplv-obj.webp"), "super_chico": (9947, "Collar de amistad", 10, ICONO + "resource/e033c3f28632e233bebac1668ff66a2f.png~tplv-obj.webp")}

# ---------- a qué equipo vota un comentario ----------
PAL = (set("girl girls gurl gurls girlz girly girlie girlies gal gals woman women lady ladies female females g cewek gadis perempuan meisje fille mujer chica chicas nina ninas nena menina девочка девушка 女の子 女".split()),
       set("boy boys boi bois boyz men male males gentleman gentlemen b cowok laki jongen garcon hombre chico chicos nino ninos nene menino мальчик парень 男の子 男 бой".split()))
CORTAS = ({"g", "pink", "queen", "queens", "lass"}, {"b", "blue", "king", "kings", "man", "lad", "bro"})      # solo cuentan en comentarios de una o dos palabras («team pink»): en una frase suelen decir otra cosa
EMO = ("👧👩🌹🩷💗💖💕🎀♀👸", "👦👨💙🩵♂🤴")
def equipo(t):
    """0 girl, 1 boy, None si no se sabe. Aguanta acentos, letras repetidas y faltas"""
    t = re.sub(r"@\S+", " ", t)                                          # «@alguien g»: la mención no cuenta
    s = "".join(c for c in unicodedata.normalize("NFKD", t.replace("й", "j").replace("ı", "i")).lower() if not unicodedata.combining(c)).replace("боj", "бой"); s = re.sub(r"([^\W\d_])\1{2,}", r"\1", s); W = re.findall(r"[^\W_]+", s); n = [0, 0]; solo = len(set(W)) == 1
    for w in W:
        for e in (0, 1): n[e] += w in PAL[e] and (len(w) > 1 or solo) or w in CORTAS[e] and (solo or len(w) > 1 and (len(W) == 2 or not {"and", "or", "vs"}.isdisjoint(W)))
    for e in (0, 1): n[e] += any(c in t for c in EMO[e]) * .5
    if n[0] == n[1] == 0:                                                # faltas: «gril», «gurl», «gilr», «grl», «hirl», «bou», «biy», «byo»
        for w in W:
            if w in ("buy", "voy", "noy", "gir", "gitl", "girk", "hirl", "bo", "bot") and not solo: continue      # solas son un dedo mal puesto; dentro de una frase son otra palabra
            if re.fullmatch(r"(g+([iuo1]?r+l+|ril|ilr|lrl|irk|itl|ir|8rl|[1l]rl)|hirl|girl[a-z]{1,2}|(girl|gilr|gril){2,})[sz]*(girls*)*", w): n[0] += 1
            elif re.fullmatch(r"(b+([ou09]+[iyj]+|ou|iy|py|yo|o|oyt|ot)|[vn]oy|(bo)+y|boy\d+)[sz]*(boys*)*", w): n[1] += 1
    return None if n[0] == n[1] else int(n[1] > n[0])


def guarda_cfg(): (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8")


class Directo:
    def __init__(self):
        self.f = AQUI / ("estado-demo.json" if DEMO else "estado.json"); self.r = {"sala": "", "puntos": [0, 0], "monedas": [{}, {}], "vetados": []}
        try: self.r.update(json.loads(self.f.read_text("utf-8")))
        except (OSError, ValueError): pass
        if DEMO: self.r.update(puntos=[0, 0], monedas=[{}, {}])
        self.ws = []; self.con = "demo" if DEMO else "desconectado"; self.log = []; self.notas = []; self.pausa = self.reconecta = False; self.pulso = None; self.nace = time.time(); self.t_rec = 0.0; self.dice = (0.0, ""); self.sucio = False
        self.votos = OrderedDict(); self.rachas = OrderedDict(); self.lista = []; self.ventana = self.panel = False; self.lector = Lector(self); self.meta = .5

    def nota(self, t):
        print(t); self.notas = self.notas[-59:] + [time.strftime("%H:%M:%S ") + t]
        try:
            f = AQUI / "registro.txt"
            if f.exists() and f.stat().st_size > 300_000: f.replace(AQUI / "registro-anterior.txt")
            with f.open("a", encoding="utf-8") as g: g.write(time.strftime("%d/%m %H:%M:%S ") + t + "\n")
        except OSError: pass

    def apunta(self, t): self.log = self.log[-40:] + [t]
    def avisa(self, t):
        if t: self.dice = (time.time(), t)

    async def manda(self, m):
        s = json.dumps(m, ensure_ascii=False)
        async def una(w):
            try: await asyncio.wait_for(w.send_str(s), 2)
            except Exception:
                if w in self.ws: self.ws.remove(w)
                asyncio.ensure_future(cierra(w))
        await asyncio.gather(*(una(w) for w in list(self.ws)))

    def top(self, e):
        M = self.r["monedas"][e]; k = max(M, key=lambda u: M[u]["n"], default=None); return {"nombre": M[k]["nombre"], "foto": M[k]["foto"]} if k else None
    def estado(self): return {"t": "estado", "puntos": self.r["puntos"], "top": [self.top(0), self.top(1)], "pausa": self.pausa, "volumen": CFG.get("volumen", 1), "musica": CFG.get("musica", .5)}
    def guardar(self):
        t = self.f.with_suffix(".tmp"); t.write_text(json.dumps(self.r, ensure_ascii=False), "utf-8"); t.replace(self.f); self.sucio = False
    async def vigila(self):
        while True:
            await asyncio.sleep(4)
            if self.sucio:
                try: self.guardar()
                except OSError as e: self.nota(f"[programa] no he podido guardar el marcador ({e})")

    def nueva_sala(self, sala):
        if str(sala) != self.r["sala"]: self.r.update(sala=str(sala), puntos=[0, 0], monedas=[{}, {}]); self.votos.clear(); self.guardar()      # directo nuevo: marcador a cero. Si solo se ha cortado, sigue igual

    # ---------- qué regalo es de quién ----------
    def regalo_de(self, k):
        """(id, nombre, monedas, icono) del regalo que tiene cada papel"""
        q = CFG.get("regalos", {}).get(k); return next(((g["id"], g["nombre"], g["monedas"], g["icono"]) for g in self.lista if g["id"] == q), None) or (REGALO[k] if q in (None, REGALO[k][0]) else (q, "", 10 if PAPEL[k][1] else 1, ""))
    def rotulos(self): return {"t": "rotulos", "L": [{"clave": k, "equipo": e, "monedas": self.regalo_de(k)[2], "icono": self.regalo_de(k)[3], "texto": ("SUPER " if s else "") + EQ[e]} for k, (e, s) in PAPEL.items()]}

    # ---------- entradas ----------
    def vetado(self, *n): return any(x and x.lower().lstrip("@") in self.r["vetados"] for x in n)
    def recuerda(self, uid, e):
        self.votos.pop(uid, None); self.votos[uid] = e
        while len(self.votos) > 20000: self.votos.popitem(last=False)

    async def comentario(self, uid, nombre, foto, texto):
        e = equipo(texto)
        if self.vetado(nombre): return
        self.apunta(f"{nombre}: {texto[:80]}  → {'no vota' if e is None else EQ[e]}")
        if e is None or self.pausa: return
        self.recuerda(uid, e); await self.manda({"t": "voto", "e": e, "nombre": nombre, "foto": foto})

    async def regalo(self, uid, nombre, foto, gid, gnombre, icono, unidad, veces, arroba=""):
        """veces: cuántos nuevos han llegado ahora"""
        if veces < 1 or unidad < 1: return
        k = next((k for k in PAPEL if self.regalo_de(k)[0] == gid), None)
        if k: e, oro = PAPEL[k]; self.recuerda(uid, e)
        else: e = self.votos.get(uid); e = (0 if self.meta <= .5 else 1) if e is None else e; oro = unidad >= 10      # otro regalo: para el equipo que haya votado; si no votó, para el que va perdiendo
        m = unidad * veces; n = max(1, round(m * 1.1)) if oro else m; self.apunta(f"🎁 {nombre}: {veces} x {gnombre} ({m}) → {EQ[e]} +{n}")
        M = self.r["monedas"][e]; antes = self.top(e); q = M.setdefault(uid, {"n": 0}); q.update(n=q["n"] + m, nombre=nombre, foto=foto); self.sucio = True
        if self.vetado(nombre, arroba): M.pop(uid); nombre, foto = "anonymous", ""
        await self.manda({"t": "regalo", "e": e, "nombre": nombre, "foto": foto, "n": n, "oro": oro, "icono": icono})
        if self.top(e) != antes: await self.manda(self.estado())

    def nuevos(self, uid, gid, grupo, veces, racha):
        """en una racha TikTok manda el total acumulado (1, 3, 7… y el último repetido): devuelve solo los que faltan por contar"""
        if not racha: return veces
        k = (uid, gid, grupo); a = self.rachas.pop(k, 0); self.rachas[k] = max(a, veces)
        while len(self.rachas) > 5000: self.rachas.popitem(last=False)
        return max(0, veces - a)

    # ---------- TikTok ----------
    async def siempre(self, f):
        while True:
            try: return await f()
            except asyncio.CancelledError: raise
            except Exception as e: self.nota(f"[programa] {f.__name__}: {type(e).__name__} {str(e)[:120]}. Lo vuelvo a arrancar"); await asyncio.sleep(3)

    async def lee_regalos(self):
        """lista oficial de regalos en español (gratis, una lectura al arrancar)"""
        from TikTokLive import TikTokLiveClient
        w = TikTokLiveClient(unique_id="@tiktok").web; w.params.update(app_language="es", webcast_language="es", browser_language="es-ES", priority_region="ES", region="ES", tz_name="Europe/Madrid")
        try:
            d = await asyncio.wait_for(w.fetch_gift_list(), 15); menu = {g["id"] for p in d.get("pages") or [] for g in p.get("gifts") or []}; L = {}
            for g in d.get("gifts") or []:
                u = next((u for u in ((g.get("icon") or g.get("image") or {}).get("url_list") or []) if u.startswith("https://")), "")
                if g["id"] in menu and 0 < (g.get("diamond_count") or 0) < 1000: L[g["id"]] = {"id": g["id"], "nombre": "Rosa grande" if g["id"] == 8913 else g["name"].strip(), "monedas": g["diamond_count"], "icono": u}
            self.lista = sorted(L.values(), key=lambda g: (g["monedas"], g["nombre"].lower())); await self.manda(self.rotulos())
            for k in PAPEL:
                if self.regalo_de(k)[0] not in L: self.nota(f"[regalos] «{self.regalo_de(k)[1] or k}» no está ahora en el menú de TikTok de España: elige otro en el panel")
        except Exception as e: self.nota(f"[regalos] No he podido leer la lista de regalos ({type(e).__name__}); uso los habituales")
        finally: await w.close()

    async def tiktok(self):
        from TikTokLive import TikTokLiveClient
        from TikTokLive.client.errors import AgeRestrictedError, SignatureRateLimitError, UserNotFoundError, UserOfflineError
        espera = 15; yo = CFG["usuario_tiktok"]
        while True:
            fijo = 0; c = TikTokLiveClient(unique_id=yo); self.escucha(c); t0 = time.time(); lec = self.lector
            try:
                self.con = "buscando el directo"; self.reconecta = False; t = await asyncio.wait_for(c.start(), 45); lec.empieza(); self.con = "conectado"; self.nueva_sala(c.room_id); self.nota("[tiktok] conectado al directo"); await self.manda(self.estado()); cambio, pausa = time.time(), 60
                while not (await asyncio.wait([t], timeout=1))[0]:
                    lec.previos = True; mano = self.reconecta; self.reconecta = False
                    if not mano and (not (lec.muerto() or lec.mudo()) or time.time() - cambio < pausa): continue
                    # conexión colgada o sin comentarios: se abre otra y, cuando funciona, se cierra la vieja (así no se pierde ningún regalo)
                    self.nota("[tiktok] " + ("Reconexión pedida desde el panel" if mano else "TikTok lleva un rato sin mandar comentarios: abro otra conexión")); cambio = time.time(); pausa = min(900, pausa * 2); c2 = TikTokLiveClient(unique_id=yo); self.escucha(c2)
                    try: t2 = await asyncio.wait_for(c2.start(room_id=c.room_id, fetch_live_check=False), 25); await asyncio.sleep(2); vieja, c, t = c, c2, t2; lec.ultimo = time.monotonic(); self.avisa("Reconectado con TikTok" if mano else ""); await asyncio.wait_for(vieja.disconnect(), 5); await vieja.web.close()
                    except Exception as e: lec.fallo("No he podido abrir otra conexión", e); await c2.web.close() if c is not c2 else None
                await t; motivo = "se cortó la conexión"
            except asyncio.TimeoutError: motivo = "TikTok no responde"
            except UserOfflineError: motivo = f"{yo} no está en directo todavía. Me conecto solo cuando empieces"; fijo = 20
            except UserNotFoundError: motivo = f"TikTok no encuentra ningún directo de {yo}. Revisa el usuario en config.json"; fijo = 20
            except AgeRestrictedError: motivo = "el directo está marcado para mayores de 18 y no puedo leer el chat. Quita esa opción en LIVE Studio"
            except SignatureRateLimitError: motivo = "límite gratuito de conexiones, espero"; espera = max(espera, 120)
            except asyncio.CancelledError: raise
            except Exception as e: motivo = f"No consigo leer el directo ({type(e).__name__})"; self.nota("[tiktok] detalle: " + str(e)[:200])
            finally:
                try: await asyncio.wait_for(c.disconnect(), 5); await c.web.close()
                except Exception: pass
            espera = fijo or (15 if time.time() - t0 > 120 else min(300, espera * 1.5)); self.con = f"{motivo} (reintento en {int(espera)} s)"; (print if fijo else self.nota)("[tiktok] " + self.con); hasta = time.time() + espera
            while time.time() < hasta and not self.reconecta: await asyncio.sleep(.3)

    def escucha(self, c):
        from TikTokLive.events import CommentEvent, GiftEvent
        async def com(e):
            if e.user: await self.comentario(str(e.user.id), e.user.unique_id or e.user.nickname or "", foto_de(e.user), e.comment)
        async def reg(e):
            if not e.user or not e.gift: return
            g, u = e.gift, e.user; uid = str(u.id); veces = self.nuevos(uid, g.id, e.group_id, max(1, int(e.repeat_count or 1)), g.streakable if hasattr(g, "streakable") else int(getattr(g, "type", 1)) == 1)
            await self.regalo(uid, u.nickname or u.unique_id or "", foto_de(u), g.id, g.name or "regalo", next((x for x in list(getattr(getattr(g, "icon", None) or getattr(g, "image", None), "url_list", None) or []) if x.startswith("https://")), ""), int(g.diamond_count or 0), veces, u.unique_id or "")
        self.lector.engancha(c); c.add_listener(CommentEvent, com); c.add_listener(GiftEvent, reg)

    async def demo(self):
        N = ["demo_lucy", "demo_marcus", "demo_vanessa", "demo_ethan", "demo_grandma", "demo_pixel", "demo_nora", "demo_tony", "demo_kiwi", "demo_flash", "demo_sarah", "demo_leo"]; C = ["girl", "boy", "GIRL", "Boy", "girls", "boys", "girlll", "boyy", "hello", "go girls", "boys 💙", "👧"]
        while True:
            await asyncio.sleep(random.uniform(.25, .9)); u = random.choice(N); await self.comentario(u, u, "", random.choice(C))
            if random.random() < .16: k = random.choices(list(PAPEL), [5, 5, 1, 1])[0]; g = self.regalo_de(k); u = random.choice(N); await self.regalo(u, u, "", g[0], g[1], g[3], g[2], random.choice((1, 1, 2, 3, 5)) if g[2] < 10 else random.choice((1, 1, 1, 3)))

    # ---------- panel ----------
    def salud(self):
        L = self.lector.resumen(); n = L["n"]; p = self.pulso; viejo = time.time() - p["hora"] if p else 0; con = self.con == "conectado"; S = []
        S.append(["TikTok", 0 if con or DEMO else 1, "Demo: el público es inventado. Para el directo abre iniciar.bat" if DEMO else f"Conectado · {n['comentarios']} comentarios · {n['regalos']} regalos" if con else self.con[:1].upper() + self.con[1:]])
        if con and L["mudo"]: S.append(["Chat", 2, f"TikTok manda likes o regalos, pero ningún comentario desde hace {L['hace']} s. Pruebo otra conexión yo solo. En LIVE Studio, en la rueda del chat, desactiva «Ocultar comentarios que puedan ser spam u ofensivos»"])
        S.append(["Escena", 2, "Cerrada: en el directo no se mueve nada"] if not self.ws else ["Escena", 2, f"No responde desde hace {viejo:.0f} s: puede estar congelada"] if p and viejo > 12 else ["Escena", 1, f"Abierta {len(self.ws)} veces: se oye doble. Cierra las que sobren"] if len(self.ws) > 1 else ["Escena", 2, "Minimizada o tapada: en el directo se ve congelada"] if p and (p["oculta"] or p["fps"] < 3) else ["Escena", 1, f"Va lenta ({p['fps']:.0f} imágenes por segundo). Cierra programas que no uses"] if p and p["fps"] < 20 else ["Escena", 0, f"Bien · {p['fps']:.0f} imágenes por segundo" if p else "Abierta"])
        S.append(["Sonido", 2, "Bloqueado: haz un clic dentro de la ventana de la escena"] if self.ws and p and viejo <= 12 and p["audio"] != "running" else ["Sonido", 0, "Bien"]); return S

    async def arregla(self, k, c):
        if k == "reconectar":
            if DEMO: return "En la demo no hay conexión con TikTok"
            f = 20 - (time.time() - self.t_rec)
            if f > 0: return f"Espera {f:.0f} s: TikTok limita las reconexiones"
            self.t_rec = time.time(); self.reconecta = True; return "Reconectando con TikTok…"
        if k == "recargar": await self.manda({"t": "recarga"}); return "Escena recargada" if self.ws else "La escena está cerrada: pulsa Abrir"
        if k == "abrir":
            if self.ws and self.pulso and time.time() - self.pulso["hora"] < 12: return "La escena ya está abierta"
            abre_escena(); return "Abriendo la escena"
        if k == "pausa": self.pausa = not self.pausa; return "En pausa: los regalos se siguen guardando" if self.pausa else "En marcha"
        if k == "cero": self.r["puntos"] = [0, 0]; self.guardar(); return "Marcador a cero"
        if k == "top": self.r["monedas"] = [{}, {}]; self.guardar(); return "Top 1 borrado"
        if k == "punto": e = int(c["e"]) & 1; self.r["puntos"][e] = max(0, self.r["puntos"][e] + (1 if int(c["n"]) > 0 else -1)); self.sucio = True; return f"{EQ[e]}: {self.r['puntos'][e]}"
        if k in ("volumen", "musica"): CFG[k] = min(1, max(0, float(c["v"]))); guarda_cfg(); return ""
        if k == "papel":
            if c.get("que") not in PAPEL: return ""
            i = int(c["id"]); otro = next((q for q in PAPEL if q != c["que"] and self.regalo_de(q)[0] == i), None)
            if otro: return "Ese regalo ya lo usa otro. Cambia primero el otro"
            CFG.setdefault("regalos", {})[c["que"]] = i; guarda_cfg(); await self.manda(self.rotulos()); return f"Cambiado: {self.regalo_de(c['que'])[1]}"
        if k in ("ocultar", "mostrar"):
            n = str(c.get("user", "")).strip().lstrip("@").lower(); V = self.r["vetados"]
            if k == "mostrar": self.r["vetados"] = []; self.guardar(); return f"{len(V)} personas vuelven a salir"
            if not n: return "Escribe el @ de la persona"
            V.append(n); self.r["monedas"] = [{u: q for u, q in M.items() if q["nombre"].lower() != n} for M in self.r["monedas"]]; self.guardar(); return f"@{n} ya no sale en pantalla"
        if k == "voto": await self.manda({"t": "voto", "e": int(c["e"]) & 1, "nombre": "test", "foto": ""}); return ""
        if k == "regalo": e = int(c["e"]) & 1; g = self.regalo_de(("super_" if c.get("s") else "") + ("chica", "chico")[e]); await self.manda({"t": "regalo", "e": e, "nombre": "test", "foto": "", "n": (11 if c.get("s") else 1) * min(50, int(c["n"])), "oro": bool(c.get("s")), "icono": g[3]}); return ""
        return ""

    def informe(self):
        h = int(time.time() - self.nace); return "\n".join([f"INFORME DE {NOMBRE.upper()} · versión {VERSION} · {time.strftime('%d/%m/%Y %H:%M:%S')}", f"{sys.platform} · Python {sys.version.split()[0]} · abierto desde hace {h // 3600} h {h % 3600 // 60} min · {'demo' if DEMO else 'directo'}", "", *(f"{('BIEN', 'OJO', 'FALLO')[n]} · {k}: {t}" for k, n, t in self.salud()), f"marcador {self.r['puntos']} · pantalla {self.pulso}", "", "LO QUE HA PASADO:", *(self.notas[-40:] or ["nada raro"]), "", "ÚLTIMOS MENSAJES:", *self.log[-15:]])


async def cierra(w):
    try: await asyncio.wait_for(w.close(), 3)
    except Exception: pass
def foto_de(u): return next((x for x in list(getattr(getattr(u, "avatar_thumb", None), "url_list", None) or []) if x.startswith("https://")), "")


def app(d):
    a = web.Application(); ok = {f"http://{h}:{CFG['puerto']}" for h in ("127.0.0.1", "localhost")}
    async def ws(q):
        if q.headers.get("Origin") not in ok: raise web.HTTPForbidden()      # solo páginas de este mismo PC
        w = web.WebSocketResponse(heartbeat=20); await w.prepare(q); panel = "panel" in q.query; d.panel |= panel
        if not panel: d.ws.append(w); d.pulso = None; d.ventana |= "ventana" in q.query; await w.send_json(d.rotulos()); await w.send_json(d.estado())
        try:
            async for m in w:
                if m.type != WSMsgType.TEXT: continue
                try: c = json.loads(m.data); k = c.get("c")
                except (ValueError, AttributeError): continue
                if not panel:
                    if not d.ws or w is not d.ws[0]: continue                  # si hay dos escenas abiertas, solo cuenta la primera
                    if k == "latido": d.pulso = {"hora": time.time(), "fps": float(c.get("fps") or 0), "audio": str(c.get("audio"))[:20], "oculta": bool(c.get("oculta"))}; d.meta = float(c.get("meta") or .5)
                    elif k == "gana": e = int(c.get("e", 0)) & 1; d.r["puntos"][e] += min(1000, max(1, int(c.get("n") or 1))); d.sucio = True; await d.manda(d.estado()) if len(d.ws) > 1 else None
                    continue
                if k != "ver":
                    try: d.avisa(await d.arregla(k, c))
                    except Exception as e: d.nota(f"[panel] {k}: {type(e).__name__} {str(e)[:120]}"); d.avisa("No ha funcionado. Copia el informe y mándamelo")
                    await d.manda(d.estado())
                await w.send_json({"puntos": d.r["puntos"], "top": [d.top(0), d.top(1)], "pausa": d.pausa, "log": d.log[-14:], "salud": d.salud(), "version": VERSION, "dice": d.dice[1] if time.time() - d.dice[0] < 6 else "", "vetados": len(d.r["vetados"]), "volumen": CFG.get("volumen", 1), "musica": CFG.get("musica", .5), "papeles": {k: d.regalo_de(k)[0] for k in PAPEL}, "regalos": [[g["id"], g["nombre"], g["monedas"]] for g in d.lista] if k != "ver" or c.get("lista") else None})
        finally:
            if w in d.ws: d.ws.remove(w)
        return w
    async def fich(q):
        f = (AQUI / "web" / (q.match_info["f"] or "index.html")).resolve()
        if (AQUI / "web").resolve() not in f.parents or not f.is_file(): raise web.HTTPNotFound()
        return web.Response(body=f.read_bytes(), content_type=MIME.get(f.suffix, "application/octet-stream"), charset="utf-8" if f.suffix in (".html", ".js", ".css") else None, headers={"Cache-Control": "no-cache"})
    async def inf(q): return web.Response(text=d.informe(), headers={"Cache-Control": "no-store"})
    async def cerrar(q):
        if q.headers.get("X-Directo") != "1": raise web.HTTPForbidden()
        d.guardar(); print("\nHas abierto el programa otra vez: esta copia se cierra."); asyncio.get_running_loop().call_later(.3, os._exit, 0); return web.Response(text="ok")
    a.add_routes([web.post("/cerrar", cerrar), web.get("/informe", inf), web.get("/ws", ws), web.get("/{f:.*}", fich)]); return a


def pide(puerto, ruta="/", **k):
    try: return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f"http://127.0.0.1:{puerto}{ruta}", **k), timeout=2).read().decode("utf-8", "replace")
    except (OSError, ValueError, http.client.HTTPException): return ""
def libre(p):
    with socket.socket() as s:
        if os.name != "nt": s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try: s.bind(("127.0.0.1", p)); return True
        except OSError: return False
def puerto():
    p = CFG["puerto"]
    if libre(p): return p
    if f"<title>{html.escape(NOMBRE)}</title>" in pide(p):
        print("El programa ya estaba abierto (quizá la demo): cierro esa copia y sigo con esta."); pide(p, "/cerrar", data=b"", headers={"X-Directo": "1"})
        for _ in range(40):
            if libre(p): return p
            time.sleep(.2)
        sys.exit("No he podido cerrar la otra copia. Cierra todas las ventanas negras y abre el programa otra vez.")
    n = next((n for n in (*range(p + 1, p + 6), 18104, 28104) if libre(n)), None)
    if not n: sys.exit("No encuentro ningún puerto libre. Reinicia el PC y prueba otra vez.")
    print(f"El puerto {p} lo usa otro programa: uso el {n}."); return n


def abre_escena():
    """la escena en una ventana de Edge que no se duerme al taparla"""
    u = f"http://127.0.0.1:{CFG['puerto']}/"; edge = next((p for v in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if (p := Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe").is_file()), None)
    if edge: subprocess.Popen([str(edge), f"--user-data-dir={Path(os.environ['LOCALAPPDATA']) / 'girlvsboy'}", f"--app={u}?ventana", "--window-size=576,1060", "--window-position=20,0", "--disable-features=CalculateNativeWinOcclusion", "--no-first-run", "--autoplay-policy=no-user-gesture-required", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
    else: webbrowser.open(u)


async def main():
    CFG_P = puerto()
    if not DEMO and CFG.get("usuario_tiktok") in (None, "", "@TU_CUENTA"):
        u = input("Escribe tu usuario de TikTok (por ejemplo @micuenta) y pulsa Intro: ").strip().strip("/").split("/")[-1].split("?")[0].lstrip("@")
        if not re.fullmatch(r"[\w.]{2,30}", u): sys.exit("Ese usuario no parece válido. Vuelve a abrir el programa y prueba otra vez.")
        CFG["usuario_tiktok"] = "@" + u; guarda_cfg(); print("Guardado: @" + u)
    CFG["puerto"] = CFG_P; d = Directo(); r = web.AppRunner(app(d), access_log=None); await r.setup(); await web.TCPSite(r, "127.0.0.1", CFG_P).start()
    print(f"\n  {NOMBRE}, versión {VERSION}\n  Escena:  http://127.0.0.1:{CFG_P}/\n  Panel:   http://127.0.0.1:{CFG_P}/panel.html\n\n  No cierres esta ventana negra mientras emites. Para apagar el programa, ciérrala.\n")
    if "--abrir" in sys.argv: abre_escena(); webbrowser.open(f"http://127.0.0.1:{CFG_P}/panel.html")
    await asyncio.gather(d.lee_regalos(), d.siempre(d.vigila), d.siempre(d.demo if DEMO else d.tiktok))

if __name__ == "__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
    except Exception: t = traceback.format_exc(); print(t); (AQUI / "registro.txt").open("a", encoding="utf-8").write(t); sys.exit(1)
