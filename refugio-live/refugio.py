"""Directo «Refugio 24»: lee el chat de TikTok, pone las voces en local y manda la escena al navegador / OBS.
   python refugio.py          directo real (usuario en config.json)
   python refugio.py --demo   chat y regalos simulados"""
import asyncio, http.client, io, json, os, random, re, socket, subprocess, sys, time, urllib.request, wave, webbrowser, zlib
from pathlib import Path
from aiohttp import web, WSMsgType
from juego import Juego, AQUI, vale
from lector import Lector

try: CFG = json.loads((AQUI / "config.json").read_text("utf-8-sig"))
except ValueError as e: sys.exit(f"config.json tiene un error de escritura (línea {getattr(e, 'lineno', '?')}): revisa comillas y comas.")
if CFG.get("precios") != 7:                    # configuración anterior: pone los precios nuevos sin tocar lo demás
    if CFG.get("precios") not in (4, 5, 6): CFG["regalos"].update(primero=100, suministros=200); CFG["likes_por_caja"] = 3000
    CFG["regalos"].pop("top10", None); CFG["regalos"].update(grande=10, puestos_grande=20, jefe=300, turnos_de_jefe=5, horda=1000); CFG["precios"] = 7
    (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); print("Precios actualizados: Rosa grande (10) = 20 puestos, jefe 5 turnos por 300, Galaxia = el ejército salva el refugio.")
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
        c = SynthesisConfig(speaker_id=None if por else h % 2, length_scale=(.84 if por else .95) * (.87 if prisa else 1))
        t0 = time.perf_counter(); b = io.BytesIO()
        with wave.open(b, "wb") as f: self.v[quien].synthesize_wav(t, f, syn_config=c); d = f.getnframes() / f.getframerate()
        self.ms = self.ms[-99:] + [(time.perf_counter() - t0) * 1000]
        self.n += 1; self.audios[self.n] = b.getvalue(); self.audios.pop(self.n - 24, None)
        return f"/voz/{self.n}.wav", d / tono, tono


VERSION = "26-dic-5"
ICONO = "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/"
ROTULOS = [      # clave del precio, texto, regalos de TikTok preferidos (id), nombre e icono si no se puede leer la lista
    ("puesto", "+1 puesto", [5655], "Rosa", ICONO + "eba3a9bb85c33e017f3648eaf88d7189~tplv-obj.webp"),
    ("grande", "+20 puestos", [8913], "Rosa grande", ICONO + "eb77ead5c3abb6da6034d3cf6cfeb438~tplv-obj.webp"),
    ("primero", "El primero", [5585, 5660, 5924], "Confeti", ICONO + "cb4e11b3834e149f08e1cdcc93870b26~tplv-obj.webp"),
    ("suministros", "Caja + 1.º", [17962, 56589, 12333, 13737, 1462842], "Genio mágico", "https://p16-webcast.tiktokcdn.com/img/alisg/webcast-sg/resource/3d306be32f7d6d52c4e74df15a063d45.png~tplv-obj.webp"),
    ("jefe", "Ser el jefe", [6267], "Corgi", ICONO + "148eef0884fdb12058d1c6897d1e02b9~tplv-obj.webp"),
    ("horda", "¡Ejército!", [11046], "Galaxia", ICONO + "resource/79a02148079526539f7599150da9fd28.png~tplv-obj.webp")]


def rotulos(datos=None):
    """regalo de TikTok que vale justo cada precio. Con datos, elige entre los que hay en el menú de regalos de tu país"""
    menu = {g["id"] for p in (datos or {}).get("pages") or [] for g in p.get("gifts") or []}; out = []
    G = [g for g in (datos or {}).get("gifts") or [] if g["id"] in menu]
    for k, texto, ids, nombre, icono in ROTULOS:
        p = 1 if k == "puesto" else CFG["regalos"][k]; iconos = [icono]; mio = str(CFG.get("rotulos", {}).get(k, "")).strip().lower()
        if G:
            C = [g for g in G if g.get("diamond_count") == p or k == "jefe" and vale(g.get("diamond_count") or 0) == p]
            C.sort(key=lambda g: (g["name"].strip().lower() != mio, ids.index(g["id"]) if g["id"] in ids else 99, not g.get("is_global_gift")))
            nombre = C[0]["name"].strip() if C else ""; nombre = "Rosa grande" if C and C[0]["id"] == 8913 else nombre; iconos = [u for u in ((C[0].get("icon") or C[0].get("image") or {}).get("url_list") or []) if u.startswith("https://")] if C else []
            p = C[0]["diamond_count"] if C else p
        elif k == "jefe" and p == 300: p = 299                       # el Corgi cuesta 299 y cuenta como 300
        out.append({"monedas": p, "texto": texto, "regalo": nombre, "iconos": iconos})
    return out


async def lee_rotulos(d):
    """lista oficial de regalos, en español (gratis, una lectura al arrancar)"""
    from TikTokLive import TikTokLiveClient
    w = TikTokLiveClient(unique_id="@tiktok").web; w.params.update(app_language="es", webcast_language="es", browser_language="es-ES", priority_region="ES", region="ES", tz_name="Europe/Madrid")
    try: d.rotulos = rotulos(await asyncio.wait_for(w.fetch_gift_list(), 15)); await d.manda({"t": "rotulos", "L": d.rotulos}); print("Regalos de los rótulos:", ", ".join(f"{r['monedas']} {r['regalo'] or '(ninguno)'}" for r in d.rotulos))
    except Exception as e: print("No he podido leer la lista de regalos de TikTok; uso los habituales.", type(e).__name__)
    finally: await w.close()


DICE = {"cola": "a la cola", "pase": "a la cola, con pase", "orden": "orden del jefe", "otro": "no dice «quiero»", "filtrado": "no pasa: habla de hacerse daño", "llena": "la cola está llena", "vetado": "expulsado por ti"}      # lo que sale en el panel


class Directo:
    def __init__(self):
        self.j = Juego(CFG, AQUI / ("estado-demo.json" if DEMO else "estado.json")); self.voz = Voz(); self.ws = set()
        self.pausa = False; self.salta = asyncio.Event(); self.con = "demo" if DEMO else "desconectado"; self.log = []
        self.regalos, self.otros, self.vistos, self.avances, self.arrasan = [], [], set(), {}, []; self.rotulos = rotulos(); self.gustan, self.saludar = {}, []; self.lector = Lector(self); self.rapido = False; self.sin_saludar = 0; self.hambre = self.alerta = False

    async def manda(self, m):
        s = json.dumps(m, ensure_ascii=False)
        for w in list(self.ws):
            try: await asyncio.wait_for(w.send_str(s), 2)
            except Exception: self.ws.discard(w)

    async def estado(self): await self.manda({**self.j.estado(), "con": self.con, "pausa": self.pausa, "menu": CFG.get("menu_tiktok", False), "rapido": self.rapido})

    async def di(self, texto, quien="portero", uid="", prisa=False):
        u, d, tono = await asyncio.to_thread(self.voz.crear, texto, quien, uid, prisa); return {"texto": texto, "audio": u, "dur": round(d, 2), "tono": tono}

    # ---------- entradas (TikTok, demo o panel) ----------
    async def comentario(self, uid, user, foto, texto):
        s = self.j.saldo.get(uid, 0); r = self.j.comentario(uid, user, foto, texto); self.log = self.log[-40:] + [f"@{user}: {texto[:90]}  → {DICE.get(r, r)}"]
        if r == "pase" and s < CFG["regalos"]["primero"]: self.avance(uid, user, foto, tipo="usa_pase", sub="Usa su pase y adelanta")
        elif r == "pase": self.apunta("vip_entra", "¡VIP!", "¡Ya está aquí! Pasa el primero", self.j.nombre(user), foto)
        if r in ("cola", "pase"): await self.estado()
        return r

    # Nada interrumpe una conversación: todo se apunta aquí y se anuncia al acabar el turno (da_avisos).
    async def regalo(self, uid, user, foto, nombre, monedas, unidad=None):
        self.log = self.log[-40:] + [f"🎁 @{user}: {nombre} ({monedas})"]
        if monedas < 1: return
        g = next((g for g in self.regalos if g["uid"] == uid and vale(max(g["monedas"], monedas)) < CFG["regalos"]["suministros"]), None)      # rosas sueltas: se suman
        if g: g["monedas"] += monedas; g["unidad"] = max(g["unidad"], monedas if unidad is None else unidad)
        elif vale(monedas) < CFG["regalos"]["primero"]:                      # regalo pequeño: avanza al momento; el portero lo dice al acabar la conversación
            a = self.j.regalo(uid, user, foto, nombre, monedas)
            if a: self.avance(uid, user, foto, a.get("n", 0), a["tipo"], "Tiene pase: escribe tu motivo" if a["tipo"] == "pase" else "¡Gracias! " + a["sub"]); await self.estado()
        else: self.regalos.append({"uid": uid, "user": user, "foto": foto, "regalo": nombre, "monedas": monedas, "unidad": monedas if unidad is None else unidad})

    def avance(self, uid, user, foto, n=0, tipo="", sub=""):
        a = self.avances.setdefault(uid, {"user": user, "foto": foto, "n": 0}); a["n"] += n
        a["tipo"] = "avanza" if a["n"] else tipo; a["sub"] = f"Avanza {a['n']} puesto{'s' * (a['n'] != 1)}" if a["n"] else sub

    async def di_avances(self):
        """avances de puesto: aviso pequeño + frase corta del portero. Si son muchos, una sola frase para todos"""
        L = list(self.avances.values()); self.avances = {}; j = self.j
        m = 1 if self.rapido else 2      # con turnos rápidos, en cuanto hay más de uno se agradecen todos juntos
        for a in L if len(L) <= m else L[:1]:
            f = j.frase_aviso("avanzan", j.nombre(a["user"]), len(L) - 1) if len(L) > m else j.frase_aviso(a["tipo"], j.nombre(a["user"]), a["n"])
            v = await self.di(f); await self.mini("avanza", a["sub"], a["user"], a["foto"], v)
            if len(L) > m:
                for b in L[1:]: await self.mini("avanza", b["sub"], b["user"], b["foto"])
            await self.espera(v["dur"] + .3)

    def apunta(self, tipo, titulo, sub="", user="", foto=""): self.otros.append({"tipo": tipo, "titulo": titulo, "sub": sub, "user": user, "foto": foto})

    async def like(self, n, uid="", user="", foto=""):
        a = self.j.like(n)
        if a: self.otros.append(a)
        if uid:                                                        # a quien da muchos likes: a los 100, 500, 1000, 2000...
            t = self.gustan.get(uid, 0); self.gustan[uid] = t + n; m = max([k for k in (100, 500, *range(1000, t + n + 1, 1000)) if t < k <= t + n], default=0)
            if m: await self.mini("gustos", f"¡{m} likes!", user, foto); self.saluda("gustos", uid, user)

    async def sigue(self, uid, user, foto):
        if uid not in self.vistos: self.vistos.add(uid); await self.mini("sigue", "Nuevo seguidor", user, foto); self.saluda("saluda", uid, user)

    def saluda(self, tipo, uid, user):
        n = self.j.hablado(self.j.nombre(user))      # sin nombre pronunciable o con palabrotas no se saluda en voz alta: ya sale el aviso pequeño
        if n in ("alguien", "superviviente") or uid in self.j.r["vetados"] or any(q[1] == uid for q in self.saludar): return
        self.saludar.append((tipo, uid, user)); del self.saludar[:-9]      # si llegan muchos de golpe, a los más recientes

    async def di_saludos(self):
        """una sola frase corta por descanso, con uno, dos o tres nombres"""
        if not self.saludar: return
        t = self.saludar[0][0]; L = [q for q in self.saludar if q[0] == t][:3]; self.saludar = [q for q in self.saludar if q not in L]; N = [self.j.nombre(q[2]) for q in L]
        v = await self.di(self.j.frase_aviso(t + "_varios" * (len(N) > 1), N), prisa=True); await self.manda({"t": "saluda", "voz": v}); await self.espera(v["dur"] + .25)

    async def comparte(self, uid, user, foto):
        if ("c", uid) not in self.vistos: self.vistos.add(("c", uid)); await self.mini("comparte", "Ha compartido", user, foto)

    async def mini(self, tipo, sub, user, foto, voz=None):      # aviso pequeño abajo a la izquierda: no espera ni frena la cola
        await self.manda({"t": "mini", "tipo": tipo, "sub": sub, "user": self.j.nombre(user), "foto": foto if CFG["mostrar_fotos"] else "", "voz": voz})

    async def anuncia(self, a, frase):
        v = await self.di(frase); await self.manda({"t": "aviso", **a, "foto": a.get("foto", "") if CFG["mostrar_fotos"] else "", "voz": v}); await self.estado()
        await self.espera(max(3.6 if a["tipo"].startswith("vip") or a["tipo"] == "jefe" else 2.3, v["dur"] + .5))

    async def da_avisos(self):
        j = self.j; n = 0
        if self.avances: await self.di_avances()
        while self.regalos and n < 4:                                  # los regalos, uno a uno y de mayor a menor
            g = max(self.regalos, key=lambda g: g["monedas"]); self.regalos.remove(g); a = j.regalo(**g); n += 1
            if a and a["tipo"] == "galaxia": self.arrasan.append(a["user"])
            if a: await self.anuncia(a, j.frase_aviso(a["tipo"], a["user"]))
            if self.arrasan: return                                    # el ejército entra ya; lo demás sale después
        if self.regalos:                                               # lluvia de regalos: el resto cuenta igual, en un solo aviso
            L = [a for g in sorted(self.regalos, key=lambda g: -g["monedas"]) if (a := j.regalo(**g))]; self.regalos = []; U = list(dict.fromkeys(a["user"] for a in L))
            if L: await self.anuncia({"tipo": "varios", "titulo": f"¡{len(L)} REGALO{'S' * (len(L) != 1)} MÁS!", "sub": ", ".join("@" + u for u in U[:4]) + (f" y {len(U) - 4} más" if len(U) > 4 else ""), "user": ""}, j.frase_aviso("varios"))
        if j.r["comida"] >= 25: self.hambre = False
        elif j.r["comida"] < 12 and not self.hambre: self.hambre = True; self.apunta("comida", "¡SIN COMIDA!", "Hacen falta cocineros o suministros")
        if j.turnos == CFG["turnos_por_noche"] - 1 and not self.alerta: self.alerta = True; self.apunta("horda", "¡HORDA EN 1 TURNO!", f"Defensa al {j.r['defensa']} %")
        if j.turnos == 0: self.alerta = False
        self.otros.sort(key=lambda a: a["tipo"] != "horda")
        for _ in range(1 if self.rapido else 2):                                             # el resto, dos por descanso para no frenar la cola
            if self.otros: a = self.otros.pop(0); await self.anuncia(a, j.frase_aviso(a["tipo"], a.get("user", "")))
        del self.otros[8:]
        self.sin_saludar += 1
        if n < 2 and (not self.rapido or self.sin_saludar > 2): self.sin_saludar = 0; await self.di_saludos()      # con varios regalos seguidos, los saludos esperan al próximo descanso; con turnos rápidos, uno de cada tres

    def corte(self):
        if self.salta.is_set(): raise Saltado

    async def espera(self, s):
        try: await asyncio.wait_for(self.salta.wait(), s)
        except asyncio.TimeoutError: pass
        self.corte()

    # ---------- bucle del juego ----------
    async def prepara(self, x):
        if x.audio is None:
            t = ("Para " * x.para + x.motivo) if self.rapido and len(x.motivo) > 3 else x.texto      # con turnos rápidos no se lee «quiero entrar porque»; en pantalla sale entero
            x.audio = {**await self.di(t[:1].upper() + t[1:], "gente", x.uid or x.id, self.rapido), "texto": x.texto}
        return x.audio

    async def turno(self):
        j = self.j; x = j.siguiente(); antes = dict(j.r); hecho = {"dicho": False, "suma": {}}
        try: await self.turno_de(x, antes, hecho)
        except Saltado:
            if not hecho["dicho"]:                 # se saltó antes del veredicto: no cuenta y puede volver a escribir
                for k, n in hecho["suma"].items(): j.r[k] = max(0, j.r[k] - n)
                j.atendido()
            raise

    async def turno_de(self, x, antes, hecho):
        j = self.j; n = len(j.cola); r = CFG.get("cola_rapida", 15); self.rapido = prisa = n >= (r * 2 // 3 if self.rapido else r)      # empieza con 15 esperando y acaba al bajar de 10, para no ir y venir
        voz = await self.prepara(x); pre = .45 if prisa else .75
        await self.manda({"t": "turno", "p": {**x.ver(), "foto": x.foto, "vecino": x.vecino}, "voz": voz, "pre": pre}); await self.estado()
        orden = None; jefe = j.manda()                              # también manda sobre los personajes de relleno
        j.pide = jefe["uid"] if jefe else ""
        if jefe: j.orden = None
        d = None if jefe else j.decidir(x, breve=prisa); hecho["suma"] = {k: j.r[k] - antes[k] for k in ("gente", "comida", "defensa")} if d else {}; g = None if jefe else asyncio.create_task(self.di(d["frase"], prisa=prisa))
        await self.espera(pre + voz["dur"] + .15)
        if jefe:
            seg = CFG.get("espera_jefe_seg", 15); u = jefe["user"]; v = None if j.orden else await self.di(j.frase_aviso("decide", u))
            if v: await self.manda({"t": "espera_jefe", "quien": f"@{u}", "seg": seg, "voz": v})
            fin = time.time() + seg; habla = time.time() + (v["dur"] + .2 if v else 0)      # TikTok va con varios segundos de retraso: hay que darle tiempo
            mitad = fin - seg / 2
            while time.time() < fin and not (j.orden and time.time() > habla) and not self.salta.is_set():
                await asyncio.sleep(.1)
                if not j.orden and time.time() > max(mitad, habla):      # a mitad de la espera, el portero le mete prisa (una vez)
                    mitad = float("inf"); v = await self.di(j.frase_aviso("prisa", u), prisa=True)
                    if not j.orden and not self.salta.is_set(): habla = time.time() + v["dur"] + .2; await self.manda({"t": "prisa", "voz": v})
            self.corte()
            orden = j.orden
            if not orden: jefe["callado"] += 1
            elif j.gasta_turno(jefe): self.apunta("fin_jefe", "FIN DEL MANDATO", "Vuelve a mandar el portero", u, jefe.get("foto", ""))
            d = j.decidir(x, orden, not orden, prisa); g = asyncio.create_task(self.di(d["frase"], "gente" if orden else "portero", jefe["uid"], prisa))      # el jefe lo dice con su propia voz
        g = await g; self.corte(); hecho["dicho"] = True; j.atendido(); await self.manda({"t": "veredicto", "id": x.id, **d, "voz": g, "jefe": jefe["user"] if orden else ""}); sig = asyncio.create_task(self.prepara(j.proximo()))
        await self.espera(g["dur"] + .1); await self.estado(); await self.espera(.95 if prisa else 1.9); await sig

    async def rescate(self, quien):
        """Galaxia: la horda rodea el refugio, llega el ejército, se gana la partida y empieza otra"""
        n = self.j.rescate(quien); a, b, c = [await self.di(n[k]) for k in ("aviso", "final", "otra")]; lucha = max(7.4, a["dur"] + 2.6); fiesta = max(4.6, b["dur"] + 1)
        await self.manda({"t": "rescate", **n, "voz": a, "voz2": b, "voz3": c, "lucha": lucha, "fiesta": fiesta}); await self.espera(lucha + fiesta); await self.estado(); await self.espera(c["dur"] + .9)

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
                if self.arrasan: await self.rescate(self.arrasan.pop(0)); continue
                if self.j.toca_noche(): await self.noche(); continue
                if self.j.cola: solos = 0
                else:
                    solos += 1
                    if solos % 3 == 0:
                        v = await self.di(self.j.elige("llamada", self.j.F["llamada"])); await self.manda({"t": "llamada", "voz": v}); await self.espera(v["dur"] + .8)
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
            fijo = 0; c = TikTokLiveClient(unique_id=yo); escuchar(c, self); t0 = time.time(); lec = self.lector
            try:
                self.con = "buscando el directo"; await self.estado(); t = await c.start(); lec.empieza(); d_sala(self, c.room_id); await self.estado(); cambio, pausa = time.time(), 60
                while not (await asyncio.wait([t], timeout=5))[0]:
                    lec.previos = True
                    if not (lec.muerto() or lec.mudo()) or time.time() - cambio < pausa: continue
                    # conexión colgada o sin comentarios: se abre otra y, cuando funciona, se cierra la vieja (así no se pierde ningún regalo)
                    print("[tiktok] TikTok no manda", "nada" if lec.muerto() else "comentarios", "desde hace un rato: abro otra conexión"); cambio = time.time(); pausa = min(900, pausa * 2); c2 = TikTokLiveClient(unique_id=yo); escuchar(c2, self)
                    try: t2 = await asyncio.wait_for(c2.start(room_id=c.room_id, fetch_live_check=False), 25); await asyncio.sleep(2); vieja, c, t = c, c2, t2; lec.ultimo = time.monotonic(); await vieja.disconnect(); await vieja.web.close()
                    except Exception as e: lec.fallo("No he podido abrir otra conexión", e); await c2.web.close() if c is not c2 else None
                await t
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


def d_sala(d, sala): d.con = "conectado"; d.j.nueva_sala(sala); print("[tiktok] conectado al directo. Ya puedes probar el chat y los regalos.")


def quien(u):
    f = getattr(u, "avatar_thumb", None); L = list(getattr(f, "url_list", None) or [])
    return str(u.id), u.unique_id or u.nickname or "", next((x for x in L if x.startswith("https://")), "")


def escuchar(c, d):
    from TikTokLive.events import CommentEvent, FollowEvent, GiftEvent, LikeEvent, ShareEvent
    async def com(e):
        if e.user: await d.comentario(*quien(e.user), e.comment)
    async def reg(e):
        if e.user and e.gift and not e.streaking: await d.regalo(*quien(e.user), e.gift.name or "regalo", int(e.gift.diamond_count or 0) * max(1, int(e.repeat_count or 1)), int(e.gift.diamond_count or 0))
    async def lik(e): await d.like(int(e.count or 0), *(quien(e.user) if e.user else ()))
    async def seg(e):
        if e.user: await d.sigue(*quien(e.user))
    async def sha(e):
        if e.user: await d.comparte(*quien(e.user))
    d.lector.engancha(c)      # los comentarios los lee lector.py; «com» queda de reserva
    for ev, f in ((CommentEvent, com), (GiftEvent, reg), (LikeEvent, lik), (FollowEvent, seg), (ShareEvent, sha)): c.add_listener(ev, f)


async def demo(d):
    """chat inventado para probar: todos los nombres empiezan por demo_"""
    M = ["quiero entrar porque sé cocinar paella", "Quiero entrar porque tengo mucha hambre", "quiero entrar xq mi perro tiene miedo", "Quiero entrar porque soy enfermera y tengo vendas", "quiero entrar pq juego al fortnite todo el dia",
         "quiero entrar porque arreglo motores", "QUIERO ENTRAR PORQUE ME PERSIGUE MI SUEGRA", "quiero entrar", "quiero entrar porque te quiero", "quiero entrar para usar el wifi", "quiero entrar porque me han mordido un poquito", "Quiero entrar porque necesito ir al baño",
         "quiero entrar porque tengo un unicornio en casa", "quiero entrar porque he perdido el autobús", "Quiero entrar porque mañana tengo examen", "hola que tal", "quiero entrar porque puedo pelear con zombis", "quiero entrar porque llevo un tractor lleno de tomates"]
    N = ["demo_lucia", "demo_marcos7", "demo_vane", "demo_iker", "demo_abuela", "demo_pixel", "demo_noa", "demo_toni", "demo_kiwi", "demo_rayo", "demo_sara", "demo_leo"]
    G = [("Rosa", 1), ("Rosa", 5), ("Rosa grande", 10), ("Rosa grande", 10), ("Confeti", 100), ("Gorra", 200), ("Corgi", 299)]; n = 0; d.j.nueva_sala(f"demo{time.time()}")
    while True:
        await asyncio.sleep(random.uniform(2.5, 6)); n += 1; u = random.choice(N)
        await d.comentario(u, u, "", random.choice(M)); await d.like(random.randint(5, 60), u, u)
        if n % 5 == 0: u = random.choice(d.j.cola).uid if d.j.cola and random.random() < .7 else random.choice(N); g = random.choices(G, [5, 4, 3, 3, 2, 2, 1])[0]; await d.regalo(u, u, "", *g)
        if d.j.r["jefes"] and n % 2: q = d.j.r["jefes"][0]; await d.comentario(q["uid"], q["user"], "", random.choice(("sí", "no", "curra")))      # el jefe de mentira también contesta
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
                elif k == "menu": CFG["menu_tiktok"] = not CFG.get("menu_tiktok", False); (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8")
                elif k == "vetar":
                    u = str(c.get("user", "")).lstrip("@").lower(); z = next((x for x in d.j.cola if x.user.lower() == u), None)
                    if z: d.j.r["vetados"].append(z.uid); d.j.cola.remove(z); d.j.guardar()
                elif k == "comentario": await d.comentario("panel_" + c["user"], c["user"], "", c["texto"])
                elif k == "regalo":
                    u = "panel_" + c["user"]
                    await d.comentario(u, c["user"], "", c["texto"])      # primero se pone a la cola, como haría un espectador
                    await d.regalo(u, c["user"], "", "prueba", int(c["monedas"]))
                elif k == "sigue": d.vistos.discard("panel"); await d.sigue("panel", c["user"], "")
                elif k == "comparte": d.vistos.discard(("c", "panel")); await d.comparte("panel", c["user"], "")
                elif k == "likes": await d.like(CFG["likes_por_caja"])
                elif k == "gustos": d.gustan.pop("panel", 0); await d.like(100, "panel", c["user"])
                elif k == "noche": d.j.turnos = 999
                if k != "ver": await d.estado()
                await w.send_json({**d.j.estado(), "con": d.con, "pausa": d.pausa, "log": d.log[-14:], "lista": [x.user for x in d.j.cola[:30]], "ms": round(sum(d.voz.ms) / len(d.voz.ms)) if d.voz.ms else 0, "version": VERSION, "tk": None if DEMO else d.lector.resumen(), "menu": CFG.get("menu_tiktok", False), "pantallas": len(d.ws), "avisos": len(d.regalos) + len(d.otros) + len(d.avances)})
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

    async def pub(q): return web.json_response(d.rotulos)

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
    print(f"\n  Refugio 24, versión {VERSION}\n  Escena:  http://127.0.0.1:{CFG['puerto']}/\n  Panel:   http://127.0.0.1:{CFG['puerto']}/panel.html\n\n  No cierres esta ventana negra mientras emites. Para apagar el programa, ciérrala.\n")
    if "--abrir" in sys.argv: await abrir(d)
    await asyncio.gather(lee_rotulos(d), d.bucle(), demo(d) if DEMO else d.tiktok())

if __name__ == "__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
